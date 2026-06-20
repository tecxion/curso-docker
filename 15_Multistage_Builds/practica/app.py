# Día 15 — Curso de Docker — App Flask mínima para demostrar multi-stage builds
# Parte del readme: ../readme.md
#
# Propósito: app lo más sencilla posible que importe psycopg2 (compilado desde fuente)
# para que el Dockerfile.singlestage y el Dockerfile.multistage tengan algo real que
# compilar. NO necesita una BD corriendo para que la imagen se construya correctamente.
#
# Para más detalle sobre el código Python, consulta el Curso de Python:
# https://github.com/tecxion/Curso-Python

import os
from flask import Flask, jsonify

# Solo importamos psycopg2 para forzar que la imagen tenga el paquete compilado.
# La conexión real a la BD es opcional y solo se intenta en el endpoint /bd.
import psycopg2

app = Flask(__name__)

PORT = int(os.getenv("PORT", "5000"))


@app.route("/")
def inicio():
    """Raíz — demuestra que Flask arranca correctamente en la imagen."""
    return jsonify({
        "mensaje": "Día 15 — Multi-stage build funcionando",
        "psycopg2": psycopg2.__version__,
        "descripcion": (
            "Esta imagen fue construida con multi-stage: "
            "las herramientas de compilación (build-essential, libpq-dev) "
            "solo están en la etapa builder, NO en esta imagen final."
        ),
    })


@app.route("/salud")
def salud():
    """Health-check básico para el contenedor."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
