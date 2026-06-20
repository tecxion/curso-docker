# Día 24 — Desplegar la app en el servidor

Ayer (Día 23) dejamos el servidor listo: Docker instalado, un usuario sin
privilegios de root, el firewall `ufw` activo y solo los puertos necesarios
abiertos. Hoy llevamos por fin **nuestra app** a ese servidor y la dejamos
corriendo en producción con un compose pensado para producción.

El proyecto es el mismo de siempre: el stack **Flask + PostgreSQL** que
consolidamos en el [Día 14](../14_App_Python_Completa/). No cambia el código;
cambia *cómo* lo arrancamos.

---

## 1. Dos formas de llevar el proyecto al servidor

Hay dos caminos para que el código acabe corriendo en el servidor. Conviene
conocer los dos porque resuelven situaciones distintas.

### (A) `git clone` + `docker compose up --build` en el servidor

El servidor se descarga el repositorio y **construye la imagen él mismo**.

```bash
git clone https://github.com/tu_usuario/tu-repo.git
cd tu-repo/24_Desplegar_App/practica
docker compose -f docker-compose.prod.yml up -d --build
```

- ✅ Simple: un solo `git clone` y a correr. No necesitas registry.
- ✅ Lo que corre es exactamente lo que hay en el repo.
- ❌ **Construir es lento en una Raspberry Pi (ARM)**: compilar dependencias en
  la Pi puede tardar minutos y consumir mucha CPU/RAM.
- ❌ El servidor necesita el código fuente, el Dockerfile y herramientas de build.

### (B) Pull de la imagen ya construida desde el registry — **recomendada**

La imagen se construye **una sola vez** (en tu máquina o en el CI del
[Día 22](../22_CICD/)), se sube al registry ([Día 20](../20_Registries/)) en
formato multi-arch ([Día 21](../21_Multiarquitectura/)), y el servidor **solo la
descarga y la ejecuta**.

```bash
docker compose --env-file .env.prod -f docker-compose.prod.yml pull   # baja la imagen del registry
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d  # arranca sin construir nada
```

- ✅ Rápido en la Pi: solo descarga capas, no compila nada.
- ✅ El servidor no necesita el código fuente ni el Dockerfile, solo el compose.
- ✅ La misma imagen probada en el CI es la que llega a producción.
- ❌ Requiere tener el registry montado y la imagen publicada antes (Días 20-22).

### Comparativa

| Aspecto                 | (A) Clone + build en el servidor | (B) Pull de la imagen del registry |
| ----------------------- | -------------------------------- | ---------------------------------- |
| Velocidad en la Pi      | Lenta (compila en ARM)           | Rápida (solo descarga)             |
| Necesita registry       | No                               | Sí (Días 20-22)                    |
| Necesita código fuente  | Sí, en el servidor               | No, solo el compose                |
| Reproducibilidad        | Depende del build del servidor   | Imagen idéntica a la del CI        |
| Recomendado para        | Pruebas rápidas                  | **Producción**                     |

A partir de aquí usamos el camino **(B)**: es el que usaremos en el resto del curso.

---

## 2. Diferencias entre desarrollo y producción

El mismo proyecto se arranca de forma distinta según el entorno. No es solo un
cambio de credenciales: cambia la mentalidad. En desarrollo priorizamos la
comodidad y la iteración rápida; en producción, la estabilidad y la seguridad.

| Tema              | Desarrollo (`docker-compose.yml`)        | Producción (`docker-compose.prod.yml`)       |
| ----------------- | ---------------------------------------- | -------------------------------------------- |
| Origen de la app  | `build:` (compila el código local)       | `image:` del registry (no compila)           |
| Bind mount código | Sí, para ver cambios al instante         | No: la imagen ya lleva el código dentro       |
| `restart`         | `no` / ausente / `unless-stopped`        | `always` (sobrevive al reinicio del host)    |
| Puerto de la BD   | A veces publicado al host para depurar   | **No publicado**: solo red interna            |
| Credenciales      | `.env` con claves de prueba              | `.env.prod` con secrets reales y fuertes     |
| Debug             | Activado (trazas, recarga automática)    | Desactivado (no filtrar información)          |
| Logs              | Por consola, sin límite                  | Con **rotación** (no llenan el disco)         |

