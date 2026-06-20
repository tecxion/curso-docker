# Día 04 — Imágenes

Una imagen Docker es la plantilla a partir de la cual nacen los contenedores. Hoy aprenderás qué son exactamente, cómo descargarlas, cómo están construidas por capas y por qué es importante fijar siempre una versión concreta.

---

## 1. ¿Qué es una imagen Docker?

Piensa en una imagen como en una fotografía del sistema de archivos: incluye el sistema operativo base, las librerías necesarias y la aplicación, todo congelado en un estado concreto. Es **de solo lectura**; cuando lanzas un contenedor, Docker añade una capa adicional de escritura encima de esa fotografía, sin modificarla nunca.

```text
┌─────────────────────────────────┐
│   Capa de escritura             │  ← sólo existe mientras el contenedor vive
├─────────────────────────────────┤
│   CMD ["python3"]               │  ← capas de solo lectura de la imagen
│   RUN pip install flask         │
│   RUN apt-get install ...       │
│   Debian base (trixie)          │
└─────────────────────────────────┘
```

Una imagen puede estar guardada en tu máquina local o en un **registro** (registry) remoto. El más popular es Docker Hub.

---

## 2. Docker Hub: el repositorio oficial de imágenes

[Docker Hub](https://hub.docker.com) es la tienda pública de imágenes Docker. Cuando ejecutas `docker pull python:3.12-slim`, Docker busca automáticamente en Docker Hub.

### Imágenes oficiales

Las imágenes con el sello **"Official Image"** están mantenidas directamente por Docker o por el equipo del proyecto. Son las más seguras para empezar porque:

- Se actualizan cuando salen parches de seguridad.
- Siguen convenciones de nomenclatura claras.
- Están auditadas y documentadas.

Ejemplos: `python`, `postgres`, `nginx`, `redis`, `node`.

Las puedes reconocer en Docker Hub porque no llevan nombre de usuario antes del `:` — simplemente `python:3.12-slim`, no `alguien/python:3.12-slim`.

---

## 3. Comandos básicos de imágenes

### `docker pull` — descargar una imagen

```bash
# Descarga la imagen python:3.12-slim desde Docker Hub
docker pull python:3.12-slim

# Descarga una versión alternativa más ligera
docker pull python:3.12-alpine
```

Docker muestra cada capa que descarga. Si ya tienes algunas capas (porque comparten base con otra imagen), las reutiliza sin volver a descargarlas.

### `docker images` — ver las imágenes locales

```bash
docker images
```

Salida de ejemplo (los tamaños reales de este curso, Mac ARM64):

```text
REPOSITORY   TAG          IMAGE ID       CREATED      SIZE
python       3.12-slim    d764629ce0dd   8 days ago   205MB
python       3.12-alpine  6d43704baacd   3 days ago   79.5MB
```

Las columnas clave:

| Columna | Qué significa |
|---|---|
| `REPOSITORY` | Nombre de la imagen |
| `TAG` | Versión o variante |
| `IMAGE ID` | Identificador único (SHA256 truncado) |
| `SIZE` | Tamaño descomprimido en disco local |

### `docker rmi` — eliminar una imagen

```bash
# Eliminar por nombre y tag
docker rmi python:3.12-alpine

# Eliminar por IMAGE ID (los primeros caracteres bastan)
docker rmi 6d43704b

# Forzar el borrado aunque haya contenedores parados que la usen
docker rmi -f python:3.12-alpine
```

> No puedes borrar una imagen si hay un contenedor **en ejecución** que la usa. Para contenedores parados puedes usar `-f` o borrar primero el contenedor con `docker rm`.

---

## 4. Tags: versiones y variantes de una imagen

El tag es la parte que va después de los dos puntos: `python:3.12-slim`. Si no pones tag, Docker asume `latest`.

### Por qué `latest` es peligroso

`latest` **no significa "la última versión estable"**. Significa simplemente "el tag que el autor decidió llamar `latest` en este momento". Con el tiempo puede apuntar a una versión mayor diferente y romper tu aplicación sin avisar.

```bash
# ❌ Evita esto en proyectos reales
docker pull python

# ✅ Fija siempre la versión
docker pull python:3.12-slim
```

Regla de oro: **siempre fija el tag en producción y en tu Dockerfile**.

### Variantes habituales de la imagen `python`

| Tag | Base | Tamaño aprox. | Cuándo usarla |
|---|---|---|---|
| `3.12` | Debian completo | ~1 GB | desarrollo, muchas dependencias |
| `3.12-slim` | Debian recortado | ~205 MB | **la que usaremos en este curso** |
| `3.12-alpine` | Alpine Linux | ~79.5 MB | cuando el tamaño es crítico (con caveats) |
| `3.12-bookworm` | Debian Bookworm | ~1 GB | cuando necesitas una versión Debian específica |

---

## 5. Capas (layers): cómo están construidas las imágenes

Cada instrucción de un Dockerfile genera una **capa**. Las capas se apilan y cada una solo almacena la diferencia respecto a la anterior, como los commits de git.

```text
Capa 4: CMD ["python3"]                      ← instrucción de arranque
Capa 3: RUN pip install flask               ← instala dependencias de la app
Capa 2: RUN apt-get install libssl ...      ← instala dependencias del SO
Capa 1: Debian Trixie base                  ← sistema operativo base
```

### Ventajas del sistema de capas

**Caché:** si reconstruyes una imagen y las primeras capas no han cambiado, Docker las reutiliza del caché local en lugar de volver a ejecutarlas. Esto acelera enormemente el desarrollo.

**Compartición:** si tienes diez imágenes que parten de `python:3.12-slim`, las capas comunes se guardan **una sola vez en disco**. No duplicas los 205 MB por cada imagen derivada.

### `docker history` — ver las capas de una imagen

```bash
docker history python:3.12-slim
```

```text
IMAGE          CREATED      CREATED BY                                      SIZE
d764629ce0dd   8 days ago   CMD ["python3"]                                 0B
<missing>      8 days ago   RUN /bin/sh -c set -eux; for src in idle3 ...   16.4kB
<missing>      8 days ago   RUN /bin/sh -c set -eux; savedAptMark=...       44.6MB
<missing>      8 days ago   ENV PYTHON_SHA256=c08bc65...                    0B
<missing>      8 days ago   ENV PYTHON_VERSION=3.12.13                      0B
<missing>      8 days ago   ENV GPG_KEY=7169605F62C7...                     0B
<missing>      8 days ago   RUN /bin/sh -c set -eux; apt-get update...      4.99MB
<missing>      8 days ago   ENV LANG=C.UTF-8                                0B
<missing>      8 days ago   ENV PATH=/usr/local/bin:...                     0B
<missing>      9 days ago   # debian.sh --arch 'arm64' ...                  109MB
```

Las instrucciones `ENV` y `CMD` ocupan 0 bytes porque solo modifican metadatos, no el sistema de archivos. Las instrucciones `RUN` que instalan paquetes son las que consumen espacio.

---

## 6. `docker image inspect` — metadatos completos

`docker image inspect` devuelve un JSON con todos los detalles de una imagen: arquitectura, sistema operativo, capas, variables de entorno, comando de arranque, etc.

```bash
# Muestra el JSON completo
docker image inspect python:3.12-slim

# Extrae un campo concreto con --format
docker image inspect --format '{{.Os}}/{{.Architecture}}' python:3.12-slim
docker image inspect --format '{{.Created}}' python:3.12-slim
docker image inspect --format '{{len .RootFS.Layers}} capas' python:3.12-slim
```

```text
linux/arm64
2026-06-11T03:13:44.000000000Z
4 capas
```

Campos útiles del JSON:

- `Os` / `Architecture`: plataforma de la imagen (importante para ARM64 como Raspberry Pi).
- `Created`: fecha de construcción.
- `Config.Env`: variables de entorno que incluye la imagen.
- `Config.Cmd`: comando por defecto al arrancar un contenedor.
- `RootFS.Layers`: lista de hashes SHA256 de cada capa.

---

## 7. Docker Desktop: pestaña Images

Si usas Docker Desktop (recomendado en Mac/Windows), la pestaña **Images** muestra visualmente toda esta información:

- Lista de imágenes con tamaño, tag y fecha.
- Botón **Inspect** equivalente a `docker image inspect`.
- Sección **Layers** con el historial de capas.
- Opción para limpiar imágenes no usadas con un clic.

---

## Resumen

| Concepto | Clave |
|---|---|
| Imagen | Plantilla de solo lectura |
| Registro | Docker Hub (o privado) |
| Tag | Versión; fijar siempre; evitar `latest` |
| Capas | Sistema de archivos incremental; se cachean y comparten |
| `docker pull` | Descarga imagen |
| `docker images` | Lista imágenes locales |
| `docker rmi` | Elimina imagen local |
| `docker history` | Muestra capas y tamaños |
| `docker image inspect` | Metadatos completos en JSON |

Mañana construirás tu primera imagen propia desde cero escribiendo un Dockerfile.

---

[Día 05 — Tu primer Dockerfile](../05_Primer_Dockerfile/)
