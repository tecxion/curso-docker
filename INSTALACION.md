# Guía de Instalación de Docker

Esta guía cubre todas las formas de instalar Docker para seguir este curso. Elige la que mejor se adapte a tu sistema.

---

## Tabla de contenidos

1. [Docker Desktop en Windows](#1-docker-desktop-en-windows)
2. [Docker Desktop en macOS](#2-docker-desktop-en-macos)
3. [Recorrido por la interfaz de Docker Desktop](#3-recorrido-por-la-interfaz-de-docker-desktop)
4. [Instalación nativa en Linux por consola](#4-instalación-nativa-en-linux-por-consola)
5. [Máquina virtual con VirtualBox + Ubuntu](#5-máquina-virtual-con-virtualbox--ubuntu)
6. [Verificación final con hello-world](#6-verificación-final-con-hello-world)
7. [Problemas comunes](#7-problemas-comunes)

---

## 1. Docker Desktop en Windows

Docker Desktop para Windows incluye Docker Engine, Docker CLI, Docker Compose, y una interfaz gráfica para gestionar contenedores e imágenes.

### Requisitos

- Windows 10 (64 bits, versión 21H2 o superior) o Windows 11.
- Al menos 4 GB de RAM (se recomiendan 8 GB).
- Virtualización habilitada en la BIOS/UEFI (normalmente ya lo está).
- WSL 2 habilitado (Windows Subsystem for Linux 2).

### Paso 1: Habilitar WSL 2

Docker Desktop usa WSL 2 como backend en Windows. Para activarlo:

1. Abre **PowerShell como administrador** (clic derecho → "Ejecutar como administrador").
2. Ejecuta:

```powershell
wsl --install
```

3. Reinicia el ordenador cuando te lo pida.

Si ya tienes WSL instalado, asegúrate de que usas la versión 2:

```powershell
wsl --set-default-version 2
```

### Paso 2: Descargar Docker Desktop

Ve a [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/) y descarga el instalador para Windows.

### Paso 3: Instalar Docker Desktop

1. Ejecuta el instalador descargado (`Docker Desktop Installer.exe`).
2. En la pantalla de opciones, asegúrate de que está marcada la opción **"Use WSL 2 instead of Hyper-V"**.
3. Sigue los pasos del asistente y haz clic en **Install**.
4. Cuando termine, haz clic en **Close and restart** para reiniciar.

### Paso 4: Abrir Docker Desktop y el dashboard

1. Abre Docker Desktop desde el menú Inicio o el escritorio.
2. Acepta los términos de servicio si te lo pide.
3. Espera a que el icono de la ballena en la barra de tareas (esquina inferior derecha) se ponga en verde — significa que Docker está corriendo.
4. El **dashboard** se abre automáticamente o puedes abrirlo haciendo doble clic en el icono de la ballena.

> La primera vez puede tardar un minuto o dos en arrancar.

---

## 2. Docker Desktop en macOS

### ¿Intel o Apple Silicon?

Desde 2020, los Mac pueden tener dos tipos de procesador. Es importante descargar la versión correcta:

- **Intel (x86_64):** Mac anteriores a finales de 2020.
- **Apple Silicon (arm64):** Mac con chip M1, M2, M3, M4 o posterior.

Para saber cuál tienes: menú Apple () → **Acerca de este Mac**. Si pone "Chip: Apple M..." tienes Apple Silicon. Si pone "Procesador: Intel..." tienes Intel.

### Requisitos

- macOS 13 (Ventura) o superior recomendado (mínimo macOS 12 Monterey).
- Al menos 4 GB de RAM.

### Paso 1: Descargar Docker Desktop

Ve a [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/) y descarga la versión correcta:

- **"Download for Mac - Apple Silicon"** → para M1/M2/M3/M4.
- **"Download for Mac - Intel Chip"** → para Intel.

### Paso 2: Instalar

1. Abre el archivo `.dmg` descargado.
2. Arrastra el icono de **Docker** a la carpeta **Applications**.

### Paso 3: Abrir Docker Desktop y el dashboard

1. Abre Docker desde **Applications** o **Launchpad**.
2. Confirma que quieres abrir la aplicación si macOS te avisa.
3. Acepta los términos de servicio.
4. Espera a que el icono de la **ballena** en la barra de menús (parte superior derecha) se quede quieto — significa que Docker está corriendo.
5. El **dashboard** de Docker Desktop se abre automáticamente; si no, haz clic en el icono de la ballena → **Dashboard**. Es la interfaz gráfica que usaremos en paralelo a la terminal durante los primeros días (ver la sección siguiente).

> En Apple Silicon, Docker Desktop usa un motor optimizado para ARM64. El rendimiento es excelente y soporta imágenes multi-arquitectura.

---

## 3. Recorrido por la interfaz de Docker Desktop

Una vez instalado Docker Desktop, abre el dashboard. Estas son las secciones principales:

### Pestaña Containers

Muestra todos los contenedores, tanto los que están corriendo como los detenidos.

- Puedes ver el nombre, imagen, estado, puertos y cuánto tiempo lleva activo cada contenedor.
- Con los botones de la derecha puedes iniciar, detener, reiniciar, abrir una terminal dentro del contenedor o eliminarlo.
- Haciendo clic en un contenedor ves sus logs en tiempo real.

### Pestaña Images

Lista todas las imágenes Docker que tienes descargadas en tu máquina.

- Muestra el nombre, la etiqueta (tag), el tamaño y cuándo fue creada.
- Desde aquí puedes eliminar imágenes que ya no necesitas.
- El botón **Pull** sirve para descargar imágenes de Docker Hub.

### Pestaña Volumes

Muestra los volúmenes Docker — espacios de almacenamiento persistente que usan los contenedores.

- Puedes ver cuánto espacio ocupa cada volumen y qué contenedores lo usan.
- Desde aquí puedes eliminar volúmenes vacíos para liberar espacio.

### Pestaña Dev Environments (opcional)

Permite crear entornos de desarrollo reproducibles. No la usaremos en este curso, pero es útil para equipos.

### Settings (Configuración)

Accesible desde el icono de engranaje (⚙️) en la parte superior derecha.

- **General:** opción para que Docker arranque al iniciar el sistema.
- **Resources:** ajustar cuánta CPU, RAM y espacio en disco usa Docker.
- **Docker Engine:** configuración avanzada del daemon.

> Durante el curso usaremos Docker Desktop para ver visualmente lo que hacen los comandos. Es muy útil para principiantes.

---

## 4. Instalación nativa en Linux por consola

Si usas Linux directamente (sin máquina virtual), instala Docker Engine con el script oficial.

### Instalar con el script oficial

```bash
# Descarga e instala Docker con el script de conveniencia de Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

> Este script detecta tu distribución (Ubuntu, Debian, Fedora, etc.) y hace la instalación automáticamente.

### Post-instalación: añadir tu usuario al grupo docker

Por defecto, necesitas usar `sudo` para cada comando Docker. Para evitarlo, añade tu usuario al grupo `docker`:

```bash
# Añade tu usuario al grupo docker
sudo usermod -aG docker $USER

# Aplica el cambio sin cerrar sesión
newgrp docker
```

> También puedes cerrar sesión y volver a entrar para que el cambio surta efecto.

### Activar Docker al inicio del sistema

```bash
# Habilita Docker para que arranque con el sistema
sudo systemctl enable docker

# Arranca Docker ahora si no está corriendo
sudo systemctl start docker
```

### Verificar la instalación

```bash
docker --version
docker compose version
```

Deberías ver algo similar a:

```
Docker version 29.x.x, build ...
Docker Compose version v2.x.x
```

---

## 5. Máquina virtual con VirtualBox + Ubuntu

Esta opción es útil si:

- Tienes Windows y prefieres un entorno Linux completo (sin WSL).
- Quieres practicar la instalación de Docker en Linux antes de hacerlo en un servidor real.
- Quieres tener un entorno aislado que no afecte a tu sistema principal.

### Paso 1: Instalar VirtualBox

Descarga VirtualBox gratuito desde [virtualbox.org](https://www.virtualbox.org/) e instálalo en tu sistema.

### Paso 2: Descargar Ubuntu Server o Desktop

Ve a [ubuntu.com/download](https://ubuntu.com/download) y descarga la ISO de Ubuntu:

- **Ubuntu Server 24.04 LTS** — sin interfaz gráfica, como un servidor real (recomendado para practicar).
- **Ubuntu Desktop 24.04 LTS** — con interfaz gráfica, más amigable para principiantes.

### Paso 3: Crear la máquina virtual

1. Abre VirtualBox y haz clic en **Nueva**.
2. Nombre: `Ubuntu-Docker` (o el que prefieras).
3. Tipo: **Linux**, Versión: **Ubuntu (64-bit)**.
4. Memoria RAM: mínimo **2048 MB** (2 GB), recomendado 4096 MB.
5. Disco duro: crea un disco dinámico de al menos **20 GB**.
6. Haz clic en **Crear**.

### Paso 4: Instalar Ubuntu

1. Selecciona la máquina virtual y haz clic en **Iniciar**.
2. Cuando te pida, selecciona la ISO de Ubuntu descargada.
3. Sigue el asistente de instalación de Ubuntu.
4. Cuando termine, reinicia la máquina virtual.

### Paso 5: Instalar Docker en Ubuntu

Una vez dentro de Ubuntu (en la terminal), sigue los pasos de la [sección anterior](#4-instalación-nativa-en-linux-por-consola).

---

## 6. Verificación final con hello-world

Una vez instalado Docker (por cualquier método), verifica que todo funciona con el contenedor de prueba oficial:

```bash
docker run hello-world
```

Si todo está bien, verás un mensaje como este:

```
Hello from Docker!
This message shows that your installation appears to be working correctly.

To generate this message, Docker took the following steps:
 1. The Docker client contacted the Docker daemon.
 2. The Docker daemon pulled the "hello-world" image from the Docker Hub.
 3. The Docker daemon created a new container from that image which runs the
    executable that produces the output you are currently reading.
 4. The Docker daemon streamed that output to the Docker client, which sent it
    to your terminal.
...
```

Esto confirma que:
- Docker Engine está corriendo.
- Tu cliente Docker puede comunicarse con el daemon.
- Puedes descargar imágenes de Docker Hub.
- Puedes crear y ejecutar contenedores.

También verifica la versión de Docker Compose (v2 viene incluida con Docker Desktop):

```bash
docker compose version
```

> Nota: usamos `docker compose` (con espacio), no `docker-compose` (con guión). La versión v2 de Compose está integrada en Docker y es la forma actual de usarlo.

---

## 7. Problemas comunes

### "Cannot connect to the Docker daemon"

**Causa:** Docker no está corriendo.

**Solución:**
- En Windows/Mac: abre Docker Desktop y espera a que el icono de la ballena se ponga en verde.
- En Linux: `sudo systemctl start docker`

### "Permission denied" al ejecutar docker (Linux)

**Causa:** tu usuario no está en el grupo `docker`.

**Solución:**
```bash
sudo usermod -aG docker $USER
newgrp docker
```

### Docker Desktop se queda "starting" en Windows

**Causa:** problema con WSL 2.

**Solución:**
1. Abre PowerShell como administrador.
2. Ejecuta: `wsl --update`
3. Reinicia y vuelve a abrir Docker Desktop.

### "No space left on device" (sin espacio en disco)

**Causa:** Docker ha acumulado imágenes, contenedores y volúmenes sin usar.

**Solución:** limpia los recursos no usados:
```bash
# Elimina contenedores, redes e imágenes sin usar
docker system prune

# También elimina volúmenes sin usar (¡cuidado, borra datos!)
docker system prune --volumes
```

### Error "Virtualization not supported" en Windows

**Causa:** la virtualización no está habilitada en la BIOS.

**Solución:** reinicia el ordenador, entra a la BIOS/UEFI (normalmente pulsando F2, F10, F12 o Supr al arrancar) y habilita la opción "Intel VT-x" o "AMD-V" en la sección de CPU o Seguridad.

### "docker: command not found" en macOS

**Causa:** Docker Desktop no ha añadido los comandos al PATH de tu terminal.

**Solución:** cierra y vuelve a abrir la terminal. Si persiste, reinicia Docker Desktop.

---

> Para más detalles sobre el Día 02 del curso, que cubre la instalación paso a paso con ejercicios prácticos, ve a [02_Instalacion/](02_Instalacion/).
