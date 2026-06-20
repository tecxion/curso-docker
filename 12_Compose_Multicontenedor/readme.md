# Día 12 — Compose multicontenedor

Hasta ahora usabas Docker Compose para levantar un solo servicio. Hoy das el salto real: **dos contenedores que se hablan entre sí** — la app Flask y una base de datos PostgreSQL — gestionados con un único `docker-compose.yml`.

Este es el momento en que todo el hilo conductor del curso cobra sentido: la app que nació en el Día 06 se conecta de verdad a la base de datos que montaste en el Día 10, y Compose hace que arrancar, parar y escalar el conjunto sea un solo comando.

---

## ¿Qué vas a aprender hoy?

- Definir **varios servicios** en un mismo `docker-compose.yml`.
- Usar `build:` para construir la imagen de la app desde un `Dockerfile`.
- Conectar servicios **por nombre** gracias a la red interna de Compose.
- Controlar el orden de arranque con `depends_on` (y entender su límite).
- Pasar variables de entorno desde un fichero `.env`.
- Persistir datos de PostgreSQL en un **volumen con nombre**.

---

## El proyecto multicontenedor

```text
┌─────────────────────────────────────────────────────┐
│                   Docker Compose                    │
│                                                     │
│   ┌────────────────┐       ┌───────────────────┐   │
│   │   app (Flask)  │──────▶│   db (Postgres)   │   │
│   │  build: ./app  │  red  │  image: postgres  │   │
│   │  puerto 5001   │ interna│  volumen: pgdata  │   │
│   └────────────────┘       └───────────────────┘   │
│                                                     │
│         red implícita: mi_proyecto_default          │
└─────────────────────────────────────────────────────┘
```

La app Flask habla con Postgres usando `db` como nombre de host — no una IP, no `localhost`, sino el **nombre del servicio** tal como aparece en el YAML.

---

## Estructura de la práctica

```text
practica/
├── app/
│   ├── app.py            ← Flask con conexión a Postgres
│   ├── Dockerfile        ← imagen de la app
│   └── requirements.txt  ← Flask + psycopg2
├── db/
│   └── init.sql          ← tabla tareas + datos iniciales
├── docker-compose.yml    ← orquestación de los dos servicios
└── .env.example          ← variables de entorno de ejemplo
```

---

## El `docker-compose.yml` paso a paso

```yaml
# Sin "version:" — la clave quedó obsoleta en Compose v2

services:

  # ──────────────────────────────────────────────
  # Servicio 1: la app Flask
  # ──────────────────────────────────────────────
  app:
    build: ./app           # Compose construye la imagen desde ./app/Dockerfile
    ports:
      - "5001:5000"        # Mapeo host:contenedor
                           # Nota Mac: el puerto 5000 del host colisiona con AirPlay
                           # → usamos 5001 externamente; dentro del contenedor sigue siendo 5000
    env_file:
      - .env               # Lee variables desde el fichero .env
    environment:
      POSTGRES_HOST: db    # el host de la BD es el NOMBRE del servicio, no una IP
    depends_on:
      - db                 # Levanta db ANTES que app (ver límite abajo)

  # ──────────────────────────────────────────────
  # Servicio 2: la base de datos
  # ──────────────────────────────────────────────
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    volumes:
      - pgdata:/var/lib/postgresql/data          # datos persistentes
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql  # crea la tabla al primer arranque

volumes:
  pgdata:   # volumen con nombre gestionado por Docker
```

---

## Redes implícitas en Compose

Cuando Compose levanta el proyecto, **crea automáticamente una red interna** llamada `<nombre_proyecto>_default`. Todos los servicios del mismo fichero quedan conectados a esa red.

Dentro de esa red, cada contenedor puede **resolver al resto por su nombre de servicio**:

```text
app  →  host="db"  →  Postgres (puerto 5432)
```

No necesitas declarar ninguna `networks:` explícita para este caso. Compose lo hace solo.

```python
# Dentro de app.py, la conexión usa el nombre "db" como host:
conn = psycopg2.connect(
    host="db",         # nombre del servicio en docker-compose.yml
    port=5432,
    user="usuario",
    password="clave",
    dbname="mi_bd"
)
```

---

## `depends_on` y su límite importante

`depends_on` garantiza que Docker **arranque el contenedor `db` antes que `app`**. Pero **no espera a que PostgreSQL esté realmente listo para aceptar conexiones** — solo a que el contenedor haya iniciado.

```yaml
depends_on:
  - db   # ← el contenedor arranca antes, pero Postgres puede tardar 2-5 s en estar listo
```

Resultado práctico: si la app intenta conectar en el primer segundo, puede fallar. Por eso hoy la app implementa un **bucle de reintento** al arrancar.

En el Día 13 verás cómo resolver esto de forma limpia con `healthcheck` — la solución oficial de Compose para esperar a que un servicio esté *realmente* listo.

---

## Variables de entorno con `.env`

Compose carga automáticamente un fichero llamado `.env` en el mismo directorio que el `docker-compose.yml`. Las variables de ese fichero se sustituyen en el YAML con la sintaxis `${VARIABLE}`:

```bash
# .env  (nunca lo subas a git — añádelo a .gitignore)
POSTGRES_USER=alumno
POSTGRES_PASSWORD=secreto123
POSTGRES_DB=cursodocker
```

Para la app Flask, `env_file: .env` inyecta esas mismas variables dentro del contenedor, donde las lee con `os.getenv()`.

El fichero `.env.example` que encontrarás en la práctica es la "plantilla pública" sin secretos reales — ese sí va al repositorio.

---

## Volumen para la base de datos

```yaml
volumes:
  pgdata:
```

Esta sección al final del YAML declara un **volumen con nombre** gestionado por Docker. PostgreSQL escribe sus datos en `/var/lib/postgresql/data` dentro del contenedor, que queda montado sobre ese volumen.

Ventaja: si haces `docker compose down` (sin `-v`), los datos sobreviven. Si haces `docker compose down -v`, el volumen se elimina y la BD parte de cero en el siguiente arranque.

---

## Flujo de trabajo habitual

```bash
# Copiar el ejemplo y rellenar con tus valores reales
cp .env.example .env
# (editar .env)

# Construir y levantar en segundo plano
docker compose up -d --build

# Ver logs de la app
docker compose logs app

# Comprobar que todo responde
curl localhost:5001/salud
curl localhost:5001/tareas

# Parar y borrar contenedores (datos persisten en pgdata)
docker compose down

# Parar y borrar TODO, incluido el volumen
docker compose down -v
```

---

## Endpoints disponibles hoy

| Endpoint         | Descripción                                      |
|------------------|--------------------------------------------------|
| `GET /`          | Mensaje de bienvenida con nombre del día          |
| `GET /salud`     | Health-check → `{"status": "ok"}`                |
| `GET /tareas`    | Lista todas las filas de la tabla `tareas` en JSON |

---

## Resumen

Hoy el proyecto pasó de un contenedor a dos. Aprendiste a:

- Construir la imagen de la app con `build:` y gestionar la BD con una imagen oficial.
- Conectar servicios por nombre de servicio gracias a la red interna de Compose.
- Usar `depends_on` sabiendo su límite (orden de arranque, no de disponibilidad real).
- Pasar credenciales de forma segura con `.env`.
- Persistir datos de Postgres con un volumen con nombre.

El siguiente paso natural es hacer que la app **espere activamente** a que Postgres esté listo — eso es exactamente lo que cubre mañana.

---

[Día 13 — Compose avanzado](../13_Compose_Avanzado/)
