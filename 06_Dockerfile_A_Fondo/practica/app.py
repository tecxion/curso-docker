# Día 06 — Curso de Docker — App Flask mínima, primera versión
# Parte del Día 06 — Dockerfile a Fondo → ../readme.md
#
# Esta app crecerá a lo largo del curso. Hoy solo tiene un endpoint.
# Para el código Python, consulta el Curso de Python:
# https://github.com/tecxion/Curso-Python

import os
from flask import Flask, jsonify

# Creamos la aplicación Flask
app = Flask(__name__)

# --- Endpoints ---

@app.route("/")
def saludo():
    """Devuelve un saludo en JSON."""
    return jsonify({"mensaje": "¡Hola desde Docker! App Flask — Día 06"})

# --- Arranque ---

if __name__ == "__main__":
    # Leemos el puerto de la variable de entorno PORT (valor por defecto: 5000).
    # IMPORTANTE: host="0.0.0.0" es obligatorio para que el contenedor
    # sea accesible desde el exterior; si usáramos "127.0.0.1" la app
    # solo escucharía dentro del contenedor y curl fallaría.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
