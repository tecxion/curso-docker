# Día 15 — Multi-stage builds

Hasta ahora, todas las imágenes del curso usaban una sola etapa: `FROM python:3.12-slim`,
instalar paquetes, copiar código, listo. Funciona, pero tiene un coste oculto: si necesitas
herramientas de compilación para construir un paquete (gcc, make, cabeceras de desarrollo),
esas herramientas se quedan dentro de la imagen final aunque en tiempo de ejecución no sirvan
para nada.

Un **multi-stage build** resuelve esto dividiendo el Dockerfile en etapas. Cada etapa puede
tener su propia imagen base. Al final, Docker solo entrega la última etapa — las anteriores
se descartan. Puedes copiar artefactos específicos de una etapa a otra con `COPY --from`.

---

## Por qué importa: tamaño y superficie de ataque

Una imagen más pequeña tiene dos ventajas directas:

1. **Menos megabytes** que descargar, almacenar y transferir — sobre todo importante en una
   Raspberry Pi o en un VPS con ancho de banda limitado.
2. **Menos superficie de ataque** — si `gcc` o `make` no están en la imagen, un atacante que
   comprometiera el contenedor no podría usarlos para compilar malware o exploits dentro del
   entorno.

```text
 ┌────────────────────────────────────────────────────────────┐
 │  Single-stage                                              │
 │  python:3.12-slim + build-essential + libpq-dev + código   │
 │  ──────────────────────────────────────────────────────    │
 │  663 MB   ← herramientas de compilación incluidas          │
 └────────────────────────────────────────────────────────────┘

 ┌────────────────────────────────────────────────────────────┐
 │  Multi-stage                                               │
 │  Etapa builder  → instala todo, compila                    │
 │  Etapa runtime  ← copia solo el resultado compilado        │
 │  ──────────────────────────────────────────────────────    │
 │  235 MB   ← sin gcc, sin make, sin libpq-dev               │
 └────────────────────────────────────────────────────────────┘
```

> Los tamaños son reales, medidos en esta máquina (ARM64, Docker 29.5.3) con la app de
> práctica del día. Ver `practica/comparativa.md` para el detalle y los comandos exactos.

---

## Sintaxis básica

```dockerfile
# ── Etapa 1: builder ──────────────────────────────────────────
FROM python:3.12-slim AS builder   # AS le da nombre a la etapa

RUN apt-get install -y build-essential ...
RUN pip install ...

# ── Etapa 2: runtime ─────────────────────────────────────────
FROM python:3.12-slim              # imagen limpia, sin herramientas

# COPY --from copia artefactos de una etapa anterior.
# Nada más de la etapa builder entra en la imagen final.
COPY --from=builder /venv /venv

CMD ["python", "app.py"]
```

Puntos clave:

- `FROM ... AS <nombre>` — nombra la etapa para poder referirla después.
- `COPY --from=<nombre>` — copia desde esa etapa, no desde el contexto local.
- Se pueden tener tantas etapas intermedias como necesites (compilación, tests, assets…).
- Docker solo publica la **última** etapa como imagen final.

---

## El ejemplo pedagógico del curso: `psycopg2` compilado desde fuente

En el Día 14 usamos `psycopg2-binary`, que incluye las librerías C precompiladas y no
requiere herramientas de compilación en la imagen. Es la opción correcta para producción.

Para hoy lo cambiamos a `psycopg2` (sin `-binary`) intencionalmente: este paquete se
compila desde el código fuente de C durante el `pip install` y necesita:

- `build-essential` — compilador gcc y herramientas de enlazado.
- `libpq-dev` — cabeceras de desarrollo de PostgreSQL.

Esto hace que el multi-stage build tenga sentido pedagógico real: la etapa builder los
necesita, la etapa runtime no.

> **En producción:** si solo usas `psycopg2-binary`, no necesitas multi-stage para librarte
> de `build-essential`. El patrón sigue siendo útil en otros casos: apps Node.js que compilan
> módulos nativos, imágenes Go o Rust donde el compilador pesa cientos de MB, etc.

---

## Paso a paso: Dockerfile.singlestage

Esta es la versión de una sola etapa. Instala las herramientas de compilación y las deja en
la imagen final:

```dockerfile
FROM python:3.12-slim

# Las herramientas de compilación se quedan aquí para siempre
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
EXPOSE 5000
CMD ["python", "app.py"]
```

Tamaño resultante: **663 MB**.

---

## Paso a paso: Dockerfile.multistage

```dockerfile
# ━━ ETAPA 1: builder ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FROM python:3.12-slim AS builder

# Herramientas de compilación — solo existen en esta etapa
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

COPY requirements.txt .

# Instalamos en un virtual environment para poder copiarlo fácilmente al runtime
RUN python -m venv /venv \
    && /venv/bin/pip install --no-cache-dir -r requirements.txt


# ━━ ETAPA 2: runtime ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FROM python:3.12-slim

# Solo la librería de runtime de PostgreSQL (no las cabeceras de desarrollo)
RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# COPY --from copia el venv ya compilado desde la etapa builder.
# gcc, make y libpq-dev NO se copian — Docker los descarta.
COPY --from=builder /venv /venv

COPY app.py .

ENV PATH="/venv/bin:$PATH"

EXPOSE 5000
CMD ["python", "app.py"]
```

Tamaño resultante: **235 MB** — un ahorro de ~428 MB (~65 %).

---

## Cómo construir y comparar

```bash
# Desde la carpeta practica/
docker build -f Dockerfile.singlestage -t dia15-single .
docker build -f Dockerfile.multistage  -t dia15-multi  .

# Ver tamaños
docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}" | grep dia15
```

Salida esperada:

```text
REPOSITORY      TAG       SIZE
dia15-multi     latest    235MB
dia15-single    latest    663MB
```

### Verificar que gcc no está en la imagen final

```bash
docker run --rm dia15-multi sh -c 'gcc --version'
# sh: 1: gcc: not found
# Exit code: 127
```

### Inspeccionar las capas

`docker history` muestra qué añadió cada instrucción. Útil para entender dónde se va el
espacio:

```bash
docker history dia15-single
docker history dia15-multi
```

---

## Cuándo merece la pena el multi-stage

| Situación | ¿Multi-stage? |
|-----------|---------------|
| App Python con `psycopg2-binary` u otros paquetes pure-Python | Poco beneficio — ya no hay compilación |
| App Python que compila extensiones C (psycopg2, Pillow, lxml…) | Sí, elimina build-essential |
| App Go o Rust | Sí — el compilador pesa 300-800 MB y el binario final es estático |
| App Node.js con módulos nativos (bcrypt, sharp…) | Sí — node_modules de dev no van a producción |
| Imagen que necesita assets generados (webpack, sass…) | Sí — el compilador de frontend no va al runtime |
| Imagen sencilla sin compilación | No es necesario, pero tampoco hace daño |

---

## Limpiar

```bash
docker rmi dia15-single dia15-multi
docker image prune -f   # capas intermedias huérfanas del builder
```

---

## Resumen

- Un multi-stage build divide el Dockerfile en etapas nombradas con `FROM ... AS`.
- `COPY --from=<etapa>` copia artefactos entre etapas sin arrastrar las herramientas que
  los produjeron.
- La imagen final solo contiene la última etapa — compiladores, cabeceras y herramientas de
  build quedan en etapas intermedias que Docker descarta.
- En el ejemplo del curso: de 663 MB a 235 MB (~65 % menos) y sin `gcc` en el runtime.

---

[Día 16 — Optimización de imágenes](../16_Optimizacion_Imagenes/)
