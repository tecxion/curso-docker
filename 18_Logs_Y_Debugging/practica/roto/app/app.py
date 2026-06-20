# Dia 18 -- Curso de Docker -- App Flask (stack roto)
import os
import time
import psycopg2
import psycopg2.extras
from flask import Flask, jsonify

app = Flask(__name__)

DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
DB_USER = os.getenv("POSTGRES_USER", "alumno")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "")
DB_NAME = os.getenv("POSTGRES_DB", "cursodocker")
PORT    = int(os.getenv("PORT", "5000"))


def get_conn():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASS,
        dbname=DB_NAME,
    )


def esperar_bd(max_intentos=10, espera_inicial=1.0):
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


@app.route("/")
def inicio():
    return jsonify({
        "mensaje": "Dia 18 -- Stack de diagnostico",
        "endpoints": {
            "GET /":       "este mensaje",
            "GET /salud":  "health-check",
            "GET /tareas": "lista las tareas",
        },
    })


@app.route("/salud")
def salud():
    return jsonify({"status": "ok"})


@app.route("/tareas")
def tareas():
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


if __name__ == "__main__":
    esperar_bd()
    app.run(host="0.0.0.0", port=PORT)
