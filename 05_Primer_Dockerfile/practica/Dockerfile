# Día 05 — Curso de Docker — nuestra primera imagen
# Parte del readme: ../readme.md

# Imagen base: Python 3.12 en su versión "slim" (ligera).
# Todo Dockerfile debe empezar con FROM.
FROM python:3.12-slim

# Establecemos /app como directorio de trabajo dentro del contenedor.
# A partir de aquí todos los comandos (COPY, RUN, CMD) operan en /app.
# Si la carpeta no existe, Docker la crea.
WORKDIR /app

# Copiamos nuestro script desde el contexto de build (la carpeta practica/)
# al directorio de trabajo del contenedor (/app).
COPY app.py .

# Comando que se ejecutará cuando el contenedor arranque.
# Usamos la forma de lista (JSON array) para evitar un shell intermediario.
CMD ["python", "app.py"]
