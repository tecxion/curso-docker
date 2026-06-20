# Día 21 — Imágenes multiarquitectura

Construyes tu imagen en el Mac y la subes al servidor… pero no arranca. El motivo más habitual es la **arquitectura**: tu Mac es ARM64 y tu VPS es amd64. Hoy aprendes a construir imágenes que funcionan en **ambas** plataformas con un solo comando, usando `buildx` — clave para el flujo "construyo en mi portátil, despliego en la Raspberry Pi".

---

## 1. Por qué importa la arquitectura

Cada procesador tiene una arquitectura de instrucciones diferente. Los dos que más nos importan en el mundo Docker son:

| Arquitectura    | Nombre común | Dónde la encuentras                        |
|-----------------|--------------|---------------------------------------------|
| `amd64`         | x86_64       | VPS (Hetzner, DigitalOcean), PCs con Intel/AMD |
| `arm64`         | aarch64      | Mac M1/M2/M3/M4, Raspberry Pi 4/5, AWS Graviton |

El problema aparece cuando **construyes en una arquitectura y despliegas en otra**. Por ejemplo, si usas un Mac con chip Apple Silicon (arm64) y tu VPS es amd64, la imagen que construyes localmente no va a funcionar en el servidor. Docker no puede ejecutar binarios compilados para una arquitectura diferente.

### Comprobar tu arquitectura actual

```bash
# Método 1: Docker te lo dice
docker info --format '{{.Architecture}}'

# Método 2: el propio sistema operativo
uname -m
```

```text
# En un Mac M1/M2 verás:
aarch64

# En un VPS con Intel/AMD verás:
x86_64
```

---

## 2. Qué es una imagen multi-arch

Una imagen multi-arch (multiarquitectura) es un **único tag** que contiene internamente manifests para distintas arquitecturas. Cuando haces `docker pull`, Docker selecciona automáticamente el manifest correcto para tu plataforma.

Por ejemplo, `python:3.12-slim` es una imagen multi-arch. Si la bajas en un Mac M1, Docker descarga la variante arm64. Si la bajas en un VPS amd64, descarga la variante amd64. El mismo tag, sin cambiar nada.

### Inspeccionar una imagen multi-arch

```bash
# Ver las arquitecturas disponibles en una imagen pública
docker manifest inspect python:3.12-slim | grep architecture
```

```text
# Salida típica:
"architecture": "amd64",
"architecture": "arm64",
"architecture": "arm",
"architecture": "386",
...
```

Otra forma de inspeccionarlo con buildx:

```bash
docker buildx imagetools inspect python:3.12-slim
```

Esto muestra un listado detallado con cada plataforma soportada.

---

## 3. Docker buildx

`buildx` es el constructor extendido de Docker. Viene incluido con Docker Desktop y permite construir imágenes para múltiples plataformas desde una sola máquina.

### Verificar que tienes buildx

```bash
docker buildx version
```

```text
# Salida esperada:
github.com/docker/buildx v0.14.0 ...
```

### Listar los builders disponibles

```bash
docker buildx ls
```

```text
# Salida típica:
NAME/NODE       DRIVER/ENDPOINT  STATUS   BUILDKIT PLATFORMS
default         docker                             
  default       default          running  v0.13.2  linux/arm64, linux/amd64, ...
desktop-linux   docker                             
  desktop-linux desktop-linux    running  v0.13.2  linux/arm64, linux/amd64, ...
```

El builder `default` usa el driver `docker`, que solo puede construir para la plataforma local. Para construir multi-arch necesitamos un builder con el driver `docker-container`.

---

## 4. Crear un builder

Para construir imágenes multi-arch necesitamos un builder dedicado que use el driver `docker-container`. Este driver levanta un contenedor de BuildKit con soporte para emulación QEMU.

```bash
# Crear el builder y activarlo como predeterminado
docker buildx create --name mibuilder --use

# Arrancar el builder y verificar las plataformas soportadas
docker buildx inspect --bootstrap
```

```text
# Salida esperada:
Name:          mibuilder
Driver:        docker-container
...
Platforms:     linux/amd64, linux/arm64, linux/riscv64, linux/ppc64le,
               linux/s390x, linux/386, linux/arm/v7, linux/arm/v6
```

### Emulación QEMU

Cuando construyes para una plataforma diferente a la tuya (por ejemplo, amd64 en un Mac arm64), Docker usa **QEMU** para emular esa arquitectura. Esto permite ejecutar los comandos `RUN` del Dockerfile como si estuvieras en la otra plataforma.

**Docker Desktop** instala los binarios de QEMU automáticamente. No necesitas hacer nada extra.

**En Linux** (servidor sin Docker Desktop), necesitas instalar QEMU manualmente:

```bash
# Instalar emuladores QEMU para todas las arquitecturas
docker run --privileged --rm tonistiigi/binfmt --install all
```

Este comando registra los binarios QEMU en el kernel del host. Solo hay que ejecutarlo una vez (o después de reiniciar).

---

## 5. Construir para múltiples plataformas

Con el builder creado, podemos construir una imagen para varias plataformas en un solo comando:

```bash
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t usuario/mi-app:1.0 \
  --push \
  .
```

### Por qué `--push` es obligatorio

Una imagen multi-arch es realmente un **manifest list** (una lista de manifests, cada uno apuntando a una imagen de una plataforma concreta). Este manifest list no se puede almacenar en la caché local de Docker porque la caché local solo soporta una plataforma.

