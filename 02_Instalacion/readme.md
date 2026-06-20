# Día 02 — Instalación

Hoy instalamos Docker en tu máquina y comprobamos que todo funciona. Al acabar tendrás Docker corriendo, conocerás la interfaz gráfica de Docker Desktop y habrás lanzado tu primer contenedor.

---

## ¿Por dónde empiezo? Elige tu camino

Hay tres formas de tener Docker listo para este curso. Elige la que corresponda a tu sistema:

```text
┌─────────────────────────────────────────────────────────────┐
│                 ¿Qué sistema usas?                          │
│                                                             │
│   Windows / macOS          Linux nativo        Sin ganas de │
│   (o quieres GUI)          (Ubuntu, Debian,    instalar en  │
│                            Fedora, etc.)       tu SO...     │
│         │                        │                  │       │
│         ▼                        ▼                  ▼       │
│  Docker Desktop         Docker Engine        Máquina        │
│  (recomendado)          por consola          virtual        │
└─────────────────────────────────────────────────────────────┘
```

| Opción | Cuándo usarla | Dificultad |
|---|---|---|
| **Docker Desktop** (Windows / Mac) | Primera opción para Windows y Mac. Incluye GUI, CLI y Compose. | Fácil |
| **Docker Engine en Linux** | Si usas Linux como SO principal. Más ligero, sin GUI. | Media |
| **Máquina virtual (VirtualBox + Ubuntu)** | Quieres un entorno Linux aislado, o tienes Windows sin WSL 2. | Media |

> Para el detalle completo de cada método (capturas, solución de errores, requisitos exactos) consulta la guía larga: [../INSTALACION.md](../INSTALACION.md).

---

## Docker Desktop: instalación rápida

### Windows

1. Activa **WSL 2** en PowerShell como administrador:

```powershell
wsl --install
```

2. Descarga el instalador desde [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/).
3. Ejecuta el instalador y marca la opción **"Use WSL 2 instead of Hyper-V"**.
4. Reinicia cuando te lo pida.

### macOS

1. Descarga Docker Desktop desde [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/). Elige la versión correcta:
   - **Apple Silicon (M1/M2/M3/M4):** "Download for Mac - Apple Silicon"
   - **Intel:** "Download for Mac - Intel Chip"
2. Abre el `.dmg` y arrastra Docker a Applications.
3. Abre Docker Desktop desde Applications.

### Linux

```bash
# Instala Docker Engine con el script oficial
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Añade tu usuario al grupo docker (para no usar sudo siempre)
sudo usermod -aG docker $USER
newgrp docker

# Habilita Docker al arrancar
sudo systemctl enable --now docker
```

> Guía completa de cada método con requisitos, capturas y problemas comunes: [../INSTALACION.md](../INSTALACION.md).

---

## Recorrido por Docker Desktop

Una vez instalado, abre Docker Desktop. Así es como está organizado:

### La ballena en la barra

```text
macOS ──▶ barra de menús (parte superior derecha)  🐋
Windows ──▶ barra de tareas (esquina inferior derecha)  🐋
```

- La ballena **moviéndose** = Docker está arrancando, espera.
- La ballena **quieta** = Docker está listo para usarse.

Haz clic en la ballena para abrir el **dashboard** (o abre Docker Desktop desde Applications/Menú Inicio).

### Las pestañas principales

```text
┌──────────────────────────────────────────────────┐
│  Docker Desktop Dashboard                        │
│  ─────────────────────────────────────────────  │
│  [Containers]  [Images]  [Volumes]  [Builds]    │
│                                                  │
│  Containers ◀── aquí verás tus contenedores      │
│  ┌────────────────────────────────────────────┐  │
│  │ Nombre │ Imagen │ Estado │ Puertos │ ...  │  │
│  └────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────┘
```

**Pestaña Containers**
- Lista todos los contenedores: los que están corriendo y los que ya terminaron.
- Puedes ver nombre, imagen base, estado (`running` / `exited`), puertos y tiempo activo.
- Botones: ▶ iniciar, ■ detener, 🗑 eliminar, y un icono de terminal para abrir una shell dentro.
- Haz clic en el nombre del contenedor → verás sus **logs en tiempo real**.

**Pestaña Images**
- Todas las imágenes descargadas en tu máquina: nombre, tag, tamaño, fecha.
- Botón **Pull** para descargar imágenes de Docker Hub sin necesidad de abrir la terminal.
- Desde aquí puedes eliminar imágenes que ya no uses.

**Pestaña Volumes**
- Los volúmenes son "carpetas persistentes" que usan los contenedores para guardar datos.
- Los veremos en profundidad en días posteriores. Por ahora solo saber que existen.

**Terminal integrada**
Docker Desktop incluye una terminal accesible desde el icono de terminal (a veces etiquetado **"Open in terminal"**) dentro de cada contenedor en la pestaña Containers. También puedes usar tu terminal habitual — todos los comandos de la CLI funcionan igual.

> Tip: mantén Docker Desktop abierto mientras aprendes los comandos. Es muy útil ver en tiempo real cómo aparecen y desaparecen contenedores e imágenes.

---

## Tu primer contenedor: `docker run hello-world`

