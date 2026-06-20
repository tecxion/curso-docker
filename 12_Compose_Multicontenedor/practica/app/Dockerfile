# Día 12 — Curso de Docker — Dockerfile de la app Flask multicontenedor
# Parte del readme: ../readme.md
#
# Mismo patrón que el Día 06: python:3.12-slim, copiar requirements primero
# para aprovechar la caché de capas, instalar dependencias y copiar el código.

FROM python:3.12-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos requirements PRIMERO — así Docker reutiliza la capa de instalación
# si el código cambia pero las dependencias no (mejor rendimiento en rebuilds)
COPY requirements.txt .

# Instalamos sin caché de pip para mantener la imagen pequeña
RUN pip install --no-cache-dir -r requirements.txt

# Ahora copiamos el resto del código
COPY . .

# Documentamos el puerto que usa la app (no lo publica, solo lo anota)
EXPOSE 5000

# Comando por defecto al arrancar el contenedor
CMD ["python", "app.py"]
