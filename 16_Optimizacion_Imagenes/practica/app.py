# Día 16 — Curso de Docker — App Flask mínima para demostrar optimización de imágenes
# Parte del readme: ../readme.md
#
# Esta app es intencionalmente simple: solo importa Flask y responde a dos rutas.
# El objetivo es tener algo que construir y medir, sin depender de PostgreSQL,
# para que el build funcione de forma autónoma durante las pruebas del día.
#
# Para más detalle sobre el código Python, consulta el Curso de Python:
# https://github.com/tecxion/Curso-Python

import os
from flask import Flask, jsonify

app = Flask(__name__)

PORT = int(os.getenv("PORT", "5000"))


@app.route("/")
def inicio():
    """Raíz — mensaje de bienvenida."""
    return jsonify({
        "mensaje": "Día 16 — Imagen optimizada",
        "descripcion": "Flask corriendo con imagen slim, usuario no-root y .dockerignore.",
        "endpoints": {
            "GET /":      "este mensaje",
            "GET /salud": "health-check",
        },
    })


@app.route("/salud")
def salud():
    """Health-check simple."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
