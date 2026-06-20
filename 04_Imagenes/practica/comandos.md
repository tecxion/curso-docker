# Día 04 · Práctica — Trabajar con imágenes

> Parte del [Día 04 — Imágenes](../readme.md)

Secuencia de comandos comentados para descargar imágenes de Python, explorar sus capas y limpiar las que no necesites. Ejecuta cada bloque en orden.

---

## 1. Descargar imágenes de Python

```bash
# Descarga python:3.12-slim (base Debian recortada)
# Esta será la imagen base de nuestro proyecto Flask a partir del Día 06
docker pull python:3.12-slim
```

```bash
# Descarga python:3.12-alpine (base Alpine Linux, más ligera)
# La usamos aquí solo para comparar tamaños
docker pull python:3.12-alpine
```

Fíjate en la salida: Docker descarga cada capa de forma independiente.
Si una capa ya existe (porque la descargaste antes), aparece `Already exists` y la salta.

---

## 2. Listar las imágenes descargadas

```bash
# Lista todas las imágenes locales
docker images
```

```text
REPOSITORY   TAG          IMAGE ID       CREATED       SIZE
python       3.12-slim    d764629ce0dd   8 days ago    205MB
python       3.12-alpine  6d43704baacd   3 days ago    79.5MB
```

```bash
# Filtra solo las imágenes de python (con grep)
docker images | grep python
```

```bash
# Formato personalizado: solo nombre, tag y tamaño
docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"
```

---

## 3. Inspeccionar capas con `docker history`

```bash
# Muestra las capas de python:3.12-slim de más reciente a más antigua
docker history python:3.12-slim
```

```text
IMAGE          CREATED      CREATED BY                                    SIZE
d764629ce0dd   8 days ago   CMD ["python3"]                               0B
<missing>      8 days ago   RUN /bin/sh -c set -eux; for src in ...       16.4kB
<missing>      8 days ago   RUN /bin/sh -c set -eux; savedAptMark=...     44.6MB
<missing>      8 days ago   ENV PYTHON_SHA256=c08bc65...                  0B
<missing>      8 days ago   ENV PYTHON_VERSION=3.12.13                    0B
<missing>      8 days ago   ENV GPG_KEY=7169605F62C7...                   0B
<missing>      8 days ago   RUN /bin/sh -c apt-get update...              4.99MB
<missing>      8 days ago   ENV LANG=C.UTF-8                              0B
<missing>      8 days ago   ENV PATH=/usr/local/bin:...                   0B
<missing>      9 days ago   # debian.sh --arch 'arm64' ...                109MB
```

Observa que:
- Las instrucciones `ENV` y `CMD` pesan **0 bytes** (son solo metadatos).
- La capa base de Debian ocupa **109 MB**.
- Las capas de compilación e instalación de Python suman ~50 MB más.

```bash
# Compara con python:3.12-alpine
docker history python:3.12-alpine
```

Alpine usa **11 capas** y su base mide solo 9.31 MB (vs 109 MB de Debian).

---

## 4. Inspeccionar metadatos con `docker image inspect`

```bash
# JSON completo con todos los metadatos
docker image inspect python:3.12-slim
```

```bash
# Solo el sistema operativo y la arquitectura
docker image inspect --format '{{.Os}}/{{.Architecture}}' python:3.12-slim
```

```text
linux/arm64
```

```bash
# Fecha de creación de la imagen
docker image inspect --format '{{.Created}}' python:3.12-slim
```

```bash
# Número de capas reales en el sistema de archivos
docker image inspect --format '{{len .RootFS.Layers}} capas' python:3.12-slim
```

```text
4 capas
```

> `docker history` muestra todas las instrucciones del Dockerfile (incluyendo ENVs que no crean capa de datos). `RootFS.Layers` muestra solo las capas que realmente ocupan espacio en disco.

---

## 5. Limpiar imágenes que no se reutilizarán

`python:3.12-slim` la usaremos a partir del Día 05 — **no la borres**.
`python:3.12-alpine` la descargamos solo para comparar. La eliminamos:

```bash
# Eliminar python:3.12-alpine
docker rmi python:3.12-alpine
```

```text
Untagged: python:3.12-alpine
Untagged: python:3.12-alpine@sha256:6d43704b...
Deleted: sha256:6d43704baacd...
```

```bash
# Eliminar todas las imágenes sin nombre ni tag ("dangling images")
docker image prune
```

```bash
# Verificar que solo queda python:3.12-slim
docker images | grep python
```

```text
python   3.12-slim   d764629ce0dd   8 days ago   205MB
```

---

## Referencia rápida

| Comando | Qué hace |
|---|---|
| `docker pull <imagen>:<tag>` | Descarga imagen desde Docker Hub |
| `docker images` | Lista imágenes locales |
| `docker history <imagen>` | Muestra capas e instrucciones |
| `docker image inspect <imagen>` | JSON con metadatos completos |
| `docker rmi <imagen>` | Elimina imagen local |
| `docker image prune` | Elimina imágenes huérfanas |
