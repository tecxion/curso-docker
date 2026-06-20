# Día 25 · Reto — Publica con HTTPS

> Parte del [Día 25 — Dominio y HTTPS](readme.md)

## El reto

Pon la app del curso **en internet con un dominio real y HTTPS válido**: que
`https://tu-subdominio.duckdns.org/salud` responda `{"status":"ok"}` con el
**candado** cerrado y un certificado de **Let's Encrypt**, usando **Traefik**
como reverse proxy.

1. **DuckDNS** — Crea un subdominio en [duckdns.org](https://www.duckdns.org)
   (p. ej. `tu-subdominio`) y copia tu **token**. Configura el updater (cron o el
   contenedor `lscr.io/linuxserver/duckdns`) para que el dominio siga tu IP.
2. **Port forwarding** — En tu router, reenvía el puerto externo **80 → servidor:80**
   y **443 → servidor:443**. Asegúrate de que el `ufw` del servidor también
   permite esos puertos (`sudo ufw allow 80,443/tcp`).
3. **Despliega la pila Traefik** — Copia `practica/traefik/` al servidor, pon tu
   dominio en la label `Host(...)` y tu email en `traefik.yml`, crea `acme.json`
   con permisos `600`, y arranca con `docker compose --env-file .env.prod up -d`.
4. **Verifica HTTPS** — `curl https://tu-subdominio.duckdns.org/salud` responde
   `{"status":"ok"}`, `http://` redirige a `https://` (301), y el navegador
   muestra el candado con certificado de Let's Encrypt.

> **Aviso honesto:** este reto necesita un **dominio real** y los **puertos 80 y
> 443 abiertos** hacia tu servidor. **No se puede completar del todo en un Mac de
> desarrollo** (Let's Encrypt tiene que llegar a tu servidor por internet para
> emitir el certificado). Por eso abajo, antes de la solución completa, tienes una
> **comprobación de cordura en local** que SÍ puedes hacer en tu máquina: arrancar
> solo Traefik y confirmar que lee su configuración y crea las rutas, sin emitir
> certificados reales.

---

<details>
<summary>Solución</summary>

### Paso 0 — Comprobación de cordura en LOCAL (sin dominio ni puertos)

Antes de tocar el router, confirma que Traefik **arranca y lee su configuración**
en tu propia máquina. Aquí no se emitirá ningún certificado (Let's Encrypt no
puede alcanzar tu portátil), pero verás que la pila se monta y que Traefik
descubre la app por sus labels.

```bash
cd practica/traefik

# 1. Crea el fichero de certificados (vacío, con permisos correctos)
touch acme.json && chmod 600 acme.json

# 2. Comprueba que el compose es válido y resuelve las variables.
#    Necesita un .env.prod para ${IMAGE} y las variables del healthcheck de la BD.
cp ../../../24_Desplegar_App/practica/.env.prod.example .env.prod   # o créalo a mano
docker compose --env-file .env.prod config >/dev/null && echo "compose OK"

# 3. Arranca SOLO Traefik (sin app ni db) para que lea su config.
#    OJO: necesita los puertos 80 y 443 libres en tu Mac.
docker compose --env-file .env.prod up -d traefik

# 4. En los logs debe aparecer "Configuration loaded" SIN errores fatales.
docker compose --env-file .env.prod logs traefik | grep -i "configuration loaded"
#   ...level=info msg="Configuration loaded from file: /etc/traefik/traefik.yml"

# 5. (Opcional) Si descomentas el bloque 'api.dashboard' de traefik.yml,
#    podrás abrir http://localhost:8080/dashboard/ y ver routers y servicios.

# 6. Limpieza local
docker compose --env-file .env.prod down
```

Si ves "Configuration loaded" y ningún error fatal, tu `traefik.yml` y tu compose
están bien. Lo que falta para el candado real solo se consigue con dominio y
puertos abiertos (pasos siguientes).

> Si el puerto 80 o 443 ya está ocupado en tu Mac, cambia temporalmente el mapeo
> a algo como `"8081:80"` y `"8443:443"` solo para esta prueba de arranque, o
> salta directamente a validar con `docker compose config`.

### Paso 1 — DuckDNS

1. Entra en [duckdns.org](https://www.duckdns.org), inicia sesión y crea
   `tu-subdominio` → tu dominio será `tu-subdominio.duckdns.org`.
2. Copia el **token**.
3. Mantén la IP al día. Por cron en el servidor:

   ```bash
   crontab -e
   # añade:
   */5 * * * * curl -s "https://www.duckdns.org/update?domains=tu-subdominio&token=TU_TOKEN&ip=" >/dev/null 2>&1
   ```

   Comprueba que apunta bien:

   ```bash
   dig +short tu-subdominio.duckdns.org      # debe devolver tu IP pública
   curl ifconfig.me                          # debe coincidir
   ```

### Paso 2 — Port forwarding + firewall

- En el router: externo **80 → IP-del-servidor:80** y **443 → IP-del-servidor:443**.
- En el servidor (Día 23):

  ```bash
  sudo ufw allow 80,443/tcp
  sudo ufw status
  ```

### Paso 3 — Desplegar la pila Traefik

```bash
# En el servidor, dentro de practica/traefik/
# 1. Pon tu dominio y tu email
#    - docker-compose.yml: label  Host(`tu-subdominio.duckdns.org`)
#    - traefik.yml:        acme.email: tu_email_real@ejemplo.com

# 2. Variables de producción (mismas que el Día 24)
cp .env.prod.example .env.prod    # o copia el del Día 24
nano .env.prod                    # IMAGE y POSTGRES_PASSWORD reales

# 3. init.sql donde el compose lo espera (igual que el Día 24)
mkdir -p db
cp ../../../14_App_Python_Completa/practica/proyecto/db/init.sql ./db/init.sql

# 4. Fichero de certificados con permisos restrictivos
touch acme.json && chmod 600 acme.json

# 5. Arranca la pila
docker compose --env-file .env.prod up -d

# 6. Sigue los logs: Traefik pedirá el certificado a Let's Encrypt
docker compose --env-file .env.prod logs -f traefik
#   ...obtained certificate for [tu-subdominio.duckdns.org]...
```

### Paso 4 — Verificación HTTPS

```bash
# La app responde por HTTPS con candado válido
curl https://tu-subdominio.duckdns.org/salud
#   {"status":"ok"}

curl https://tu-subdominio.duckdns.org/tareas
#   {"tareas":[ ...6 elementos... ],"total":6}

# El HTTP redirige a HTTPS (301)
curl -I http://tu-subdominio.duckdns.org/salud
#   HTTP/1.1 301 Moved Permanently
#   Location: https://tu-subdominio.duckdns.org/salud

# Inspecciona el certificado: emitido por Let's Encrypt
curl -v https://tu-subdominio.duckdns.org/salud 2>&1 | grep -Ei "subject|issuer|SSL"
#   * SSL connection using TLSv1.3 ...
#   *  subject: CN=tu-subdominio.duckdns.org
#   *  issuer: C=US; O=Let's Encrypt; CN=...
```

En el **navegador**: abre `https://tu-subdominio.duckdns.org/tareas`, confirma el
**candado** cerrado y, al pulsarlo, que el certificado lo emite *Let's Encrypt* y
es válido. Reto superado: tu app está en internet con HTTPS automático.

> **Si el certificado no se emite:** repasa que el DNS apunte a tu IP actual, que
> el **puerto 80 esté realmente abierto** (Let's Encrypt lo usa para el
> challenge) y que `acme.json` tenga permisos `600`. Los logs de Traefik suelen
> indicar la causa exacta.

</details>

---

[Volver al readme del día](readme.md) | [Día 26 — Backups y mantenimiento](../26_Backups_Y_Mantenimiento/)