Este es el comando de verificación oficial de Docker. Ejecútalo en tu terminal:

```bash
docker run hello-world
```

### ¿Qué hace cada parte?

```text
docker   run   hello-world
  │       │         │
  │       │         └── nombre de la imagen a usar
  │       └──────────── subcomando: "crea y ejecuta un contenedor"
  └──────────────────── el programa Docker (CLI)
```

### Salida real que verás

La primera vez que lo ejecutas, Docker no tiene la imagen en local y la descarga:

```bash
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
58dee6a49ef1: Pull complete
Digest: sha256:96498ffd522e70807ab6384a5c0485a79b9c7c08ca79ba08623edcad1054e62d
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
This message shows that your installation appears to be working correctly.

To generate this message, Docker took the following steps:
 1. The Docker client contacted the Docker daemon.
 2. The Docker daemon pulled the "hello-world" image from the Docker Hub.
    (arm64v8)
 3. The Docker daemon created a new container from that image which runs the
    executable that produces the output you are currently reading.
 4. The Docker daemon streamed that output to the Docker client, which sent it
    to your terminal.
```

### Qué significa cada línea

| Línea | Qué está pasando |
|---|---|
| `Unable to find image 'hello-world:latest' locally` | Docker busca la imagen en tu máquina y no la encuentra (lógico, es la primera vez). |
| `Pulling from library/hello-world` | La descarga desde Docker Hub (el repositorio oficial). |
| `Pull complete` / `Digest` | Descarga completada y verificada con su hash. |
| `Hello from Docker!` | El contenedor arrancó y ejecutó su programa. |
| Los 4 pasos numerados | Docker te explica qué hizo internamente (CLI → daemon → Hub → contenedor → output). |

La segunda vez que ejecutes `docker run hello-world`, la descarga no ocurre porque la imagen ya está en local. Verás solo el mensaje `Hello from Docker!`.

> **Nota sobre tu arquitectura:** la línea `(arm64v8)` aparece porque este ejemplo se ejecutó en un Mac con Apple Silicon (chips M1/M2/M3…). En un PC con Windows o Linux x86-64 esa línea pondrá `(amd64)` o no aparecerá. Es normal: Docker descarga la versión de la imagen adecuada para tu tipo de procesador.

### Verlo en Docker Desktop

Después de ejecutar el comando, abre Docker Desktop:

- **Pestaña Containers:** aparecerá un contenedor con estado `Exited (0)` (terminó sin errores). El nombre es aleatorio (algo como `silly_ganguly`).
- **Pestaña Images:** aparecerá `hello-world` con el tag `latest` y su tamaño (~20 KB).

---

## `docker version`: información del cliente y del servidor

```bash
docker version
```

Salida (abreviada; tus números de versión pueden variar):

```text
Client:
 Version:           29.5.3
 API version:       1.54
 OS/Arch:           darwin/arm64

Server: Docker Desktop 4.78.0
 Engine:
  Version:          29.5.3
  API version:      1.54
  OS/Arch:          linux/arm64
```

Dos bloques importantes:
- **Client:** el programa `docker` que escribes en la terminal (corre en tu SO).
- **Server / Engine:** el daemon Docker que gestiona contenedores (corre en una VM ligera en Mac/Windows, directamente en Linux).

Si el bloque Server no aparece → Docker no está corriendo. Abre Docker Desktop.

---

## `docker info`: estado detallado del sistema

```bash
docker info
```

Muestra un resumen de toda la instalación. La salida es larga; estas son las líneas más útiles al principio (van dentro del bloque `Server:`):

```text
Server:
 Containers: 0          ← cuántos contenedores tienes (running + stopped)
  Running: 0
  Paused: 0
  Stopped: 0
 Images: 1              ← cuántas imágenes tienes descargadas
 Server Version: 29.5.3 ← versión del Engine
 CPUs: 12               ← recursos disponibles para Docker
 Total Memory: 7.75GiB
```

---

## Comprobación final: ¿todo funciona?

Ejecuta esta secuencia. Si los tres comandos responden sin errores, Docker está perfecto:

```bash
# 1. Versión del cliente y del servidor
docker version

# 2. Estado general
docker info

# 3. El contenedor de prueba oficial
docker run hello-world
```

Si algo falla, consulta la sección [Problemas comunes](../INSTALACION.md#7-problemas-comunes) en la guía de instalación.

---

## Resumen del día

- Tienes **tres caminos** para instalar Docker: Desktop (Win/Mac), Engine en Linux, o máquina virtual.
- **Docker Desktop** es la opción recomendada en Windows y Mac: incluye la GUI, la CLI y Compose.
- La **ballena** en la barra de sistema es la señal de que Docker está activo.
- Las pestañas **Containers**, **Images** y **Volumes** del dashboard te permiten gestionar todo sin tocar la terminal.
- `docker run hello-world` es el "hola mundo" oficial que confirma que la instalación funciona.
- `docker version` y `docker info` dan información completa de tu instalación.

Mañana usaremos estos fundamentos para explorar los primeros comandos en serio.

---

[Día 03 — Primeros comandos](../03_Primeros_Comandos/)
