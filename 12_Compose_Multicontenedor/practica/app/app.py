# Día 12 — Curso de Docker — App Flask multicontenedor con PostgreSQL
# Parte del readme: ../readme.md
#
# Esta versión de la app Flask se conecta a una base de datos PostgreSQL
# que corre en otro contenedor ("db"). La comunicación entre contenedores
# se hace por NOMBRE DE SERVICIO gracias a la red interna de Docker Compose.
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
# Esto evita credenciales "hardcodeadas" y permite cambiar la configuración
# sin recompilar la imagen. Los valores vienen del fichero .env vía Compose.
# ──────────────────────────────────────────────────────────────────────────────
DB_HOST = os.getenv("POSTGRES_HOST", "db")       # nombre del servicio en Compose
DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
DB_USER = os.getenv("POSTGRES_USER", "alumno")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "")
DB_NAME = os.getenv("POSTGRES_DB", "cursodocker")
PORT    = int(os.getenv("PORT", "5000"))


# ──────────────────────────────────────────────────────────────────────────────
# Función auxiliar: obtener una conexión a la BD.
# La usamos en cada endpoint para no mantener una conexión global abierta.
# ──────────────────────────────────────────────────────────────────────────────
def get_conn():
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
# "depends_on" en docker-compose.yml garantiza que el CONTENEDOR de Postgres
# arranca antes que el de la app, pero NO que Postgres esté listo para aceptar
# conexiones — puede tardar entre 2 y 5 segundos en inicializarse.
#
# Solución hoy: bucle de reintento con espera exponencial.
# Solución definitiva: healthcheck en docker-compose.yml (lo verás en el Día 13).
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
        "mensaje": "Día 12 — App Flask multicontenedor",
        "descripcion": "La app se conecta a PostgreSQL via Docker Compose",
        "endpoints": ["/", "/salud", "/tareas"],
    })


@app.route("/salud")
def salud():
    """Health-check básico. Responde siempre aunque la BD esté caída."""
    return jsonify({"status": "ok"})


@app.route("/tareas")
def tareas():
    """
    Devuelve todas las filas de la tabla 'tareas' en JSON.
    Demuestra que app y db se comunican por nombre de servicio ('db').
    """
    try:
        conn = get_conn()
        # RealDictCursor convierte cada fila en un dict {columna: valor}
        # para que jsonify pueda serializarlo directamente.
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT id, titulo, completada, creada_en::text FROM tareas ORDER BY id;")
        filas = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify({"tareas": list(filas), "total": len(filas)})
    except Exception as e:
        # Devolvemos el error en JSON para facilitar el diagnóstico
        return jsonify({"error": str(e)}), 500


# ──────────────────────────────────────────────────────────────────────────────
# Arranque
# ──────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Esperamos a que la BD esté disponible antes de servir peticiones
    esperar_bd()
    app.run(host="0.0.0.0", port=PORT)
