# Día 14 — La app Python completa

Hoy es el día de la **consolidación**. Llevamos dos semanas construyendo, pieza a pieza, un stack Flask + PostgreSQL. En este punto tenemos todo lo necesario: un Dockerfile bien escrito, un Compose con healthchecks, variables de entorno separadas del código y datos persistentes con volúmenes. Es el momento de recoger todo eso, ordenarlo y dejarlo en un único proyecto limpio y autocontenido.

Este proyecto — `practica/proyecto/` — es **la versión definitiva** del hilo conductor del curso. A partir del Día 23 lo desplegaremos en producción paso a paso: en un VPS, con HTTPS, en una Raspberry Pi. Todo lo que construyamos a partir de aquí partirá de esta base.

> El código Python se entrega hecho y comentado. Si quieres profundizar en la sintaxis de Python, consulta el [Curso de Python](https://github.com/tecxion/Curso-Python).

---

## Por qué estructurar bien un proyecto

Cuando un proyecto vive en un único directorio con todos los archivos mezclados, cualquier cambio se vuelve frágil: modificar el Dockerfile puede romper algo que no tiene nada que ver, y localizar un fichero concreto requiere examinar todo el árbol. La solución es **separar código de configuración** y agrupar archivos por su función.

El principio es sencillo:

- **El código de la app** (Python, dependencias, Dockerfile) vive en su propio subdirectorio `app/`. Si mañana cambias el framework, solo tocas ese directorio.
- **El código de la base de datos** (SQL de inicialización) vive en `db/`. Si añades una migración, sabes exactamente dónde va.
- **La configuración de orquestación** (`docker-compose.yml`, `.env.example`) vive en la raíz del proyecto. Es el punto de entrada: quien llegue nuevo al repositorio arranca desde aquí.
- **Los secretos** (`.env`) nunca se suben al repositorio. El `.env.example` actúa como plantilla documentada.

Esta separación también mejora la caché de Docker: el `Dockerfile` copia `requirements.txt` primero, instala las dependencias, y solo entonces copia el código fuente. Si cambias código sin tocar dependencias, la capa más costosa (instalación de paquetes) se reutiliza desde caché.

---

## Árbol del proyecto

```text
practica/proyecto/
├── app/
│   ├── app.py            ← la aplicación Flask
│   ├── Dockerfile        ← imagen de la app
│   └── requirements.txt  ← dependencias Python fijadas
├── db/
│   └── init.sql          ← esquema + datos de ejemplo (se ejecuta solo la primera vez)
├── docker-compose.yml    ← orquestación completa con healthchecks
├── .env.example          ← plantilla de variables de entorno (SÍ va al repo)
├── .env                  ← valores reales (NO va al repo — créalo tú desde .env.example)
└── README.md             ← instrucciones del proyecto (para cuando viva en su propio repo)
```

---

## La aplicación Flask

La app expone tres endpoints sobre el puerto `5000` (mapeado al `5001` del host en Mac para evitar conflicto con AirPlay Receiver).

| Endpoint      | Método | Descripción                                              |
|---------------|--------|----------------------------------------------------------|
| `/`           | GET    | Mensaje de bienvenida e índice de endpoints              |
| `/salud`      | GET    | Health-check — devuelve `{"status": "ok"}` con HTTP 200  |
| `/tareas`     | GET    | Lista todas las tareas de la base de datos en JSON       |

### Código completo — `app/app.py`

```python
# Día 14 — Curso de Docker — App Flask completa y consolidada
# Parte del readme: ../readme.md
#
# Esta es la versión "oficial" del hilo conductor del curso.
# A partir de este día el proyecto no cambia de estructura, solo crece.
#
# Para más detalle sobre el código Python, consulta el Curso de Python:
# https://github.com/tecxion/Curso-Python

import os
import time
import psycopg2
import psycopg2.extras
from flask import Flask, jsonify

app = Flask(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# Configuración: todos los parámetros vienen de variables de entorno.
# Los valores se inyectan desde el fichero .env a través de Compose.
# ──────────────────────────────────────────────────────────────────────────────
DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
DB_USER = os.getenv("POSTGRES_USER", "alumno")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "")
DB_NAME = os.getenv("POSTGRES_DB", "cursodocker")
PORT    = int(os.getenv("PORT", "5000"))


def get_conn():
    """Devuelve una conexión nueva a PostgreSQL."""
    return psycopg2.connect(
        host=DB_HOST, port=DB_PORT,
        user=DB_USER, password=DB_PASS,
        dbname=DB_NAME,
    )


# ──────────────────────────────────────────────────────────────────────────────
# Reintento de conexión al arrancar.
#
# Con depends_on: condition: service_healthy, Compose ya espera a que Postgres
# esté listo antes de iniciar este contenedor. Mantenemos el bucle por si la BD
# se reinicia inesperadamente después del arranque o en entornos sin healthcheck.
# ──────────────────────────────────────────────────────────────────────────────
def esperar_bd(max_intentos: int = 10, espera_inicial: float = 1.0):
    """Intenta conectar a Postgres hasta max_intentos veces antes de rendirse."""
    intento = 0
    espera = espera_inicial
    while intento < max_intentos:
        try:
            conn = get_conn()
            conn.close()
            print(f"[app] BD lista (intento {intento + 1})", flush=True)
            return True
        except psycopg2.OperationalError as e:
            intento += 1
            print(
                f"[app] BD no disponible (intento {intento}/{max_intentos}): {e}. "
                f"Reintentando en {espera:.1f}s...",
                flush=True,
            )
            time.sleep(espera)
            espera = min(espera * 1.5, 10)   # retroceso exponencial, tope 10 s
    print("[app] No se pudo conectar a la BD tras varios intentos.", flush=True)
    return False


# ──────────────────────────────────────────────────────────────────────────────
# Endpoints
# ──────────────────────────────────────────────────────────────────────────────

@app.route("/")
def inicio():
    """Raíz — índice de la API."""
    return jsonify({
        "mensaje": "Día 14 — La app Python completa (versión oficial del curso)",
        "descripcion": "Stack Flask + PostgreSQL consolidado. Base para los días 23-30.",
        "endpoints": {
            "GET /":       "este mensaje",
            "GET /salud":  "health-check de la app",
            "GET /tareas": "lista todas las tareas de la BD",
        },
    })


@app.route("/salud")
def salud():
    """
    Health-check de la aplicación.
    El healthcheck de docker-compose.yml hace una petición a este endpoint.
    Responde siempre con 200 aunque la BD esté temporalmente caída.
    """
    return jsonify({"status": "ok"})


@app.route("/tareas")
def tareas():
    """
    Devuelve todas las filas de la tabla 'tareas' en JSON.
    Demuestra la comunicación app → db por nombre de servicio Docker.
    """
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT id, titulo, completada, creada_en::text FROM tareas ORDER BY id;")
        filas = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify({"tareas": list(filas), "total": len(filas)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ──────────────────────────────────────────────────────────────────────────────
# Arranque
# ──────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    esperar_bd()
    app.run(host="0.0.0.0", port=PORT)
```

### Dependencias — `app/requirements.txt`

```text
flask==3.1.1
psycopg2-binary==2.9.10
```

Las versiones están fijadas explícitamente para garantizar que la imagen es **reproducible**: el mismo `docker build` hoy y dentro de seis meses produce exactamente el mismo resultado.

### Imagen — `app/Dockerfile`

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# requirements PRIMERO → la capa de pip se cachea aunque cambie app.py
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["python", "app.py"]
```

---

## La base de datos

`db/init.sql` se monta en `/docker-entrypoint-initdb.d/` del contenedor `postgres:16`. PostgreSQL lo ejecuta **solo la primera vez** que el volumen está vacío. En arranques sucesivos los datos ya existen y este script se ignora.

La tabla `tareas` es el modelo de datos del curso desde el Día 10. A partir de hoy tiene **seis tareas oficiales** que reflejan el temario real:

```sql
INSERT INTO tareas (titulo, completada) VALUES
    ('Instalar Docker y Docker Desktop',     TRUE),
    ('Entender imágenes y contenedores',     TRUE),
    ('Escribir el primer Dockerfile',        TRUE),
    ('Conectar Flask con PostgreSQL',        TRUE),
    ('Usar volúmenes y redes en Compose',    TRUE),
    ('Añadir healthchecks al Compose',       FALSE);
```

---

## El Compose

`docker-compose.yml` orquesta los dos servicios con:

- **`restart: unless-stopped`** — recuperación automática ante caídas.
- **Healthcheck en `db`** — `pg_isready` confirma que Postgres acepta conexiones.
- **Healthcheck en `app`** — `urllib` de Python comprueba que `/salud` responde con 200.
- **`depends_on: condition: service_healthy`** — la app no arranca hasta que `db` pasa su healthcheck.
- **Sin clave `version:`** — obsoleta desde Compose v2; se omite siguiendo la especificación actual.

---

## Cómo arrancar el proyecto de cero

```bash
# 1. Entra en la carpeta del proyecto
cd practica/proyecto

# 2. Crea tu .env con los valores reales (edítalo antes de arrancar en producción)
cp .env.example .env

# 3. Construye las imágenes y arranca los contenedores en segundo plano
docker compose up -d --build

# 4. Espera unos segundos y comprueba el estado
docker compose ps

# 5. Prueba la app
curl localhost:5001/
curl localhost:5001/salud
curl localhost:5001/tareas

# 6. Ver los logs si algo va mal
docker compose logs -f app

# 7. Parar y eliminar todo (incluido el volumen de Postgres)
docker compose down -v
```

La secuencia de arranque observada en los logs es:

```text
db      | database system is ready to accept connections
app     | [app] BD lista (intento 1)
app     | * Running on all addresses (0.0.0.0)
app     | * Running on http://127.0.0.1:5000
```

---

## Este es el proyecto que desplegaremos

A partir del **Día 23** este mismo proyecto saldrá del entorno local y se desplegará en producción. En los días intermedios (15-22) aprenderemos las técnicas que harán esa transición posible: multi-stage builds para imágenes más pequeñas, gestión de secretos, HTTPS con Let's Encrypt y mucho más. Cada mejora se aplicará sobre esta base sin cambiar la estructura.

---

## Resumen

| Qué                       | Dónde                         |
|---------------------------|-------------------------------|
| Código de la app          | `practica/proyecto/app/`      |
| Imagen Docker de la app   | `practica/proyecto/app/Dockerfile` |
| Esquema y datos de la BD  | `practica/proyecto/db/init.sql` |
| Orquestación              | `practica/proyecto/docker-compose.yml` |
| Secretos (plantilla)      | `practica/proyecto/.env.example` |

Un solo comando: `docker compose up -d --build`. Todo lo demás es automático.

---

[Día 15 — Multi-stage builds](../15_Multistage_Builds/)
