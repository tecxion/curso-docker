# Día 16 — Optimización de imágenes

Las imágenes Docker pueden crecer sin control si no prestas atención. Una imagen pesada ralentiza los despliegues, ocupa más almacenamiento en tu Raspberry Pi o VPS, y expone más superficie de ataque. Hoy aprenderás las técnicas concretas para mantener tus imágenes pequeñas, rápidas de construir y más seguras.

---

## 1. Elegir la imagen base correcta

La elección de la imagen base es la decisión más importante y la que más impacto tiene en el tamaño final.

### Las tres opciones habituales para Python

```text
python:3.12           →  ~1.0 GB   (Debian completo)
python:3.12-slim      →  ~130 MB   (Debian sin paquetes de desarrollo)
python:3.12-alpine    →  ~55 MB    (Alpine Linux)
gcr.io/distroless/python3  →  ~50 MB  (sin shell, sin gestor de paquetes)
```

#### `slim` — la elección del curso

`python:3.12-slim` es Debian sin paquetes de desarrollo (gcc, make, man-pages…). Es la imagen base que usamos en este curso porque:

- Usa **glibc**, la misma biblioteca C de la mayoría de paquetes compilados.
- **psycopg2-binary** (y muchas otras ruedas precompiladas) requieren glibc y se instalan sin problemas.
- Tiene shell (`/bin/sh`) para depurar en desarrollo.
- Ofrece un buen equilibrio tamaño / compatibilidad.

#### `alpine` — pequeña pero con trampa en Python

Alpine usa **musl** en lugar de glibc. Eso significa:

- Muchas ruedas (`*.whl`) precompiladas **no funcionan** — hay que compilarlas desde el código fuente, lo que puede requerir instalar `gcc`, `musl-dev`, cabeceras de desarrollo, etc.
- El proceso de build es más lento y la imagen final puede acabar siendo igual de grande (o mayor) que con `slim`.
- Algunos paquetes tienen comportamientos sutilmente distintos con musl (diferencias en localización, llamadas al sistema, etc.).
- **Recomendación:** usa Alpine solo si controlas exactamente qué paquetes Python necesitas y todos tienen ruedas Alpine disponibles. Para la app del curso con psycopg2, no es la mejor elección.

#### `distroless` — mínima superficie, sin shell

Las imágenes `distroless` de Google contienen solo el runtime necesario: sin shell, sin gestores de paquetes, sin utilidades de sistema. Ventajas y desventajas:

| Ventaja | Desventaja |
|---|---|
| Superficie de ataque mínima | Sin `/bin/sh` — no puedes hacer `docker exec -it ... sh` |
| Imagen muy pequeña | Difícil de depurar en producción |
| Buena práctica de seguridad | Requiere multi-stage build para construir |

```dockerfile
# Ejemplo de distroless con multi-stage
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --target=/app/packages -r requirements.txt

FROM gcr.io/distroless/python3-debian12
COPY --from=builder /app/packages /app/packages
COPY app.py /app/
ENV PYTHONPATH=/app/packages
WORKDIR /app
CMD ["app.py"]
```

### Resumen de elección

```text
Desarrollo activo / depuración frecuente  →  python:3.12-slim
Máxima compatibilidad de ruedas Python    →  python:3.12-slim
Producción con seguridad máxima           →  distroless (+ multi-stage)
Proyectos sin ruedas precompiladas        →  alpine (evaluar caso a caso)
```

---

## 2. El orden de instrucciones y la caché de capas

Docker construye imágenes capa a capa. Cada instrucción (`FROM`, `COPY`, `RUN`…) genera una capa. Docker guarda cada capa en caché. Si una capa cambia, **esa capa y todas las siguientes se reconstruyen desde cero**.

La regla de oro: **lo que cambia menos va primero; lo que cambia más, al final**.

### Ejemplo malo — orden incorrecto

```dockerfile
FROM python:3.12-slim
WORKDIR /app

# ❌ Copiamos TODO el código primero...
COPY . .

# ...y luego instalamos dependencias
# Si app.py cambia → esta capa se invalida → pip reinstala TODO
RUN pip install --no-cache-dir -r requirements.txt

CMD ["python", "app.py"]
```

Resultado: cada vez que modificas `app.py`, Docker reinstala todos los paquetes. En un proyecto con 20 dependencias eso puede costar 2-3 minutos en cada build.

### Ejemplo correcto — orden para aprovechar la caché

```dockerfile
FROM python:3.12-slim
WORKDIR /app

# ✅ Paso 1: solo el archivo de dependencias
COPY requirements.txt .

# Esta capa solo se invalida cuando requirements.txt cambia.
# Si solo cambias app.py, esta capa viene de caché → build casi instantáneo.
RUN pip install --no-cache-dir -r requirements.txt

# ✅ Paso 2: el código fuente (cambia con frecuencia)
COPY . .

CMD ["python", "app.py"]
```

