# Día 06 — Curso de Docker — Dockerfile de la app Flask
# Parte del Día 06 — Dockerfile a Fondo → ../readme.md

# ── Imagen base ───────────────────────────────────────────────────────────────
# Usamos Python 3.12 en su variante "slim": imagen oficial, ligera,
# sin paquetes de desarrollo innecesarios.
FROM python:3.12-slim

# ── Directorio de trabajo ─────────────────────────────────────────────────────
# A partir de aquí todos los comandos (COPY, RUN, CMD) se ejecutan dentro
# de /app. Si la carpeta no existe, Docker la crea.
WORKDIR /app

# ── Dependencias: truco de caché ──────────────────────────────────────────────
# Copiamos requirements.txt ANTES que el resto del código.
# Motivo: Docker cachea cada capa. Si solo cambias app.py pero no
# requirements.txt, la capa de "pip install" no se repite → builds más rápidos.
COPY requirements.txt .

# Instalamos las dependencias de Python.
# --no-cache-dir evita guardar la caché de pip dentro de la imagen
# (la imagen queda más pequeña).
RUN pip install --no-cache-dir -r requirements.txt

# ── Código de la aplicación ───────────────────────────────────────────────────
# Ahora copiamos el resto. Si app.py cambia, solo se rehacen estas capas,
# no la de pip install.
COPY . .

# ── Variable de entorno ───────────────────────────────────────────────────────
# Puerto por defecto. app.py lo lee con os.environ.get("PORT", 5000).
ENV PORT=5000

# ── Puerto documentado ────────────────────────────────────────────────────────
# EXPOSE no abre el puerto; solo documenta que el contenedor escucha en 5000.
# El puerto real se publica con -p al hacer docker run.
EXPOSE 5000

# ── Comando de arranque ───────────────────────────────────────────────────────
# CMD define qué se ejecuta cuando arranca el contenedor.
# Forma de lista (JSON array): no pasa por un shell intermedio → más seguro.
CMD ["python", "app.py"]
