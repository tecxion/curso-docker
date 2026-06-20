# Día 25 — Dominio y HTTPS

Ayer ([Día 24](../24_Desplegar_App/)) dejamos la app corriendo en el servidor,
pero accesible por algo poco presentable: `http://IP-del-servidor:5001`. Una IP
cruda, un puerto raro y sin cifrado. Hoy le ponemos un **nombre de dominio** real
y la protegemos con **HTTPS** y un candado válido, todo de forma **automática**.

Para conseguirlo damos cuatro pasos: entender cómo un dominio apunta a un
servidor (DNS), resolver el problema de que la IP de casa cambia (DNS dinámico
con DuckDNS), abrir los puertos del router, y poner delante un reverse proxy de
producción —**Traefik**— que gestiona los certificados de Let's Encrypt solo.

El proyecto sigue siendo el mismo stack **Flask + PostgreSQL** del
[Día 14](../14_App_Python_Completa/). No tocamos el código de la app: cambiamos
*cómo* la publicamos.

---

## 1. DNS básico

El **DNS** (Domain Name System) es la "agenda de contactos" de internet: traduce
nombres legibles por humanos (`micurso.duckdns.org`) a direcciones IP
(`83.45.12.200`), que es lo que las máquinas necesitan para encontrarse. Sin DNS
tendrías que memorizar números; con DNS escribes un nombre.

La pieza clave para nosotros es el **registro A** (*A record*): una línea que dice
"este dominio apunta a esta IPv4".

```text
micurso.duckdns.org   →   A   →   83.45.12.200   (la IP pública de tu servidor)
```

Cuando alguien escribe `https://micurso.duckdns.org`, su navegador pregunta al
DNS, obtiene `83.45.12.200`, y abre la conexión contra esa IP —que es tu
servidor en casa o tu VPS.

Para configurar el registro A necesitas saber **cuál es la IP pública de tu
servidor**. Desde el propio servidor:

```bash
curl ifconfig.me
# → 83.45.12.200
```

> **IP pública vs IP local.** `ifconfig.me` devuelve la IP con la que tu red se
> ve desde internet (la del router). NO es la `192.168.x.x` interna que ves con
> `ip a`. El registro A debe apuntar a la **pública**.

---

## 2. El problema de la IP doméstica

Aquí aparece el primer obstáculo del self-hosting en casa. Si tu servidor es una
**Raspberry Pi conectada a tu router doméstico**, tu IP pública **no es fija**:
la mayoría de los proveedores de internet (ISP) te asignan una **IP dinámica**
que cambia cada cierto tiempo (al reiniciar el router, cada pocos días, o cuando
al ISP le apetece).

El problema es evidente: hoy configuras el registro A apuntando a
`83.45.12.200`, y mañana tu ISP te cambia la IP a `83.45.30.17`. El dominio
sigue apuntando a la vieja, y tu app deja de ser accesible. Tendrías que estar
corrigiendo el DNS a mano constantemente. Inviable.

La solución se llama **DNS dinámico** (*Dynamic DNS*, DDNS): un servicio que
mantiene tu dominio **siempre apuntando a tu IP actual**, actualizándolo solo
cada vez que cambia.

> Si usas un **VPS** (un servidor en la nube: un Raspberry virtual alquilado),
> este problema no existe: los VPS tienen **IP pública fija**. En ese caso puedes
> saltarte DuckDNS y poner un registro A normal en tu dominio. El resto del día
> (Traefik + HTTPS) es idéntico.

---

## 3. Dominio dinámico gratis con DuckDNS

