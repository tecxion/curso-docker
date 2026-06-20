## Task 6: Día 05 — `05_Primer_Dockerfile`

**Files:** `05_Primer_Dockerfile/readme.md`, `practica/Dockerfile`, `practica/app.py` (script Python mínimo que imprime algo), `reto.md`.

**readme.md — secciones:** qué es un Dockerfile; `FROM`, `RUN`, `COPY`, `CMD`; `docker build -t nombre .`; el contexto de build (`.`); ejecutar la imagen creada; iterar (cambiar código → rebuild).

**practica/Dockerfile:** `FROM python:3.12-slim`, `WORKDIR /app`, `COPY app.py .`, `CMD ["python", "app.py"]`. **practica/app.py:** script que imprime un mensaje.

**reto.md:** modificar el script para que lea una variable de entorno y reconstruir. Solución incluida.

**Verification:** Dockerfile sintácticamente correcto; (si hay Docker) `docker build` + `docker run` imprime el mensaje.

