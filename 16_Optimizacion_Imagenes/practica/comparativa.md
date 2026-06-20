# Día 16 · Práctica — Comparativa de tamaños y demostración de caché

> Parte del [Día 16 — Optimización de imágenes](../readme.md)

Mediciones reales sobre ARM64 (Apple M-series), Docker 29.5.3.
Todos los valores provienen de `docker images` tras construir en esta máquina.

---

## Comparativa de tamaños

### Imágenes base de referencia

| Imagen | DISK USAGE | CONTENT SIZE | Notas |
|---|---|---|---|
| `python:3.12` (completo) | ~1 GB | ~1 GB | Debian completo con herramientas de desarrollo |
| `python:3.12-slim` | 205 MB | 45.6 MB | Debian sin paquetes de desarrollo — **base del curso** |
| `python:3.12-alpine` | 79.5 MB | 19.2 MB | Alpine (musl); ruedas precompiladas pueden fallar |

> Nota sobre `DISK USAGE` vs `CONTENT SIZE`: Docker Desktop muestra `DISK USAGE` (espacio en disco
> local, capas compartidas incluidas) y `CONTENT SIZE` (tamaño real de la imagen comprimida/exportable).
> El `CONTENT SIZE` es el tamaño que se transfiere al hacer `docker push` o `docker pull`.

### Imágenes construidas en esta práctica

| Imagen | SIZE (`docker images`) | Base | Descripción |
|---|---|---|---|
| `dia16-naive` | **1.62 GB** | `python:3.12` (completo) | Base full + COPY antes de pip + sin --no-cache-dir + root |
| `dia16-opt` | **223 MB** | `python:3.12-slim` | Base slim + orden correcto + --no-cache-dir + useradd no-root |

**Diferencia real: −1.4 GB** (de 1.62 GB a 223 MB) entre naive y optimizado.
La diferencia principal la produce la elección de imagen base: `python:3.12` (Debian completo
con gcc, make, man-pages…) vs `python:3.12-slim` (Debian mínimo sin herramientas de desarrollo).

### Por qué la diferencia es tan grande

El factor dominante es la **imagen base**:
- `python:3.12` (full): la base pesa ~1 GB (incluye compiladores, cabeceras de desarrollo, documentación, etc.); con el código y la caché de pip encima, la imagen `dia16-naive` llega a 1.62 GB.
- `python:3.12-slim`: la base pesa ~130 MB (solo el runtime Python y las bibliotecas mínimas de Debian); la imagen `dia16-opt` queda en 223 MB.

Otros ahorros que suma la versión optimizada:
- `--no-cache-dir`: evita guardar caché de pip en la imagen (~20-50 MB en proyectos grandes)
- `useradd` sin home extra innecesario vs root

---

## Comandos usados para medir

```bash
# Construir imagen "naive" (base full python:3.12, antipatrones)
docker build -f practica/Dockerfile.naive -t dia16-naive practica/

# Dockerfile.naive usa:
#   FROM python:3.12          ← base COMPLETA (~1.6 GB, Debian + herramientas de desarrollo)
#   COPY . .                  ← código ANTES de pip (invalida caché en cada cambio)
#   RUN pip install ...       ← sin --no-cache-dir
#   (sin USER → corre como root)

# Construir imagen optimizada
docker build -f practica/Dockerfile.optimizado -t dia16-opt practica/

# Ver tamaños reales (ARM64, Docker 28.1.1)
docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}" | grep dia16
# dia16-naive   latest   1.62GB
# dia16-opt     latest   223MB

# Ver capas de la imagen optimizada
docker history dia16-opt
```

---

## Demostración del beneficio de caché

### Build inicial (sin caché)

```bash
docker build -f practica/Dockerfile.optimizado -t dia16-opt practica/
```

Todas las capas se construyen desde cero. La capa de `pip install` tarda ~4 segundos
(descarga de Flask y dependencias).

### Segundo build con solo `app.py` modificado

Se añadió un comentario al final de `app.py` para simular un cambio de código y
se reconstruyó la imagen. Salida real:

```text
#6 [3/6] COPY requirements.txt .
#6 CACHED

#7 [2/6] WORKDIR /app
#7 CACHED

#8 [4/6] RUN pip install --no-cache-dir -r requirements.txt
#8 CACHED               ← pip install viene de caché aunque app.py cambió

#9 [5/6] COPY . .
#9 DONE 0.2s            ← solo esta capa se reconstruye

#10 [6/6] RUN useradd --create-home --uid 1001 ... && chown ...
#10 DONE 0.1s
```

**Tiempo total del segundo build: < 1 segundo** frente a los ~4-5 segundos del primero.
La capa de `pip install` (la más costosa) viene de caché porque `requirements.txt` no cambió.

Si el orden fuera incorrecto (`COPY . .` antes de `pip install`), cada cambio en
`app.py` invalidaría la capa de pip y forzaría una reinstalación completa.

---

## Verificación de usuario no-root

```bash
docker run --rm dia16-opt whoami
# Salida real:
# appuser
```

El contenedor NO corre como root. Si la imagen no aplicara `USER appuser`, el resultado
sería `root`.

---

## Inspección de capas

```bash
docker history dia16-opt --format "table {{.CreatedBy}}\t{{.Size}}"
```

```text
CREATED BY                                                     SIZE
CMD ["python" "app.py"]                                        0B
EXPOSE [5000/tcp]                                              0B
USER appuser                                                   0B
RUN useradd --create-home --uid 1001 ... && chown ...          4.1kB
COPY . .                                                       24.6kB
RUN pip install --no-cache-dir -r requirements.txt             15.4MB   ← mayor capa
COPY requirements.txt .                                        12.3kB
WORKDIR /app                                                   8.19kB
CMD ["python3"]                                                0B
...capas de la imagen base python:3.12-slim...
```

La capa de pip (15.4 MB) es la más grande. Con `--no-cache-dir` no se guarda
la caché de descarga de pip. Sin esta flag la capa sería entre 20 y 50 MB mayor.

---

## Limpieza

```bash
docker rmi dia16-opt dia16-naive
docker image prune -f
```
