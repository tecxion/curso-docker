# Día 15 — Reto: convertir la app del Día 14 a multi-stage

## Enunciado

La app del Día 14 (`14_App_Python_Completa/practica/proyecto/app/Dockerfile`) usa
`psycopg2-binary` y una sola etapa. Tu reto tiene dos partes:

**Parte A — Convertir el Dockerfile**

Crea una versión multi-stage del Dockerfile del Día 14 que:

1. Use `psycopg2` (sin `-binary`) en lugar de `psycopg2-binary` para forzar la
   compilación desde fuente y que el multi-stage tenga sentido real.
2. Tenga una etapa `builder` que instale `build-essential` y `libpq-dev`, cree un
   `venv` en `/venv` e instale todas las dependencias.
3. Tenga una etapa `runtime` basada en `python:3.12-slim` que solo instale `libpq5`
   (librería de runtime, no cabeceras), copie el venv del builder y el código fuente.
4. No contenga `gcc` ni `build-essential` en la imagen final.

**Parte B — Medir y comparar**

Construye la imagen original del Día 14 (con `psycopg2-binary`, una sola etapa) y la
nueva versión multi-stage. Compara los tamaños con `docker images`.

> Pista: para construir la imagen original sin tocar el Día 14, puedes hacer una copia del
> Dockerfile o etiquetarla con un nombre diferente.

---

<details>
<summary>Solución</summary>

### requirements.txt modificado

Cambia `psycopg2-binary` por `psycopg2` para forzar la compilación:

```text
flask==3.1.1
psycopg2==2.9.10
```

### Dockerfile multi-stage para la app del Día 14

```dockerfile
# Día 14 (versión multi-stage) — Dockerfile de la app Flask + PostgreSQL
# Basado en practica/proyecto/app/Dockerfile del Día 14,
# convertido a multi-stage para reducir el tamaño de la imagen final.

# ━━ ETAPA 1: builder ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FROM python:3.12-slim AS builder

# Herramientas necesarias para compilar psycopg2 desde fuente.
# Solo existen en esta etapa; la imagen final no las contendrá.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

COPY requirements.txt .

# Instalamos en un venv para copiarlo limpiamente al runtime
RUN python -m venv /venv \
    && /venv/bin/pip install --no-cache-dir -r requirements.txt


# ━━ ETAPA 2: runtime ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FROM python:3.12-slim

# libpq5 = librería de runtime de PostgreSQL (no las cabeceras de desarrollo).
# psycopg2 compilado la necesita para conectarse a la BD en tiempo de ejecución.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copiamos el venv compilado desde builder — sin arrastrar gcc ni build-essential
COPY --from=builder /venv /venv

# Código fuente de la app
COPY app.py .

ENV PATH="/venv/bin:$PATH"

EXPOSE 5000

CMD ["python", "app.py"]
```

### Comandos de build

```bash
# Desde 14_App_Python_Completa/practica/proyecto/app/

# Imagen original (una sola etapa, con psycopg2-binary)
docker build -t dia14-original .

# Imagen multi-stage (requiere cambiar psycopg2-binary → psycopg2 en requirements.txt
# y usar el Dockerfile de arriba)
docker build -f Dockerfile.multistage -t dia14-multi .

# Comparar tamaños
docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}" | grep dia14
```

### Resultado esperado

```text
REPOSITORY       TAG       SIZE
dia14-multi      latest    ~235MB
dia14-original   latest    ~195MB
```

> Nota: la imagen original del Día 14 ya es pequeña (~195 MB) porque `psycopg2-binary`
> incluye las librerías C precompiladas y no necesita `build-essential`. El multi-stage
> tiene más impacto cuando el proyecto sí compila desde fuente (psycopg2 sin -binary,
> extensiones C de Pillow, módulos nativos de Node.js, binarios Go/Rust…).
>
> En este caso la imagen multi-stage pesa un poco más (~235 MB) porque añade `libpq5`
> al runtime (que psycopg2 compilado necesita en tiempo de ejecución) mientras que
> psycopg2-binary lleva esa librería empaquetada dentro de la wheel. El beneficio real
> del multi-stage aparece cuando las herramientas de compilación son mucho más pesadas
> que las librerías de runtime — como ocurre con `build-essential` en entornos que
> compilan varios paquetes C a la vez.

### Verificar que gcc no está en la imagen final

```bash
docker run --rm dia14-multi sh -c 'gcc --version'
# sh: 1: gcc: not found
```

### Limpiar

```bash
docker rmi dia14-original dia14-multi
docker image prune -f
```

</details>

---

[Volver al readme del día](readme.md) | [Día 16 — Optimización de imágenes](../16_Optimizacion_Imagenes/)