[**DuckDNS**](https://www.duckdns.org) es un servicio de DNS dinámico **gratuito**
y muy popular en self-hosting. Te da un subdominio bajo `duckdns.org` y un
mecanismo sencillo para mantenerlo apuntando a tu IP.

### Registro y subdominio

1. Entra en [duckdns.org](https://www.duckdns.org) e inicia sesión con una cuenta
   existente (Google, GitHub, etc.). No hace falta crear contraseña nueva.
2. En el campo de subdominio, escribe el nombre que quieras —por ejemplo
   `micurso`— y pulsa **add domain**. Tu dominio será `micurso.duckdns.org`.
3. Copia tu **token** (una cadena larga que aparece arriba en la página). Es tu
   credencial para actualizar la IP; trátalo como una contraseña.

### El updater: mantener la IP al día

DuckDNS no sabe tu IP por arte de magia: hay que **avisarle** cada cierto tiempo.
Eso se hace con una simple petición HTTP a su URL de actualización:

```bash
curl "https://www.duckdns.org/update?domains=micurso&token=TU_TOKEN&ip="
# → OK
```

- `domains=micurso` → tu subdominio (sin `.duckdns.org`).
- `token=TU_TOKEN` → el token que copiaste.
- `ip=` (vacío) → truco útil: si dejas la IP vacía, DuckDNS usa **la IP desde la
  que llega la petición**, es decir tu IP pública actual. No tienes ni que
  averiguarla.

Esa orden hay que repetirla cada pocos minutos para que, en cuanto el ISP te
cambie la IP, DuckDNS se entere enseguida. Dos formas de automatizarlo:

**Opción A — cron (lo más simple).** Edita el crontab con `crontab -e` y añade:

```bash
# Actualiza DuckDNS cada 5 minutos
*/5 * * * * curl -s "https://www.duckdns.org/update?domains=micurso&token=TU_TOKEN&ip=" >/dev/null 2>&1
```

**Opción B — un contenedor Docker (encaja con el resto del curso).** Hay imágenes
dedicadas, como `lscr.io/linuxserver/duckdns`. Puedes añadir este servicio a tu
compose para que el updater corra junto a la app:

```yaml
  duckdns:
    image: lscr.io/linuxserver/duckdns:latest
    restart: always
    environment:
      - SUBDOMAINS=micurso          # tu subdominio (sin .duckdns.org)
      - TOKEN=${DUCKDNS_TOKEN}      # el token, desde .env.prod (no lo escribas en claro)
      - TZ=Europe/Madrid
    # No publica puertos: solo hace peticiones salientes a duckdns.org.
```

Con cualquiera de las dos, tu `micurso.duckdns.org` quedará siempre apuntando a
tu IP real, aunque cambie.

---

## 4. Abrir puertos en el router (port forwarding)

El DNS ya lleva a tu IP pública... que es la del **router**, no la del servidor.
El router es la puerta de tu casa: por defecto **bloquea** todo el tráfico
entrante de internet. Hay que decirle explícitamente "las peticiones web,
mándalas a la Raspberry Pi". Eso es el **port forwarding** (redirección de
puertos).

Necesitamos abrir y reenviar dos puertos hacia el servidor:

```text
Internet → Router (puerto 80)  → Raspberry Pi (puerto 80)    HTTP
Internet → Router (puerto 443) → Raspberry Pi (puerto 443)   HTTPS
```

- **80 (HTTP)** — Lo necesita Let's Encrypt para verificar que controlas el
  dominio (el "challenge"), y para redirigir las visitas http:// a https://.
- **443 (HTTPS)** — El tráfico real, ya cifrado.

La configuración exacta depende de cada router (la pantalla suele llamarse *Port
Forwarding*, *Virtual Server* o *NAT*), pero el patrón es siempre el mismo:
puerto externo → IP local del servidor + puerto interno. Conviene además fijar
una **IP local estática** para la Pi (por DHCP reservation en el router), para
que no cambie y el reenvío siga apuntando bien.

> **Recuerda el firewall del [Día 23](../23_Preparar_Servidor/).** Abrir el
> puerto en el router no basta: el `ufw` del servidor también debe permitir el 80
> y el 443 (`sudo ufw allow 80,443/tcp`). Son dos cortafuegos en serie.

### ¿Y si mi ISP usa CGNAT?

Algunos ISP (sobre todo en fibra y móvil) usan **CGNAT**: comparten una misma IP
pública entre muchos clientes. En ese caso **no tienes una IP pública propia** y
el port forwarding **no funciona**, hagas lo que hagas en el router. Para saber
si te afecta, compara la IP de `curl ifconfig.me` con la "IP WAN" que muestra tu
router: si no coinciden, estás detrás de CGNAT.

Si es tu caso, hay alternativas que **no requieren abrir puertos** porque crean
un túnel saliente desde tu servidor:

- **Cloudflare Tunnel** — un agente (`cloudflared`) en el servidor abre una
  conexión saliente hacia Cloudflare, que publica tu app con HTTPS. Gratis y muy
  usado en self-hosting con CGNAT.
- **Tailscale** — VPN de malla: conecta tus dispositivos en una red privada
  segura. Ideal para acceder a tu servidor desde fuera sin exponerlo a internet.

Estas opciones cambian el enfoque (túnel en vez de puertos abiertos) y se salen
del foco de hoy, pero conviene conocerlas: si el port forwarding no te funciona,
probablemente sea CGNAT.

---

## 5. Traefik como reverse proxy de producción

En el [Día 17](../17_Nginx_Reverse_Proxy/) ya montamos un reverse proxy con
**Nginx**: un único punto de entrada que recibe las peticiones y las reenvía a la
app interna. El concepto es exactamente el mismo hoy. Lo que cambia es la
herramienta: usamos **Traefik**, un reverse proxy pensado para contenedores y
producción.

¿Por qué Traefik aquí y no Nginx?

| | Nginx (Día 17) | Traefik (hoy) |
| --- | --- | --- |
| Configuración | Fichero `default.conf` que editas a mano | **Labels** en cada contenedor (autodescubrimiento) |
| Añadir una app | Editar config + recargar Nginx | Arrancar el contenedor con sus labels; Traefik se entera solo |
| Certificados HTTPS | A mano (Certbot, renovaciones, montar certs) | **Let's Encrypt automático**: pide y renueva los certs solo |
| Redirección a HTTPS | La escribes tú en la config | Una línea de configuración global |
| Enfoque | Servidor web genérico, muy potente | Nativo de Docker, "cloud native" |

Nginx no es peor —es un servidor extraordinario— pero en un entorno de
contenedores Traefik elimina trabajo manual: **descubre los servicios por sus
labels de Docker** y **gestiona los certificados TLS por su cuenta**. Para
self-hosting con HTTPS automático, es una opción cómoda y robusta.

La arquitectura es la misma que con Nginx, solo que Traefik también termina el
TLS:

```text
        Internet
           │
           │  https://micurso.duckdns.org
           ▼
   ┌───────────────┐   puertos 80 y 443  (único punto de entrada)
   │    Traefik    │  ←── termina TLS (Let's Encrypt) y redirige HTTP → HTTPS
   └───────┬───────┘
           │  reenvía por la red interna a app:5000
           ▼
   ┌───────────────┐   puerto 5000 (interno, NO publicado al host)
   │     Flask     │  ←── habla HTTP normal; no sabe nada de certificados
   └───────┬───────┘
           │  psycopg2 → host:db, puerto 5432
           ▼
   ┌───────────────┐
   │  PostgreSQL   │  ←── solo visible en la red de Compose
   └───────────────┘
```

Fíjate en un detalle importante: **la app sigue hablando HTTP plano** en el
puerto 5000. El cifrado HTTPS lo gestiona Traefik de cara a internet (*TLS
termination*); por dentro, Flask no se entera de los certificados. Exactamente lo
que anticipábamos en el Día 17.

---

## 6. Configurar Traefik

Traefik tiene dos tipos de configuración, y entender la diferencia es la clave
de todo:

- **Configuración estática** ([`traefik.yml`](practica/traefik/traefik.yml)) — Se
  lee **una vez al arrancar**. Define lo que no cambia: los puertos de entrada,
  el emisor de certificados y de dónde saca las rutas.
- **Configuración dinámica** (las **labels** del compose) — Las rutas concretas
  (qué dominio va a qué contenedor). Cambian en caliente: añades un contenedor
  con labels y Traefik crea la ruta sin reiniciar nada.

### La configuración estática: `traefik.yml`

```yaml
# entryPoints: los puertos por los que entra el tráfico
entryPoints:
  web:
    address: ":80"
    http:
      redirections:                 # TODO el HTTP se redirige a HTTPS
        entryPoint:
          to: websecure
          scheme: https
          permanent: true
  websecure:
    address: ":443"

# certificatesResolvers: HTTPS automático con Let's Encrypt
certificatesResolvers:
  letsencrypt:
    acme:
      email: tu_email@example.com   # CAMBIA por tu email real
      storage: /acme.json           # dónde se guardan los certs (persistido)
      httpChallenge:
        entryPoint: web             # validación por el puerto 80

# providers: de dónde lee Traefik las rutas
providers:
  docker:
    exposedByDefault: false         # solo se publica lo que tenga traefik.enable=true
```

Tres bloques, tres ideas:

- **`entryPoints`** — Define `web` (puerto 80) y `websecure` (puerto 443). Son
  los nombres que luego usarán las labels de la app. El bloque `redirections`
  hace que todo lo que entre por el 80 se mande al 443 automáticamente
  (lo veremos en el punto 8).
- **`certificatesResolvers.letsencrypt`** — El emisor de certificados ACME.
  `email` es tu correo (Let's Encrypt avisa si un cert va a caducar);
  `storage: /acme.json` es el fichero donde se guardan los certificados;
  `httpChallenge` indica que la validación de dominio se hace por el puerto 80.
- **`providers.docker`** — Traefik escucha al daemon de Docker para descubrir
  contenedores. `exposedByDefault: false` es la opción segura: un contenedor solo
  se publica si lleva `traefik.enable=true`.

### El `docker-compose.yml`

El compose ([`practica/traefik/docker-compose.yml`](practica/traefik/docker-compose.yml))
parte del de producción del Día 24 y le añade Traefik:

```yaml
services:

  traefik:
    image: traefik:v3
    restart: always
    ports:
      - "80:80"                      # único servicio que publica puertos
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro   # para leer labels (solo lectura)
      - ./traefik.yml:/etc/traefik/traefik.yml:ro       # config estática
      - ./acme.json:/acme.json                          # certificados persistidos

  app:
    image: ${IMAGE:-usuario/cursodocker-app:1.0}
    restart: always
    # SIN 'ports:' — Traefik la alcanza por la red interna, nadie más
    env_file:
      - .env.prod
    environment:
      POSTGRES_HOST: db
    depends_on:
      db:
        condition: service_healthy
    labels:                          # ← aquí va TODO el routing (punto 7)
      - "traefik.enable=true"
      - "traefik.http.routers.app.rule=Host(`micurso.duckdns.org`)"
      - "traefik.http.routers.app.entrypoints=websecure"
      - "traefik.http.routers.app.tls.certresolver=letsencrypt"
      - "traefik.http.services.app.loadbalancer.server.port=5000"

  db:
    image: postgres:16
    restart: always
    # SIN 'ports:' y SIN labels: la BD nunca se expone
    ...
```

Cambios respecto al Día 24, todos coherentes con lo visto:

- **Traefik es el único con `ports:`** (80 y 443). Antes la app publicaba
  `5001:5000`; **ahora la app ya no publica nada** —igual que en el Día 17 la app
  quedó detrás de Nginx.
- **El socket de Docker se monta en solo lectura** (`:ro`): Traefik solo necesita
  *leer* qué contenedores hay y sus labels.
- **`acme.json` se persiste** con un volumen/fichero del host. Si no, Traefik
  re-pediría los certificados en cada reinicio y chocaría con los límites
  semanales de Let's Encrypt.

> **Antes del primer arranque** crea el fichero de certificados con permisos
> restrictivos (Traefik lo exige):
>
> ```bash
> touch acme.json && chmod 600 acme.json
> ```

---

## 7. Las labels de Traefik

Aquí está la diferencia conceptual con Nginx. En el Día 17 el routing vivía en un
fichero `default.conf`. En Traefik, **cada contenedor declara su propio routing
con labels de Docker**. Repasemos las del servicio `app` una por una:

```yaml
labels:
  - "traefik.enable=true"
  - "traefik.http.routers.app.rule=Host(`micurso.duckdns.org`)"
  - "traefik.http.routers.app.entrypoints=websecure"
  - "traefik.http.routers.app.tls.certresolver=letsencrypt"
  - "traefik.http.services.app.loadbalancer.server.port=5000"
```

- **`traefik.enable=true`** — Habilita este contenedor en Traefik. Como en
  `traefik.yml` pusimos `exposedByDefault: false`, sin esta label Traefik
  ignoraría la app por completo. Es el interruptor de "publícame".
- **`traefik.http.routers.app.rule=Host(`micurso.duckdns.org`)`** — Define un
  *router* llamado `app` y su **regla**: solo las peticiones cuyo `Host` sea
  `micurso.duckdns.org` entran por aquí. Así Traefik sabe a qué app mandar cada
  dominio (puedes tener varias apps con distintos `Host(...)` detrás del mismo
  Traefik). **`app` es un nombre que eliges tú**; usa uno por router.
- **`traefik.http.routers.app.entrypoints=websecure`** — Este router escucha en
  el entrypoint `websecure`, es decir el **puerto 443 (HTTPS)** que definimos en
  `traefik.yml`. La app se sirve por HTTPS.
- **`traefik.http.routers.app.tls.certresolver=letsencrypt`** — Activa TLS para
  este router y le dice que use el resolver `letsencrypt`. Con esto, Traefik
  **pide automáticamente** el certificado para `micurso.duckdns.org` a Let's
  Encrypt la primera vez, y lo **renueva solo** cuando se acerque su caducidad.
- **`traefik.http.services.app.loadbalancer.server.port=5000`** — Define el
  *service* (el backend) y su **puerto interno**: Flask escucha en el 5000 dentro
  del contenedor. Traefik no lo adivina; aquí se lo decimos.

> **Routers y services**, dos piezas distintas: el *router* decide **qué
> peticiones** entran (por dominio, ruta, entrypoint); el *service* dice **a
> dónde** se reenvían (qué contenedor y puerto). Una label de `routers.*`
> configura lo primero; una de `services.*`, lo segundo.

Compáralo con Nginx: aquello eran un `server { listen 443; server_name ...; }` y
un `proxy_pass http://app:5000;` en un fichero. Aquí es lo mismo, pero declarado
como labels junto al propio contenedor, y con el TLS resuelto solo.

---

## 8. Forzar HTTPS

Servir HTTPS no basta: si alguien escribe `http://micurso.duckdns.org` (sin la
"s"), no debe quedarse en HTTP plano. Hay que **redirigir todo el HTTP a HTTPS**.

En Traefik la forma más limpia es la **redirección global** que ya pusimos en la
configuración estática, en el entrypoint `web` (puerto 80):

```yaml
entryPoints:
  web:
    address: ":80"
    http:
      redirections:
        entryPoint:
          to: websecure       # manda todo al entrypoint HTTPS
          scheme: https       # cambiando el esquema a https://
          permanent: true     # con un 301 (redirección permanente)
```

Con esto, **cualquier** petición que llegue por el puerto 80 se responde con un
`301` hacia `https://`, para todas las apps detrás de Traefik. El visitante nunca
ve contenido por HTTP plano.

> **Alternativa por app: middleware de redirección.** En vez de la redirección
> global, Traefik permite definir un *middleware* `redirectscheme` y aplicarlo a
> un router HTTP concreto con labels. Es útil cuando quieres distinto
> comportamiento por app. Para un servidor con una sola app, la redirección
> global del entrypoint es más simple y es la que usamos aquí.

---

## 9. Alternativa con UI: Nginx Proxy Manager

Si las labels te resultan incómodas y prefieres una **interfaz web** para todo
esto, existe [**Nginx Proxy Manager**](https://nginxproxymanager.com/) (NPM): un
contenedor que monta Nginx por debajo y te da un panel donde, con clics, defines
"este dominio → este contenedor:puerto" y pides el certificado de Let's Encrypt
con un botón. Hace **lo mismo** que hemos hecho hoy (reverse proxy + HTTPS
automático), pero gestionado desde el navegador en vez de con ficheros y labels.

¿Cuál elegir? Cuestión de gustos y contexto:

- **Traefik** — Todo en el compose (Infrastructure as Code), reproducible,
  versionable, sin estado fuera de los ficheros. Encaja con el resto del curso.
- **NPM** — Más visual y rápido de empezar para quien no quiera tocar YAML, a
  costa de configurar por UI (estado en su propia BD, menos reproducible).

Ambos son excelentes para self-hosting. En el curso seguimos con Traefik por
coherencia, pero NPM es una opción perfectamente válida.

---

## 10. Comprobación

Con la pila arrancada, el DNS apuntando bien y los puertos abiertos, toca
verificar que **todo funciona con candado válido**.

```bash
# 1. Los contenedores deben estar arriba (la app, healthy)
docker compose --env-file .env.prod ps

# 2. Sigue los logs de Traefik la primera vez: verás cómo pide el certificado
docker compose --env-file .env.prod logs -f traefik
#   ...Configuration loaded...
#   ...obtained certificate for [micurso.duckdns.org]...

# 3. La app responde por HTTPS con su endpoint de salud
curl https://micurso.duckdns.org/salud
#   {"status":"ok"}

# 4. El HTTP redirige a HTTPS (no sirve nada en plano): debe responder 301
curl -I http://micurso.duckdns.org/salud
#   HTTP/1.1 301 Moved Permanently
#   Location: https://micurso.duckdns.org/salud
```

Para inspeccionar el **certificado** y confirmar que es válido y de Let's
Encrypt:

```bash
curl -v https://micurso.duckdns.org/salud 2>&1 | grep -Ei "subject|issuer|SSL"
#   * SSL connection using TLSv1.3 ...
#   *  subject: CN=micurso.duckdns.org
#   *  issuer: C=US; O=Let's Encrypt; CN=...
```

Y en el **navegador**: abre `https://micurso.duckdns.org/tareas`, comprueba que
aparece el **candado** cerrado en la barra de direcciones, y haz clic en él para
ver los detalles del certificado (emisor *Let's Encrypt*, válido, fecha de
caducidad). Si todo está bien, tu app del curso ya está publicada en internet con
HTTPS de verdad.

> **¿No emite el certificado?** Las causas casi siempre son las mismas: el DNS
> aún no apunta a tu IP (propagación o IP cambiada), el **puerto 80 no está
> abierto** (Let's Encrypt lo necesita para el challenge), o `acme.json` sin
> permisos `600`. Revisa los logs de Traefik: suelen decir exactamente qué falló.

---

## 11. Resumen

| Concepto | Qué hicimos |
| --- | --- |
| DNS y registro A | Un dominio apunta a una IP pública; `curl ifconfig.me` la revela |
| IP doméstica dinámica | El ISP la cambia; hace falta DNS dinámico |
| DuckDNS | Subdominio gratis + token + updater (cron o contenedor) que mantiene la IP |
| Port forwarding | Router: 80→80 y 443→443 hacia el servidor; ojo con CGNAT (Cloudflare Tunnel / Tailscale) |
| Traefik | Reverse proxy de producción: autodescubrimiento por labels + TLS automático |
| `traefik.yml` | Config estática: entrypoints, resolver ACME (Let's Encrypt), provider docker |
| Labels | El routing por contenedor: `enable`, `rule=Host(...)`, `entrypoints`, `tls.certresolver`, `server.port` |
| Forzar HTTPS | Redirección global del entrypoint `web` → `websecure` (301) |
| Comprobación | `curl https://.../salud`, 301 desde HTTP, candado válido de Let's Encrypt |

Tu app ya no vive en una IP cruda con un puerto raro: tiene **nombre propio y
HTTPS automático**. Pero un servicio en producción necesita algo más que estar
online: hay que **respaldarlo y mantenerlo**. Eso es lo siguiente.

---

➡️ **Siguiente:** [Día 26 — Backups y mantenimiento](../26_Backups_Y_Mantenimiento/)

🛠️ ¿Listo para practicar? Ve al [reto del día](reto.md).