> El código Python es el mismo en ambos entornos. Lo que cambia vive en el
> compose y en el fichero de variables.

---

## 3. El `docker-compose.prod.yml`

El compose de producción está en
[`practica/docker-compose.prod.yml`](practica/docker-compose.prod.yml).
Repasemos cada decisión específica de producción.

### El servicio `app`

```yaml
  app:
    image: ${IMAGE:-usuario/cursodocker-app:1.0}
    restart: always
    ports:
      - "5001:5000"
    env_file:
      - .env.prod
    environment:
      POSTGRES_HOST: db
    depends_on:
      db:
        condition: service_healthy
    healthcheck:
      test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:5000/salud')\""]
      interval:     15s
      timeout:       5s
      retries:       3
      start_period: 15s
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
```

- **`image:` en vez de `build:`** — La diferencia más importante. El servidor no
  compila: descarga la imagen que ya publicamos en el registry. La sintaxis
  `${IMAGE:-usuario/cursodocker-app:1.0}` toma el valor de la variable `IMAGE`
  del `.env.prod`; si no existe, usa el respaldo tras `:-`. **Cambia `usuario`
  por tu usuario real de Docker Hub.**
- **`restart: always`** — En desarrollo bastaba con `unless-stopped`. En
  producción usamos `always`: si reinicias el servidor (un `reboot`, un corte de
  luz), el contenedor vuelve a arrancar solo. La app debe estar disponible sin
  intervención manual.
- **Sin bind mount del código** — En desarrollo montábamos `./app` para ver los
  cambios al instante. En producción no: el código viaja dentro de la imagen y
  no queremos que un fichero del host lo sobrescriba.
- **`healthcheck`** — Igual que en el Día 14. En producción es aún más útil:
  `docker compose ps` te dice de un vistazo si la app responde de verdad.
- **`logging` con rotación** — Sin esto, los logs crecen sin límite hasta llenar
  el disco del servidor (un problema clásico en self-hosting). Con
  `max-size: 10m` y `max-file: 3` Docker conserva como mucho 30 MB de logs por
  servicio y va rotando los ficheros antiguos.

### El servicio `db`

```yaml
  db:
    image: postgres:16
    restart: always
    # SIN puerto publicado al host
    env_file:
      - .env.prod
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval:     10s
      timeout:       5s
      retries:       5
      start_period: 20s
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
```

- **Sin `ports:`** — Esta es la decisión de seguridad clave. En producción **no
  publicamos el 5432 al host**. La app llega a la BD por el nombre de servicio
  `db` a través de la red interna de Compose; nadie de fuera puede conectarse a
  Postgres directamente. Una BD expuesta a internet es un objetivo de ataque
  constante.
- **Volumen con nombre `pgdata`** — Los datos reales viven aquí y deben
  persistir aunque recrees el contenedor. **Nunca uses `down -v` en el servidor
  a la ligera**: borra este volumen y con él todos los datos.
- **`init.sql`** — Mismo init que el Día 14: crea la tabla `tareas` y las
  6 tareas oficiales del curso. Solo se ejecuta la primera vez, cuando el volumen
  está vacío.

Fíjate también en lo que **no** hay: ni clave `version:` (obsoleta en Compose v2)
ni `build:`. Producción usa la imagen del registry, punto.

---

## 4. Variables de producción

En producción **no** reutilizamos las claves de prueba del `.env` de desarrollo.
Cada entorno tiene sus propias credenciales, y las de producción deben ser
fuertes y secretas.