Por eso, `--push` envía la imagen directamente al registry (Docker Hub, un registry privado, etc.) sin intentar cargarla localmente.

### Si solo quieres una plataforma

Si construyes para una sola plataforma, puedes usar `--load` para cargar la imagen en el daemon local:

```bash
# Construir solo para amd64 y cargar localmente
docker buildx build \
  --platform linux/amd64 \
  -t mi-app:1.0 \
  --load \
  .
```

Esto es útil para probar cómo se comporta tu app en una arquitectura diferente a la tuya (usando emulación QEMU en runtime).

### Usar un registry privado local

Si no quieres subir la imagen a Docker Hub, puedes usar el registry privado que configuramos en el [Día 20 — Registries](../20_Registries/readme.md):

```bash
# Asumiendo que tu registry local corre en localhost:5050
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t localhost:5050/mi-app:1.0 \
  --push \
  .
```

---

## 6. Verificar el manifest

Después de subir la imagen multi-arch al registry, puedes verificar que contiene ambas plataformas:

```bash
# Con buildx imagetools
docker buildx imagetools inspect usuario/mi-app:1.0
```

```text
# Salida esperada:
Name:      docker.io/usuario/mi-app:1.0
MediaType: application/vnd.oci.image.index.v1+json
Manifests:
  Name:      docker.io/usuario/mi-app:1.0@sha256:aaa...
  MediaType: application/vnd.oci.image.manifest.v1+json
  Platform:  linux/amd64

  Name:      docker.io/usuario/mi-app:1.0@sha256:bbb...
  MediaType: application/vnd.oci.image.manifest.v1+json
  Platform:  linux/arm64
```

También funciona con `docker manifest inspect`:

```bash
docker manifest inspect usuario/mi-app:1.0
```

Si ves ambas plataformas (`amd64` y `arm64`), la imagen está lista para desplegarse en cualquiera de los dos tipos de máquina.

---

## 7. El caso real: construir en Mac, desplegar en la Pi (o VPS)

El flujo de trabajo completo para un proyecto self-hosted:

```text
Mac (arm64)                    Registry                    VPS / Pi
  |                               |                          |
  |  docker buildx build          |                          |
  |  --platform amd64,arm64       |                          |
  |  --push                       |                          |
  |  --------------------------->  |                          |
  |                               |  docker pull mi-app:1.0  |
  |                               |  <----------------------  |
  |                               |                          |
  |                               |  (Docker selecciona la   |
  |                               |   variante correcta      |
  |                               |   automáticamente)       |
```

### Paso a paso

1. **En tu Mac**: construyes con `--platform linux/amd64,linux/arm64 --push`
2. **El registry** almacena ambas variantes bajo el mismo tag
3. **En el VPS (amd64)**: haces `docker pull` y Docker descarga la variante amd64
4. **En la Raspberry Pi (arm64)**: haces `docker pull` y Docker descarga la variante arm64

En ningún momento hay emulación en runtime. La emulación QEMU solo se usa durante la **construcción** (en los pasos `RUN` del Dockerfile). Una vez construida, cada variante contiene binarios nativos para su plataforma.

---

## 8. Emulación vs nativo

| Aspecto                    | Emulación (QEMU)                          | Nativo                              |
|----------------------------|-------------------------------------------|--------------------------------------|
| Cuándo ocurre              | Durante `docker buildx build`             | En runtime (`docker run`)            |
| Velocidad                  | 2-5x más lento que nativo                 | Velocidad normal                     |
| Precisión                  | Funciona para la mayoría de apps          | 100% compatible                      |
| Configuración              | Automática en Docker Desktop              | No necesita nada                     |
| Caso de uso                | Construir para plataformas que no tienes  | Ejecutar la imagen final             |

### Cuándo importa la velocidad de build

Si tu Dockerfile tiene muchos pasos `RUN` (compilar dependencias, por ejemplo), la emulación puede ser lenta. Para CI/CD intensivo, la alternativa es usar **runners nativos** para cada plataforma en lugar de emulación:

```yaml
# Ejemplo conceptual de CI/CD con runners nativos
# (lo veremos en detalle en el Día 22)
jobs:
  build-amd64:
    runs-on: ubuntu-latest     # runner amd64 nativo
  build-arm64:
    runs-on: ubuntu-arm64      # runner arm64 nativo
```

Pero para la mayoría de proyectos, la emulación QEMU en un solo runner es suficiente y mucho más simple.

---

## 9. Resumen

| Concepto                  | Comando / técnica                                      |
|---------------------------|--------------------------------------------------------|
| Ver tu arquitectura       | `docker info --format '{{.Architecture}}'`             |
| Inspeccionar imagen       | `docker manifest inspect python:3.12-slim`             |
| Versión de buildx         | `docker buildx version`                                |
| Listar builders           | `docker buildx ls`                                     |
| Crear builder             | `docker buildx create --name mibuilder --use`          |
| Arrancar builder          | `docker buildx inspect --bootstrap`                    |
| Build multi-arch          | `docker buildx build --platform amd64,arm64 --push .`  |
| Build single-arch         | `docker buildx build --platform amd64 --load .`        |
| Verificar manifest        | `docker buildx imagetools inspect usuario/mi-app:1.0`  |
| QEMU en Linux             | `docker run --privileged --rm tonistiigi/binfmt --install all` |

---

**Siguiente:** [Día 22 — CI/CD con Docker](../22_CICD/)
