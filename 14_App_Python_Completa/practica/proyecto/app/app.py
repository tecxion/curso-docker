# Día 14 — Curso de Docker — App Flask completa y consolidada
# Parte del readme: ../../../readme.md
#
# Esta es la versión "oficial" del hilo conductor del curso.
# A partir de este día el proyecto no cambia de estructura, solo crece.
# Los días 23-30 desplegarán este mismo proyecto en producción.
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
# Nunca escribas credenciales directamente en el código.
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
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASS,
        dbname=DB_NAME,
    )


# ──────────────────────────────────────────────────────────────────────────────
# Reintento de conexión al arrancar.
#
# Con depends_on: condition: service_healthy en docker-compose.yml, Compose ya
# garantiza que Postgres está listo antes de iniciar este contenedor.
# Mantenemos el bucle de reintento como medida de seguridad extra: si la BD
# se reinicia inesperadamente después del arranque, la app intentará reconectar
# en lugar de fallar inmediatamente.
# ──────────────────────────────────────────────────────────────────────────────
def esperar_bd(max_intentos: int = 10, espera_inicial: float = 1.0):
    """
    Intenta conectar a Postgres hasta max_intentos veces antes de rendirse.
    Usa retroceso exponencial entre intentos (espera crece con cada fallo,
    hasta un máximo de 10 segundos) para no saturar la BD con peticiones.
    """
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
    """
    Raíz — índice de la API.
    Devuelve un mensaje de bienvenida y la lista de endpoints disponibles.
    """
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

    El healthcheck de docker-compose.yml hace una petición HTTP a este endpoint
    para determinar si el contenedor está operativo:
      test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:5000/salud')\""]

    Responde siempre con 200 aunque la BD esté temporalmente caída:
    el health-check de la APP solo mide que Flask está corriendo, no el estado
    de la BD (que tiene su propio healthcheck con pg_isready).
    """
    return jsonify({"status": "ok"})


@app.route("/tareas")
def tareas():
    """
    Devuelve todas las filas de la tabla 'tareas' en JSON.

    Demuestra la comunicación app → db por nombre de servicio Docker:
    la app se conecta al host 'db', que Docker resuelve automáticamente
    a la IP del contenedor de PostgreSQL en la red interna del Compose.
    """
    try:
        conn = get_conn()
        # RealDictCursor devuelve cada fila como un dict {columna: valor}
        # en lugar de una tupla — más fácil de serializar a JSON.
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(
            "SELECT id, titulo, completada, creada_en::text FROM tareas ORDER BY id;"
        )
        filas = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify({"tareas": list(filas), "total": len(filas)})
    except Exception as e:
        # Devolvemos el error como JSON con código 500 para facilitar el diagnóstico
        return jsonify({"error": str(e)}), 500


# ──────────────────────────────────────────────────────────────────────────────
# Arranque
# ──────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    esperar_bd()                       # espera a que Postgres esté disponible
    app.run(host="0.0.0.0", port=PORT) # escucha en todas las interfaces del contenedor