La plantilla está en
[`practica/.env.prod.example`](practica/.env.prod.example):

```text
POSTGRES_USER=alumno
POSTGRES_DB=cursodocker
POSTGRES_PASSWORD=CAMBIA_ESTO_por_una_clave_larga_y_aleatoria
PORT=5000
IMAGE=tu_usuario_dockerhub/cursodocker-app:1.0
```

En el servidor, copia la plantilla y rellena valores reales:

```bash
cp .env.prod.example .env.prod
nano .env.prod
```

- **`POSTGRES_PASSWORD`** — Genera una clave larga y aleatoria, no la inventes a
  mano. Por ejemplo:

  ```bash
  openssl rand -base64 24
  ```

- **`IMAGE`** — Apunta a tu imagen del registry, con tu usuario de Docker Hub y
  la etiqueta de versión que publicaste (`1.0`).

> **`.env.prod` NUNCA se sube al repositorio.** Contiene secrets reales. Añádelo
> a tu `.gitignore`. Lo que sí va al repo es `.env.prod.example`, la plantilla
> sin valores sensibles.

---

## 5. Desplegar paso a paso

Conéctate al servidor por SSH (con el usuario sin root del Día 23) y sigue estos
pasos. Asumimos que el `docker-compose.prod.yml` y el `init.sql` ya están en el
servidor (vía `git clone` o copiados con `scp`).

```bash
# 1. Sitúate en el directorio del proyecto
cd ~/cursodocker/24_Desplegar_App/practica

# 2. Crea el fichero de variables de producción
cp .env.prod.example .env.prod
nano .env.prod                 # pon POSTGRES_PASSWORD e IMAGE reales

# 3. Inicia sesión en el registry (solo si la imagen es privada)
docker login

# 4. Descarga la imagen ya construida desde el registry
docker compose --env-file .env.prod -f docker-compose.prod.yml pull

# 5. Arranca el stack en segundo plano
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d

# 6. Comprueba el estado (ambos servicios deben llegar a 'healthy')
docker compose --env-file .env.prod -f docker-compose.prod.yml ps

# 7. Sigue los logs para confirmar que la app conecta con la BD
docker compose --env-file .env.prod -f docker-compose.prod.yml logs -f
```

> **Dos flags en cada comando, y conviene entender por qué:**
>
> - **`-f docker-compose.prod.yml`** elige el compose de producción; sin él,
>   Docker usaría el `docker-compose.yml` de desarrollo.
> - **`--env-file .env.prod`** carga las variables para la *interpolación* del
>   propio compose. Por defecto Compose solo lee el fichero `.env`, no
>   `.env.prod`. Sin este flag, `${IMAGE}` y las variables del healthcheck de la
>   BD (`${POSTGRES_USER}`, `${POSTGRES_DB}`) quedarían vacías y el `pull`/`up`
>   fallaría. Ojo: `env_file:` dentro del servicio inyecta variables *dentro del
>   contenedor*, pero no sirve para interpolar el propio YAML; para eso es
>   `--env-file`.
>
> Si te cansa repetirlos, puedes renombrar el compose a `compose.yaml` y el
> `.env.prod` a `.env` (Compose los detecta solos), pero en el curso los
> mantenemos explícitos para que se vea qué entorno usas.

---

## 6. Usar la imagen multi-arch en la Pi

Si tu servidor es una **Raspberry Pi (ARM64)**, aquí brilla el trabajo del
[Día 21](../21_Multiarquitectura/). Publicaste la imagen como **multi-arch**:
un mismo nombre y etiqueta (`usuario/cursodocker-app:1.0`) que contiene la
variante `amd64` y la variante `arm64`.

No tienes que hacer nada especial: al hacer `pull`, **Docker detecta la
arquitectura de la Pi y descarga automáticamente la variante `arm64`**. La misma
orden funciona igual en tu portátil `amd64` y en la Pi `arm64`.

