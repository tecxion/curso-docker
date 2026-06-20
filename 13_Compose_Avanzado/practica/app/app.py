# Día 13 — Curso de Docker — App Flask con healthcheck y Compose avanzado
# Parte del readme: ../readme.md
#
# Evolución del Día 12: misma app Flask + PostgreSQL, pero ahora el healthcheck
# de docker-compose.yml consulta el endpoint /salud para determinar si el
# contenedor está operativo. La función esperar_bd() se mantiene como cinturón
# de seguridad, aunque ya no es imprescindible para el arranque gracias al
# depends_on condicional.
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
# Configuración: leemos todos los parámetros desde variables de entorno.
# Los valores vienen del fichero .env vía Compose.
# ──────────────────────────────────────────────────────────────────────────────
DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
DB_USER = os.getenv("POSTGRES_USER", "alumno")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "")
DB_NAME = os.getenv("POSTGRES_DB", "cursodocker")
PORT    = int(os.getenv("PORT", "5000"))


def get_conn():
    """Devuelve una conexión a PostgreSQL."""
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASS,
        dbname=DB_NAME,
    )


# ──────────────────────────────────────────────────────────────────────────────
# Reintento de conexión al arrancar (cinturón de seguridad).
#
# Con depends_on: condition: service_healthy en docker-compose.yml, Compose
# ya garantiza que Postgres está listo antes de iniciar este contenedor.
# Mantenemos el bucle de reintento por si la BD se reinicia inesperadamente
# después del arranque o en entornos sin healthcheck configurado.
# ──────────────────────────────────────────────────────────────────────────────
def esperar_bd(max_intentos: int = 10, espera_inicial: float = 1.0):
    """Intenta conectar a Postgres hasta max_intentos veces antes de rendirse."""
    intento = 0
    espera = espera_inicial
    while intento < max_intentos:
        try:
            conn = get_conn()
            conn.close()
            print(f"[app] Conexión a la BD establecida (intento {intento + 1})", flush=True)
            return True
        except psycopg2.OperationalError as e:
            intento += 1
            print(
                f"[app] BD no disponible aún (intento {intento}/{max_intentos}): {e}. "
                f"Reintentando en {espera}s...",
                flush=True,
            )
            time.sleep(espera)
            espera = min(espera * 1.5, 10)  # retroceso exponencial, tope 10 s
    print("[app] No se pudo conectar a la BD tras varios intentos.", flush=True)
    return False


# ──────────────────────────────────────────────────────────────────────────────
# Endpoints
# ──────────────────────────────────────────────────────────────────────────────

@app.route("/")
def inicio():
    """Mensaje de bienvenida con información del día."""
    return jsonify({
        "mensaje": "Día 13 — Compose avanzado: healthcheck + restart + override",
        "descripcion": "Stack Flask + PostgreSQL con healthcheck y depends_on condicional",
        "endpoints": ["/", "/salud", "/tareas"],
    })


@app.route("/salud")
def salud():
    """
    Health-check de la aplicación.
    Este endpoint es el que consulta el healthcheck del docker-compose.yml:
      test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:5000/salud')\""]
    Responde siempre con 200 aunque la BD esté temporalmente caída.
    """
    return jsonify({"status": "ok"})


@app.route("/tareas")
def tareas():
    """
    Devuelve todas las filas de la tabla 'tareas' en JSON.
    Demuestra que app y db se comunican por nombre de servicio ('db').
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
