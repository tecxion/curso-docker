# Día 17 — Curso de Docker — Dockerfile de la app Flask (con Nginx como reverse proxy)
# Parte del readme: ../readme.md
#
# Imagen base: python:3.12-slim
#   - slim: Debian sin paquetes extra; más pequeña que python:3.12.
#   - No usamos alpine porque psycopg2-binary necesita glibc (no musl).
#
# Nota importante sobre el puerto:
#   EXPOSE documenta el puerto interno de la app (5000).
#   En el docker-compose.yml de este día NO se mapea ese puerto al host.
#   El acceso externo ocurre a través del servicio 'nginx', no directamente.

FROM python:3.12-slim

WORKDIR /app

# ── Paso 1: dependencias ──────────────────────────────────────────────────────
# Copiamos requirements.txt antes que el código para aprovechar la caché:
# Docker solo reinstala paquetes cuando requirements.txt cambia.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Paso 2: código fuente ─────────────────────────────────────────────────────
COPY . .

# Puerto que usa la app internamente (no se publica al host en este día).
EXPOSE 5000

CMD ["python", "app.py"]
