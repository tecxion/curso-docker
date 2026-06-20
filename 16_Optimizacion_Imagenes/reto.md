# Día 16 — Reto: optimizar el Dockerfile del proyecto

> Parte del [Día 16 — Optimización de imágenes](readme.md)

---

## Enunciado

El Dockerfile de la app del proyecto (construido en el [Día 14](../14_App_Python_Completa/))
ya usa `python:3.12-slim` y tiene el orden correcto de capas para la caché, pero le faltan
varias optimizaciones que has aprendido hoy.

El Dockerfile original está en `14_App_Python_Completa/practica/proyecto/app/Dockerfile`.
Ábrelo y analiza qué le falta.

### Tu objetivo

Partiendo del Dockerfile original, crea una versión mejorada aplicando **todas** las
buenas prácticas del Día 16:

1. **Usuario no-root**: crea un usuario `appuser` (uid 1001) y ejecuta la app con él.
2. **.dockerignore**: crea un `.dockerignore` para el directorio `app/` del proyecto,
   excluyendo al menos `__pycache__`, `.env`, `.git` y entornos virtuales.
3. **`--no-cache-dir`**: ya está presente en el original; asegúrate de que se mantiene.
4. **Combinar `RUN`**: si añades pasos de sistema (`apt-get`), hazlo en un solo `RUN`
   con la limpieza correspondiente en la misma capa.
5. **`LABEL`**: añade una etiqueta con el mantenedor o la versión.

### Puntos de verificación

```bash
# La imagen no corre como root
docker build -f Dockerfile.proyecto-opt -t dia16-proyecto-opt .
docker run --rm dia16-proyecto-opt whoami
# → debe devolver: appuser

# La capa de pip viene de caché si solo cambia app.py
# (modifica app.py, reconstruye, busca "CACHED" en la salida)
docker build -f Dockerfile.proyecto-opt -t dia16-proyecto-opt .
# → CACHED en los pasos de pip install

# Ver tamaño
docker images dia16-proyecto-opt
```

---

<details>
<summary><strong>Solución</strong> — despliega solo si quieres ver la respuesta</summary>

### `Dockerfile.proyecto-opt`

Colócalo en `14_App_Python_Completa/practica/proyecto/app/` (o en cualquier lugar
desde el que puedas hacer `docker build`).

```dockerfile
# Día 16 — Dockerfile optimizado del proyecto Flask + PostgreSQL
# Basado en el Dockerfile del Día 14; aplica todas las buenas prácticas del Día 16.

# ── Imagen base ───────────────────────────────────────────────────────────────
# python:3.12-slim: Debian mínimo, con glibc.
# psycopg2-binary necesita glibc → no usamos alpine.
FROM python:3.12-slim

# ── Metadatos ─────────────────────────────────────────────────────────────────
LABEL maintainer="Curso Docker" \
      version="16.0" \
      description="App Flask + PostgreSQL — imagen optimizada (Día 16)"

# ── Directorio de trabajo ─────────────────────────────────────────────────────
WORKDIR /app

# ── Dependencias — primero para aprovechar la caché ──────────────────────────
# Si solo cambia app.py, esta capa viene de caché → pip no reinstala nada.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Código fuente ─────────────────────────────────────────────────────────────
# Se copia DESPUÉS de instalar dependencias (ver orden de capas en readme.md §2).
# .dockerignore excluye __pycache__, .env, .git, venv…
COPY . .

# ── Usuario no-root ───────────────────────────────────────────────────────────
# La app no necesita ser root para escuchar en el puerto 5000.
# Usamos `useradd` (shadow-utils, binario puro) en lugar de `adduser` (script Perl
# de Debian) para evitar warnings "uninitialized value" en python:3.12-slim.
# --create-home:             crea /home/appuser
# --uid 1001:                UID explícito para permisos consistentes en volúmenes
# --shell /usr/sbin/nologin: sin shell de login (menor superficie de ataque)
# chown en el mismo RUN → una sola capa (ver Día 16 §3)
RUN useradd --create-home --uid 1001 --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

USER appuser

# ── Puerto ────────────────────────────────────────────────────────────────────
EXPOSE 5000

# ── Arranque ──────────────────────────────────────────────────────────────────
CMD ["python", "app.py"]
```

### `.dockerignore`

Créalo junto al Dockerfile (en el mismo directorio que el contexto de build).

```text
# .dockerignore para el proyecto Flask + PostgreSQL

# Caché de Python
__pycache__/
*.py[cod]
*.pyo

# Entornos virtuales
venv/
.venv/
env/

# Secretos y variables de entorno
.env
.env.*

# Control de versiones
.git/
.gitignore

# Herramientas de desarrollo
.pytest_cache/
*.egg-info/
dist/
build/

# Documentación (no necesaria en la imagen)
*.md

# Sistema operativo
.DS_Store
Thumbs.db
```

### Comandos para construir y verificar

```bash
# Desde el directorio app/ del proyecto (donde está el Dockerfile)
cd 14_App_Python_Completa/practica/proyecto/app

# Build
docker build -f Dockerfile.proyecto-opt -t dia16-proyecto-opt .

# Verificar usuario no-root
docker run --rm dia16-proyecto-opt whoami
# → appuser

# Ver tamaño
docker images dia16-proyecto-opt

# Ver capas
docker history dia16-proyecto-opt

# Demostrar caché: modificar app.py y reconstruir
# La capa de pip debe aparecer como CACHED
echo "# cambio" >> app.py
docker build -f Dockerfile.proyecto-opt -t dia16-proyecto-opt .
# → Step "RUN pip install ...": CACHED

# Limpiar
git checkout app.py   # o: cp app_backup.py app.py
docker rmi dia16-proyecto-opt
```

### Diferencia con el Dockerfile original

| Aspecto | Original (Día 14) | Optimizado (Día 16) |
|---|---|---|
| Imagen base | `python:3.12-slim` | `python:3.12-slim` (sin cambio) |
| Orden de capas para caché | Correcto | Correcto (sin cambio) |
| `--no-cache-dir` | Sí | Sí (sin cambio) |
| Usuario no-root | No (corre como root) | Sí (`appuser`, uid 1001) |
| `.dockerignore` | No incluido | Incluido |
| `LABEL` | No | Sí |

El mayor salto de seguridad es el usuario no-root: el contenedor deja de ejecutarse
como root, lo que limita el impacto potencial de una vulnerabilidad en la app.

</details>

---

[Volver al readme del día](readme.md) | [Día 17 — Nginx como reverse proxy](../17_Nginx_Reverse_Proxy/)
