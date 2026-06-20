# Día 13 — Curso de Docker — Dockerfile de la app Flask (Compose avanzado)
# Parte del readme: ../readme.md
#
# Imagen base: python:3.12-slim (sin curl ni wget — el healthcheck del Compose
# usa urllib de la biblioteca estándar de Python para evitar dependencias extra).
#
# Mismo patrón que el Día 12: copiar requirements primero para aprovechar
# la caché de capas, instalar dependencias, luego copiar el código.

FROM python:3.12-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos requirements PRIMERO — así Docker reutiliza la capa de instalación
# si el código cambia pero las dependencias no (mejor rendimiento en rebuilds)
COPY requirements.txt .

# Instalamos sin caché de pip para mantener la imagen pequeña
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el resto del código
COPY . .

# Documentamos el puerto que usa la app (no lo publica, solo lo anota)
EXPOSE 5000

# Comando por defecto al arrancar el contenedor
CMD ["python", "app.py"]
