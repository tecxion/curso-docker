# Día 17 — Curso de Docker — App Flask completa (con Nginx como reverse proxy)
# Parte del readme: ../readme.md
#
# Diferencia respecto al Día 14: esta app ya no publica su puerto al host.
# El acceso externo se hace SIEMPRE a través de Nginx (puerto 8080 del host → 80
# del contenedor Nginx → 5000 del contenedor app).
#
# El código de Flask no cambia: no necesita saber que hay un proxy delante.
# La transparencia del proxy es precisamente uno de sus puntos fuertes.
#
# Para más detalle sobre el código Python, consulta el Curso de Python:
# https://github.com/tecxion/Curso-Python

import os
import time
import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request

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
# ──────────────────────────────────────────────────────────────────────────────
def esperar_bd(max_intentos: int = 10, espera_inicial: float = 1.0):
    """
    Intenta conectar a Postgres hasta max_intentos veces antes de rendirse.
    Usa retroceso exponencial entre intentos para no saturar la BD.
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
            espera = min(espera * 1.5, 10)
    print("[app] No se pudo conectar a la BD tras varios intentos.", flush=True)
    return False


# ──────────────────────────────────────────────────────────────────────────────
# Endpoints
# ──────────────────────────────────────────────────────────────────────────────

@app.route("/")
def inicio():
    """
    Raíz — índice de la API.
    Incluye la IP real del cliente (propagada por Nginx mediante X-Real-IP).
    """
    # request.headers.get devuelve None si la cabecera no existe;
    # eso ocurre si llamas directamente a Flask sin pasar por Nginx.
    ip_cliente = request.headers.get("X-Real-IP", request.remote_addr)

    return jsonify({
        "mensaje": "Día 17 — App Flask detrás de Nginx (reverse proxy)",
        "descripcion": "Nginx recibe las peticiones y las reenvía a esta app.",
        "ip_cliente": ip_cliente,   # IP real, no la IP del proxy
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
    Nginx y el healthcheck de Compose usan este endpoint para verificar
    que Flask está vivo y respondiendo.
    """
    return jsonify({"status": "ok"})


@app.route("/tareas")
def tareas():
    """
    Devuelve todas las filas de la tabla 'tareas' en JSON.
    Demuestra la cadena completa: Nginx → Flask → PostgreSQL.
    """
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(
            "SELECT id, titulo, completada, creada_en::text FROM tareas ORDER BY id;"
        )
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
