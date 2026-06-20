# Día 14 — Curso de Docker — Dockerfile de la app Flask (versión oficial)
# Parte del readme: ../../../readme.md
#
# Imagen base: python:3.12-slim
#   - slim: Debian sin paquetes extra; mucho más pequeña que python:3.12.
#   - No usamos alpine porque psycopg2-binary necesita glibc (no musl).
#   - En el Día 15 aprenderemos multi-stage builds para reducir el tamaño aún más.
#
# El healthcheck de Compose usa urllib (biblioteca estándar de Python) para no
# necesitar curl ni wget, que no están disponibles en esta imagen base.

FROM python:3.12-slim

# Directorio de trabajo dentro del contenedor.
# Todos los COPY y CMD siguientes son relativos a este directorio.
WORKDIR /app

# ── Paso 1: dependencias ──────────────────────────────────────────────────────
# Copiamos requirements.txt ANTES que el resto del código.
# Así Docker puede reutilizar esta capa desde caché aunque app.py cambie:
# solo reinstala paquetes cuando requirements.txt cambia de verdad.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
#     └─ --no-cache-dir: no guarda la caché de pip en la imagen → imagen más pequeña

# ── Paso 2: código fuente ─────────────────────────────────────────────────────
# Copiamos el resto del directorio app/ al contenedor.
COPY . .

# Documenta el puerto que usa la app (no lo publica, eso lo hace Compose).
EXPOSE 5000

# Comando por defecto al arrancar el contenedor.
CMD ["python", "app.py"]
