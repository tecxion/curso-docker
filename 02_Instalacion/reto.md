# Reto — Día 02: Instalación

## Objetivo

Confirmar que Docker está instalado y funcionando en tu máquina ejecutando dos contenedores distintos, y localizarlos después en Docker Desktop.

---

## Enunciado

### Parte 1: `hello-world`

Ejecuta el contenedor de prueba oficial de Docker:

```bash
docker run hello-world
```

**Lo que debes conseguir:**
- Ver el mensaje `Hello from Docker!` en la terminal.
- Ver el contenedor (estado `Exited`) en la pestaña **Containers** de Docker Desktop.
- Ver la imagen `hello-world` en la pestaña **Images** de Docker Desktop.

---

### Parte 2: Ubuntu interactivo

Lanza un contenedor Ubuntu con una shell interactiva:

```bash
docker run -it ubuntu bash
```

Una vez dentro del contenedor (el prompt cambia a algo como `root@abc123:/# `):

1. Escribe algún comando Linux, por ejemplo:

```bash
cat /etc/os-release
```

2. Sal del contenedor:

```bash
exit
```

**Lo que debes conseguir:**
- Entrar a la shell del contenedor (prompt cambia).
- Ver el fichero `/etc/os-release` con la información de Ubuntu.
- Salir limpiamente con `exit` (el contenedor pasa a estado `Exited`).
- Ver el contenedor ubuntu en la pestaña **Containers** de Docker Desktop.
- Ver la imagen `ubuntu` en la pestaña **Images** de Docker Desktop.

---

### Parte 3: Localiza todo en Docker Desktop

Abre Docker Desktop y responde mentalmente (o anota):

1. ¿Cuántos contenedores tienes en la pestaña **Containers**? ¿Cuál es su estado?
2. ¿Cuántas imágenes tienes en la pestaña **Images**? ¿Cuánto espacio ocupan?
3. ¿Qué información ves si haces clic en el nombre de uno de los contenedores?

---

## Preguntas de reflexión

Antes de ver la solución, piénsalo:

- ¿Qué diferencia hay entre `docker run hello-world` y `docker run -it ubuntu bash`?
- ¿Por qué el contenedor de `hello-world` termina solo y el de ubuntu termina cuando escribes `exit`?
- ¿Qué significa el estado `Exited (0)`?

---

<details>
<summary>Solución</summary>

## Solución completa

### Parte 1: `hello-world`

```bash
docker run hello-world
```

**Salida esperada:**

```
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

To try something more ambitious, you can run an Ubuntu container with:
 $ docker run -it ubuntu bash
```

> La primera línea `Unable to find image...` solo aparece la primera vez. En ejecuciones posteriores la imagen ya está en local y esa línea no sale.

**En Docker Desktop — pestaña Containers:**

```
NOMBRE           IMAGEN        ESTADO          PUERTOS
silly_ganguly    hello-world   Exited (0)      —
```

El nombre (silly_ganguly u otro) es aleatorio. El estado `Exited (0)` significa que el contenedor terminó correctamente (código de salida 0 = sin errores).

**En Docker Desktop — pestaña Images:**

```
NOMBRE           TAG       TAMAÑO
hello-world      latest    ~20 KB
```

---

### Parte 2: Ubuntu interactivo

```bash
docker run -it ubuntu bash
```

**¿Qué significan las flags?**

```text
docker run  -i        -t         ubuntu    bash
             │         │            │        │
             │         │            │        └── comando a ejecutar dentro
             │         │            └─────────── imagen a usar
             │         └──────────────────────── -t: asigna una terminal (TTY)
             └────────────────────────────────── -i: modo interactivo (mantiene stdin abierto)
```

Sin `-it` el contenedor arrancaría y terminaría inmediatamente porque no hay ningún proceso que lo mantenga vivo.

**Salida esperada al arrancar:**

```
Unable to find image 'ubuntu:latest' locally
latest: Pulling from library/ubuntu
...
Status: Downloaded newer image for ubuntu:latest
root@a1b2c3d4e5f6:/#
```

El prompt cambia a `root@<id_contenedor>:/#`. Ahora estás **dentro** del contenedor.

**Ejecuta un comando de ejemplo:**

```bash
root@a1b2c3d4e5f6:/# cat /etc/os-release
```

Salida esperada:

```
PRETTY_NAME="Ubuntu 24.04.x LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
VERSION="24.04 LTS (Noble Numbat)"
ID=ubuntu
```

> La versión exacta puede variar según el tag `latest` de Ubuntu en el momento de la descarga.

**Sal del contenedor:**

```bash
root@a1b2c3d4e5f6:/# exit
```

Vuelves a la terminal de tu máquina. El contenedor ha terminado.

**En Docker Desktop — pestaña Containers:**

Verás ahora dos contenedores, ambos con estado `Exited (0)`:

```
NOMBRE              IMAGEN        ESTADO
happy_einstein      ubuntu        Exited (0)
silly_ganguly       hello-world   Exited (0)
```

Haz clic en el nombre del contenedor ubuntu → verás sus **logs**: el historial de lo que escribiste dentro.

**En Docker Desktop — pestaña Images:**

```
NOMBRE        TAG       TAMAÑO
ubuntu        latest    ~80 MB
hello-world   latest    ~20 KB
```

---

### Parte 3: Respuestas a las preguntas de reflexión

**¿Qué diferencia hay entre `docker run hello-world` y `docker run -it ubuntu bash`?**

- `hello-world` ejecuta un programa que imprime texto y termina solo. No necesita interacción.
- `ubuntu bash` lanza una shell interactiva. Necesita `-it` para que puedas escribir comandos. Termina cuando escribes `exit`.

**¿Por qué `hello-world` termina solo y ubuntu termina con `exit`?**

Un contenedor Docker corre mientras su proceso principal está vivo. En `hello-world`, el proceso es un programa que imprime texto y termina (en milisegundos). En ubuntu con bash, el proceso principal es `bash`, que sigue vivo hasta que escribes `exit` (o Ctrl+D).

**¿Qué significa `Exited (0)`?**

El número entre paréntesis es el **código de salida** del proceso. `0` significa éxito (sin errores). Si fuera `Exited (1)` o cualquier número distinto de 0, indicaría que el proceso terminó con algún error.

---

### Limpieza opcional

Los contenedores detenidos ocupan espacio. Puedes eliminarlos:

```bash
# Elimina un contenedor por nombre o ID
docker rm silly_ganguly
docker rm happy_einstein

# O elimina todos los contenedores detenidos de una vez
docker container prune
```

También puedes eliminarlos desde Docker Desktop: pestaña **Containers** → icono de papelera 🗑.

</details>

---

[Volver al readme del día](readme.md) | [Día 03 — Primeros comandos](../03_Primeros_Comandos/)