Resultado: al cambiar `app.py`, Docker reutiliza la capa de pip desde caché y solo copia el código nuevo. Un build que tardaba 3 minutos pasa a durar segundos.

### Visualización del flujo de caché

```text
Cambio en app.py:

  FROM python:3.12-slim         → CACHED ✓
  WORKDIR /app                  → CACHED ✓
  COPY requirements.txt .       → CACHED ✓  (requirements.txt no cambió)
  RUN pip install ...           → CACHED ✓  (depende de la capa anterior)
  COPY . .                      → RUN    ← solo esta capa se reconstruye
  CMD [...]                     → RUN

Cambio en requirements.txt:

  FROM python:3.12-slim         → CACHED ✓
  WORKDIR /app                  → CACHED ✓
  COPY requirements.txt .       → RUN    ← capa invalidada
  RUN pip install ...           → RUN    ← se reinstalan paquetes
  COPY . .                      → RUN
  CMD [...]                     → RUN
```

---

## 3. Combinar comandos `RUN` y limpiar en la misma capa

Cada instrucción `RUN` crea una capa. Si instalas paquetes en una capa y los limpias en otra, Docker guarda ambas capas — el archivo borrado sigue ocupando espacio en la capa anterior.

### Ejemplo malo — limpieza en capa separada

```dockerfile
# ❌ La caché de apt queda guardada en la primera capa aunque la borremos después
RUN apt-get update && apt-get install -y curl
RUN rm -rf /var/lib/apt/lists/*  # demasiado tarde: la primera capa ya es fija
```

### Ejemplo correcto — todo en una sola capa

```dockerfile
# ✅ Instalación y limpieza en el mismo RUN → un solo diff en el sistema de archivos
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libpq-dev \
        gcc \
    && rm -rf /var/lib/apt/lists/*
#              └─ borra la caché de apt en la misma capa → no ocupa espacio en la imagen
```

Flags importantes:
- `--no-install-recommends`: no instala paquetes recomendados (solo los estrictamente necesarios).
- `rm -rf /var/lib/apt/lists/*`: elimina los índices de apt descargados durante el update.

Lo mismo aplica para operaciones de descarga:

```dockerfile
# Descargar, usar y limpiar en un solo RUN
RUN curl -O https://example.com/tool.tar.gz && \
    tar -xzf tool.tar.gz && \
    make install && \
    rm -f tool.tar.gz
```

---

## 4. `.dockerignore` — reducir el contexto de build

Cuando ejecutas `docker build`, Docker envía al daemon el **contexto de build**: el contenido del directorio que le indicas (normalmente `.`). Si ese directorio contiene gigabytes de logs, entornos virtuales o el repositorio git completo, el build tarda más y puede incluir archivos sensibles en la imagen.

El fichero `.dockerignore` funciona igual que `.gitignore`: lista patrones de archivos que Docker debe excluir del contexto.

```text
# .dockerignore
# ── Caché de Python ──────────────────────────────────────────────────────────
__pycache__/
*.py[cod]
*.pyo

# ── Entornos virtuales ───────────────────────────────────────────────────────
venv/
.venv/
env/

# ── Control de versiones ─────────────────────────────────────────────────────
.git/
.gitignore

# ── Variables de entorno y secretos ─────────────────────────────────────────
.env
.env.*

# ── Herramientas de desarrollo ───────────────────────────────────────────────
.pytest_cache/
*.egg-info/
dist/
build/

# ── Sistema operativo ────────────────────────────────────────────────────────
.DS_Store
Thumbs.db
```

Beneficios:
1. **Build más rápido**: menos datos que transferir al daemon.
2. **Imagen más pequeña**: los archivos excluidos no pueden colarse por un `COPY . .` accidental.
3. **Más seguro**: imposible incluir `.env` o claves SSH en la imagen por error.

---

## 5. Usuario no-root (adelanto al Día 19)

Por defecto, los procesos dentro de un contenedor Docker corren como **root** (uid=0). Aunque el aislamiento de contenedores limita el alcance de root, no es la práctica más segura: si un atacante escapa del contenedor o explota una vulnerabilidad en la app, tiene privilegios de root.

La buena práctica es crear un usuario sin privilegios y ejecutar la app con ese usuario.

```dockerfile
# ── Crear usuario sin privilegios ────────────────────────────────────────────
# Usamos `useradd` (shadow-utils, binario puro) en lugar de `adduser` (script Perl
# de Debian) para evitar warnings "uninitialized value" que Perl emite en modo
# no interactivo dentro de python:3.12-slim.
# --create-home:            crea /home/appuser
# --uid 1001:               UID explícito (facilita la gestión de permisos en volúmenes)
# --shell /usr/sbin/nologin: sin shell de login (menor superficie de ataque)
# chown en el MISMO RUN → un solo diff de sistema de archivos (ver §3 sobre capas)
RUN useradd --create-home --uid 1001 --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

# Cambiar al usuario no-root antes de ejecutar la app
USER appuser

CMD ["python", "app.py"]
```