```bash
# En la Raspberry Pi (ARM64) — exactamente los mismos comandos:
docker compose --env-file .env.prod -f docker-compose.prod.yml pull   # baja la variante arm64 sola
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d
```

Para confirmar que descargaste la variante correcta:

```bash
docker image inspect usuario/cursodocker-app:1.0 --format '{{.Architecture}}'
# → arm64   (en la Pi)
```

Si la imagen NO fuera multi-arch y solo tuviera la variante `amd64`, el `pull` en
la Pi fallaría o arrancaría con emulación lenta. Por eso el Día 21 era importante.

---

## 7. Comprobación post-despliegue

La app está arrancada; ahora confirmamos que **responde de verdad**.

```bash
# 1. Ambos servicios deben aparecer como 'healthy'
docker compose --env-file .env.prod -f docker-compose.prod.yml ps

# 2. La app responde al health-check
curl localhost:5001/salud
# → {"status":"ok"}

# 3. La app habla con la BD y devuelve las 6 tareas del curso
curl localhost:5001/tareas
# → {"tareas":[ ... 6 elementos ... ],"total":6}

# 4. Revisa los logs por si hay errores
docker compose --env-file .env.prod -f docker-compose.prod.yml logs --tail 30 app
```

Desde **otra máquina** de la red (o desde internet si el puerto está abierto en
el firewall del Día 23), usa la IP del servidor:

```bash
curl http://IP-del-servidor:5001/salud
# → {"status":"ok"}
```

Si `/salud` responde pero `/tareas` da error 500, casi siempre es un problema de
credenciales: revisa que `POSTGRES_PASSWORD` del `.env.prod` coincide con la que
usó la BD al crearse. Si cambiaste la clave **después** de crear el volumen,
tendrás que recrear el volumen (perdiendo los datos) o ajustar la clave dentro
de Postgres.

---

## 8. Actualizar el despliegue

Cuando publiques una nueva versión de la imagen en el registry, actualizar el
servidor es trivial:

```bash
docker compose --env-file .env.prod -f docker-compose.prod.yml pull   # baja la nueva imagen
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d   # recrea solo lo que cambió
```

Docker compara la imagen nueva con la que está corriendo y **recrea únicamente
los contenedores cuya imagen ha cambiado**; los demás los deja intactos. El
volumen `pgdata` se conserva, así que los datos no se pierden en una
actualización normal.

> Esto cubre la actualización básica. Las **copias de seguridad**, los rollbacks
> y el mantenimiento a fondo los veremos en el [Día 26](../26_Backups_Y_Mantenimiento/).

---

## 9. Resumen

| Concepto                       | Qué hicimos                                                        |
| ------------------------------ | ----------------------------------------------------------------- |
| Dos formas de desplegar        | Clone + build (simple) vs pull del registry (rápido, recomendado) |
| Dev vs prod                    | `image:` no `build:`, `restart: always`, sin bind mounts, secrets |
| `docker-compose.prod.yml`      | Imagen del registry, rotación de logs, BD sin puerto al host      |
| Variables de producción        | `.env.prod` con claves fuertes, nunca al repo                     |
| Despliegue                     | `pull` → `up -d` → `ps` → `logs`                                   |
| Multi-arch en la Pi            | Mismo `pull`; Docker elige la variante `arm64` sola               |
| Comprobación                   | `ps` healthy, `curl /salud`, `curl /tareas` (6 tareas)            |
| Actualizar                     | `pull` + `up -d` recrea solo lo cambiado                          |

Tu app ya corre en el servidor, accesible por `http://IP:5001`. Funciona, pero
todavía sirve por HTTP y por IP. En el siguiente día le pondremos un nombre
bonito y la protegeremos con HTTPS.

---

➡️ **Siguiente:** [Día 25 — Dominio y HTTPS](../25_Dominio_Y_HTTPS/)

🛠️ ¿Listo para practicar? Ve al [reto del día](reto.md).
