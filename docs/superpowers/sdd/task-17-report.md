# Task 17 Report — Día 16: Optimización de imágenes

## Optimizaciones aplicadas

1. **Imagen base**: `python:3.12-slim` (Debian sin paquetes de desarrollo). Se documenta la comparativa slim / alpine / distroless, con aviso honesto sobre musl en Alpine y la falta de shell en distroless.
2. **Orden de capas para la caché**: `COPY requirements.txt .` → `RUN pip install` → `COPY . .`. La capa de pip solo se invalida si cambia `requirements.txt`.
3. **`--no-cache-dir`**: evita guardar la caché de pip en la imagen.
4. **Usuario no-root**: `adduser --disabled-password --no-create-home --uid 1001 appuser` + `chown` en el mismo `RUN` + `USER appuser`.
5. **`.dockerignore`**: excluye `__pycache__`, `*.py[cod]`, `venv/`, `.env`, `.git/`, `.pytest_cache/`, `.DS_Store`, `*.md`, `logs/`, etc.
6. **`EXPOSE 5000`**: documentado (no publica por sí solo).

## Tamaños reales (ARM64, Docker 29.5.3)

| Imagen | DISK USAGE | CONTENT SIZE |
|---|---|---|
| `python:3.12-slim` (base) | 205 MB | 45.6 MB |
| `python:3.12-alpine` (referencia) | 79.5 MB | 19.2 MB |
| `dia16-naive` (sin optimizar) | 225 MB | 49.3 MB |
| `dia16-opt` (optimizada) | 223 MB | 48.4 MB |

Diferencia naive → opt: **-0.9 MB** en CONTENT SIZE con esta app mínima (solo Flask, sin apt).
La diferencia es pequeña porque no se usa `apt-get`; el impacto crece en proyectos reales.
El valor principal del Dockerfile optimizado está en la caché y en la seguridad (no-root).

## Prueba de usuario no-root

```bash
docker run --rm dia16-opt whoami
# Salida: appuser
```

Confirmado: el contenedor no corre como root.

## Prueba de caché

Se modificó `app.py` (añadida una línea de comentario) y se reconstruyó la imagen.
Salida real de `docker build`:

```
#6 [2/6] WORKDIR /app       → CACHED
#7 [3/6] COPY requirements.txt .  → CACHED
#8 [4/6] RUN pip install ...      → CACHED  ← pip no se reinstala
#9 [5/6] COPY . .                 → DONE 0.0s  ← solo esta capa
```

La capa de `pip install` viene de caché aunque `app.py` cambió. Build total < 1 segundo.

## Limpieza

```bash
docker rmi dia16-opt dia16-naive
docker image prune -f
# Salida: Untagged + Deleted para ambas imágenes. Total reclaimed space: 0B (capas compartidas).
```

## Notas / Dudas

- `adduser` en `python:3.12-slim` es el script interactivo de Debian, no el binario de Alpine.
  Genera advertencias de Perl sobre "uninitialized value" al usarse en modo no interactivo
  (sin TTY). Son advertencias inocuas del script de Perl; el usuario se crea correctamente.
  En producción se puede suprimir con `adduser ... 2>/dev/null` o usar `useradd` (shadow-utils)
  si está disponible.
- La diferencia de tamaño entre naive y opt era pequeña porque ambas usaban slim. Ahora la
  imagen naive usa `python:3.12` full y la diferencia es 1.4 GB (ver Fix de revisión).
- La caché se movió al Día 16 correctamente: el Dockerfile del Día 14 ya tenía el orden
  correcto, pero no tenía usuario no-root ni .dockerignore.

---

## Fix de revisión

### Qué se cambió

**Arreglo 1 y 2 — `useradd` en lugar de `adduser`**

Se reemplazó `adduser` (script Perl de Debian) por `useradd` (shadow-utils, binario puro) en
tres archivos para eliminar los warnings "uninitialized value" que Perl emite en modo
no interactivo dentro de `python:3.12-slim`:

- `practica/Dockerfile.optimizado`: línea `RUN adduser ...` → `RUN useradd --create-home --uid 1001 --shell /usr/sbin/nologin appuser && chown -R appuser:appuser /app`
- `readme.md` §5: ejemplo del usuario no-root actualizado a `useradd` + `chown` en UN SOLO `RUN` (coherente con §3 sobre combinar capas)
- `reto.md` (solución plegada): mismo cambio a `useradd`

**Arreglo 3 — Comparativa de tamaños REAL con base full vs slim**

Se creó `practica/Dockerfile.naive` con base `python:3.12` (full, ~1.6 GB) + antipatrones
documentados (COPY antes de pip, sin `--no-cache-dir`, sin usuario no-root). Antes ambas
imágenes usaban `python:3.12-slim` y la diferencia era solo −0.9 MB, lo que no ilustraba
el lever principal de optimización (elección de base).

### Comandos ejecutados

```bash
# Build imagen naive (base python:3.12 completa)
docker build -f practica/Dockerfile.naive -t dia16-naive practica/

# Build imagen optimizada (con useradd)
docker build -f practica/Dockerfile.optimizado -t dia16-opt practica/

# Verificar whoami y ausencia de warnings de Perl
docker run --rm dia16-opt whoami
# Salida: appuser  (sin ningún warning)

# Medir tamaños reales
docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}" | grep dia16

# Prueba de caché: añadir comentario a app.py y reconstruir optimizada
echo "# cambio para demostrar caché" >> practica/app.py
docker build -f practica/Dockerfile.optimizado -t dia16-opt practica/
# → RUN pip install: CACHED  ← confirmado

# Limpiar
docker rmi dia16-naive dia16-opt
docker image prune -f
```

### Tamaños reales medidos (ARM64, Docker 28.1.1)

| Imagen | SIZE (`docker images`) | Base |
|---|---|---|
| `dia16-naive` | **1.62 GB** | `python:3.12` (Debian completo) |
| `dia16-opt` | **223 MB** | `python:3.12-slim` |

**Diferencia real: −1.4 GB** (de 1.62 GB a 223 MB).

### Confirmaciones

- `useradd` no emite warnings de Perl: build limpio, capa `RUN useradd...` en 0.1s sin mensajes.
- `docker run --rm dia16-opt whoami` → `appuser` (no root).
- Caché demostrada: al modificar `app.py` y reconstruir, `RUN pip install` sale como `CACHED`.
- Limpieza ejecutada: `docker rmi dia16-naive dia16-opt` + `docker image prune -f`.

### Archivos modificados

- `practica/Dockerfile.optimizado` — `useradd` con comentario explicativo
- `practica/Dockerfile.naive` — CREADO (base `python:3.12` full, antipatrones documentados)
- `practica/comparativa.md` — tamaños reales actualizados (1.62 GB vs 223 MB), comandos revisados
- `readme.md` §5 — ejemplo `useradd` + `chown` en un solo RUN; tabla resumen §7 con −1.4 GB real
- `reto.md` (solución plegada) — `useradd` en lugar de `adduser`
