## Task 7: Día 06 — `06_Dockerfile_A_Fondo`

**Files:** `06_Dockerfile_A_Fondo/readme.md`, `practica/Dockerfile`, `practica/app.py` (**primera versión de la app Flask: un endpoint `/` que devuelve "Hola"**), `practica/requirements.txt`, `practica/.dockerignore`, `reto.md`.

**readme.md — secciones:** `WORKDIR`, `ENV`, `ARG`, `EXPOSE`; `ENTRYPOINT` vs `CMD` (tabla comparativa); `.dockerignore` y por qué; instalar dependencias con `pip install -r requirements.txt`; **nace el proyecto: app Flask mínima** (referencia al Curso de Python para el código); construir y servir en `-p 5000:5000`.

**practica/:** Flask app con un endpoint, `requirements.txt` (`flask`), Dockerfile que copia requirements, instala y ejecuta, `.dockerignore`.

**reto.md:** añadir un segundo endpoint `/salud` que devuelva `{"status":"ok"}` y reconstruir. Solución incluida.

**Verification:** Dockerfile válido; requirements correcto; (si hay Docker) `curl localhost:5000` responde.

