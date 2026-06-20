# Task 16 Report — Día 15: Multi-stage builds

## Ejemplo usado

`psycopg2` (sin el sufijo `-binary`) compilado desde fuente. Esta elección fuerza la
dependencia en `build-essential` + `libpq-dev` durante el build, lo que hace que el
multi-stage build tenga un impacto real y medible. Se explica en el readme que en
producción lo habitual sería usar `psycopg2-binary` y que la situación típica de multi-stage
se da con paquetes que sí compilan C.

## Comandos de build ejecutados

```bash
cd "15_Multistage_Builds/practica"

docker build -f Dockerfile.singlestage -t dia15-single .
# Resultado: OK. Instala build-essential + libpq-dev + compila psycopg2.

docker build -f Dockerfile.multistage -t dia15-multi .
# Resultado: OK. Builder compila el venv; runtime solo copia el venv + libpq5.
```

## Tamaños reales medidos

```text
REPOSITORY      TAG       SIZE
dia15-multi     latest    235MB
dia15-single    latest    663MB
```

Ahorro: **428 MB (~65 % menos)** en la imagen final multi-stage.

## Verificación de ausencia de build tools en la imagen final

```bash
docker run --rm dia15-multi sh -c 'gcc --version'
# sh: 1: gcc: not found
# Exit code: 127
```

Confirmado: `gcc` no está en la imagen multi-stage final.

## Limpieza

```bash
docker rmi dia15-single dia15-multi
docker image prune -f
# Output: Deleted: sha256:859ca1b3... + sha256:57d6742f... | Total reclaimed space: 0B
```

Imágenes eliminadas correctamente. `docker image prune -f` no encontró capas huérfanas
adicionales (las capas del builder ya estaban referenciadas por la caché del daemon y
se eliminaron con `docker rmi`).

## Archivos creados / editados

- `15_Multistage_Builds/readme.md` — reescrito completamente
- `15_Multistage_Builds/reto.md` — creado
- `15_Multistage_Builds/practica/Dockerfile.singlestage` — creado
- `15_Multistage_Builds/practica/Dockerfile.multistage` — creado
- `15_Multistage_Builds/practica/app.py` — creado
- `15_Multistage_Builds/practica/requirements.txt` — creado
- `15_Multistage_Builds/practica/comparativa.md` — creado con tamaños reales

## Dudas / observaciones

- Arquitectura ARM64 (Mac con Apple Silicon). Los tamaños pueden variar en x86_64, pero
  la diferencia relativa (~65 %) debería mantenerse.
- La imagen `dia15-multi` (235 MB) es más grande que la del Día 14 (~195 MB con
  psycopg2-binary). Esto se explica en el reto: psycopg2-binary lleva libpq empaquetada
  en la wheel, mientras que psycopg2 compilado necesita `libpq5` en el runtime. Se
  documenta honestamente en `reto.md`.
- El venv como artefacto de transferencia entre etapas es el patrón más limpio para
  Python: un solo `COPY --from=builder /venv /venv` lleva todos los paquetes sin
  necesidad de listar dependencias individualmente.