> Profundizaremos en seguridad de contenedores en el **Día 19 — Seguridad**.

Verificar que el contenedor NO corre como root:

```bash
docker run --rm nombre-imagen whoami
# Debe devolver: appuser
# Si devuelve "root", la imagen no aplica esta buena práctica
```

---

## 6. Medir el impacto: `docker images` y `docker history`

### Ver el tamaño de las imágenes

```bash
# Lista todas las imágenes con su tamaño
docker images

# Filtrar por nombre
docker images nombre-imagen

# Formato personalizado (nombre, tag, tamaño)
docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"
```

### Inspeccionar las capas de una imagen

```bash
# Muestra cada capa con su tamaño y el comando que la creó
docker history nombre-imagen

# Con más detalle (sin truncar los comandos)
docker history --no-trunc nombre-imagen
```

```text
IMAGE          CREATED         CREATED BY                                      SIZE
a1b2c3d4e5f6   2 minutes ago   CMD ["python" "app.py"]                        0B
<missing>      2 minutes ago   USER appuser                                   0B
<missing>      2 minutes ago   RUN useradd --create-home --uid 1001 ...       4.7kB
<missing>      2 minutes ago   COPY . . # buildkit                            3.1kB
<missing>      2 minutes ago   RUN pip install --no-cache-dir ...             42MB     ← mayor capa
<missing>      2 minutes ago   COPY requirements.txt .                        312B
<missing>      2 minutes ago   WORKDIR /app                                   0B
<missing>      3 weeks ago     /bin/sh -c #(nop)  CMD ["python3"]             0B
```

`docker history` te ayuda a identificar qué capas pesan más y si puedes optimizarlas.

### Comparar dos imágenes

```bash
# Construir versión "ingenua" (malas prácticas)
docker build -f Dockerfile.naive -t mi-app:naive .

# Construir versión optimizada
docker build -f Dockerfile.optimizado -t mi-app:optimizado .

# Comparar tamaños de un vistazo
docker images | grep mi-app
```

---

## 7. Lista de buenas prácticas de Dockerfile

Una referencia rápida para consultar antes de hacer `docker build`:

```text
✅  Usar imagen base mínima (slim > full; distroless para producción con seguridad alta)
✅  Copiar requirements.txt ANTES que el código fuente
✅  pip install --no-cache-dir (nunca guardar caché de pip en la imagen)
✅  Combinar apt-get update + install + rm -rf /var/lib/apt/lists/* en un solo RUN
✅  Usar --no-install-recommends en apt-get install
✅  Añadir .dockerignore al proyecto (excluir .env, __pycache__, .git, venv)
✅  Crear un usuario no-root y usar USER antes del CMD
✅  Un proceso por contenedor — no instalar supervisord innecesariamente
✅  Usar COPY en lugar de ADD (salvo que necesites descomprimir un tar remoto)
✅  Declarar EXPOSE para documentar el puerto (no lo publica, solo documenta)
✅  Fijar versiones en requirements.txt (reproducibilidad)
✅  Usar etiquetas LABEL para metadatos: maintainer, version, descripción

❌  FROM ubuntu (demasiado grande sin motivo)
❌  RUN apt-get update (sin instalar nada en el mismo RUN)
❌  COPY . . antes de instalar dependencias (invalida caché en cada cambio de código)
❌  RUN pip install ... (sin --no-cache-dir) → pip guarda caché innecesaria en la imagen
❌  ADD https://... (preferir curl + RUN en una sola capa)
❌  Dejar credenciales, .env o claves SSH dentro de la imagen
❌  Correr como root en producción
```

---

## Resumen

| Técnica | Impacto típico |
|---|---|
| Elegir `slim` vs `full` | **-1.4 GB** (medido: 1.62 GB → 223 MB) |
| `.dockerignore` bien configurado | contexto de build más pequeño; más rápido |
| Orden de capas para caché | builds de desarrollo mucho más rápidos |
| `--no-cache-dir` en pip | -20-50 MB |
| `rm -rf /var/lib/apt/lists/*` | -20-50 MB si se usa apt |
| Usuario no-root | +seguridad (sin impacto en tamaño) |

La práctica de hoy aplica todas estas técnicas sobre la app del curso.
Ver [`practica/comparativa.md`](practica/comparativa.md) para los tamaños reales medidos.

---

**Siguiente:** [Día 17 — Nginx como reverse proxy](../17_Nginx_Reverse_Proxy/)
