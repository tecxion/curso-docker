# Día 23 — Preparar el servidor

Hasta ahora has construido, containerizado y optimizado una app Flask +
PostgreSQL en **tu máquina**. A partir de hoy empieza la fase de **despliegue**:
sacar esa app de tu portátil y ponerla a funcionar en un servidor real, accesible
las 24 horas.

El curso tiene un enfoque **self-hosting** (auto-alojamiento): nada de plataformas
mágicas que esconden lo que pasa por debajo. Vas a coger un servidor de verdad
—una Raspberry Pi, un PC viejo o un VPS barato— y dejarlo listo para producción:
acceso seguro, usuario sin privilegios, Docker instalado y un firewall configurado.

Hoy **preparamos el servidor**. En el [Día 24](../24_Desplegar_App/) desplegamos
la app encima.

```text
Tu máquina (dev)                    Servidor (prod)
┌──────────────┐                    ┌──────────────┐
│ docker build │   ── SSH / push ─▶ │  Día 24:     │
│ docker run   │                    │  docker      │
│ (Días 1-22)  │                    │  compose up  │
└──────────────┘                    └──────┬───────┘
                                           │
                              Día 23: dejar este servidor
                              seguro y con Docker listo
```

---

## 1. Opciones de servidor

No necesitas alquilar un datacenter. Cualquiera de estas tres opciones sirve para
el resto del curso. Elige según el hardware que tengas y cuánto quieras gastar.

| Opción | Arquitectura | Coste | Ventajas | Inconvenientes |
|---|---|---|---|---|
| **Raspberry Pi 4/5** | ARM64 | ~60-80 € (una vez) | Barata, bajo consumo (~5 W), la tienes en casa, ideal para aprender | IP dinámica (cambia sola), menos potencia, depende de tu internet doméstico |
| **PC viejo con Ubuntu Server** | amd64 | Gratis si ya lo tienes | Más potencia y RAM, reutilizas hardware | Consume más electricidad, ocupa sitio, ruido, también con IP dinámica en casa |
| **VPS cloud** (Hetzner, DigitalOcean…) | amd64 | ~5 €/mes | **IP estática**, encendido 24/7, sin hardware propio, buena conexión | Pago recurrente, está fuera de tu control físico |

> 💡 **Recomendación para el curso:** si vas a aprender y experimentar, una
> **Raspberry Pi** es lo más educativo y barato a largo plazo. Si quieres que tu
> app sea accesible desde internet con una IP estable y sin pelearte con tu
> router, un **VPS** de gama baja (Hetzner CX22, DigitalOcean droplet básico) es
> la opción más cómoda. Las dos arquitecturas (ARM64 y amd64) funcionan igual con
> Docker, como ya viste en el [Día 21 — Multiarquitectura](../21_Multiarquitectura/).

---

## 2. Instalar el sistema operativo

El objetivo es el mismo en los tres casos: tener un **Ubuntu Server** (o
**Raspberry Pi OS Lite**) recién instalado, sin entorno gráfico, accesible por SSH.

### Raspberry Pi

1. Descarga e instala **Raspberry Pi Imager** desde
   [raspberrypi.com/software](https://www.raspberrypi.com/software/).
2. Inserta la microSD (mínimo 16 GB) en tu ordenador.
3. En el Imager elige el sistema operativo:
   - **Raspberry Pi OS Lite (64-bit)** — recomendado, ligero y sin escritorio.
   - O bien **Ubuntu Server 64-bit** si prefieres el mismo SO que en un VPS.
4. **Muy importante:** antes de grabar, abre los **ajustes** (el engranaje ⚙️ o
   "Editar ajustes") y configura **de antemano**:
   - ✅ **Activar SSH** (con autenticación por contraseña, de momento).
   - ✅ **Nombre de usuario y contraseña** (por ejemplo, usuario `deploy`).
   - ✅ Wi-Fi (si no vas a usar cable) y zona horaria.
5. Graba la tarjeta, métela en la Pi y enciéndela. Arranca **sin pantalla ni
   teclado** (headless): entrarás por SSH.

> Configurar el usuario y SSH **desde el Imager** te ahorra tener que conectar un
> monitor a la Raspberry. Si lo olvidas, tendrás que enchufar pantalla y teclado.

### PC viejo

1. Descarga la imagen de **Ubuntu Server 24.04 LTS** desde
   [ubuntu.com/download/server](https://ubuntu.com/download/server).
2. Crea un USB de arranque (con [balenaEtcher](https://etcher.balena.io/) o
   `Rufus` en Windows) — el mismo proceso que viste para las VM en el
   [Día 02](../02_Instalacion/readme.md).
3. Arranca el PC desde el USB y sigue el instalador. Durante la instalación marca
   **"Install OpenSSH server"** para poder entrar por SSH desde el principio.
4. Al terminar, anota la IP local del servidor (`ip a` en su consola).

### VPS cloud

1. Crea una cuenta en el proveedor (Hetzner, DigitalOcean, etc.).
2. Crea un servidor nuevo eligiendo **Ubuntu 24.04 LTS**. El proveedor te lo
   entrega **ya instalado**.
3. Te darán una **IP pública** y, normalmente, la opción de pegar tu clave SSH
   pública durante la creación (recomendado — ver sección 3).

> Si nunca has instalado un Ubuntu en una máquina virtual y no tienes hardware,
> repasa el montaje de la VM en el [Día 02](../02_Instalacion/readme.md): una
> VirtualBox con Ubuntu Server te sirve perfectamente para practicar este día.

---

## 3. Acceso por SSH

**SSH** (Secure Shell) es la forma estándar de controlar un servidor de forma
remota desde tu terminal. La conexión va cifrada.

```bash
# Conexión básica: usuario, arroba, IP del servidor
ssh deploy@192.168.1.50      # IP local (Pi / PC en tu red)
ssh deploy@203.0.113.10      # IP pública (VPS)
```

### Contraseña vs. clave (autenticación)

Hay dos formas de autenticarte:

- **Por contraseña:** escribes la contraseña cada vez. Cómodo pero **inseguro**:
  los bots de internet prueban contraseñas en bucle contra el puerto 22.
- **Por clave pública/privada:** generas un par de claves. La **pública** vive en
  el servidor; la **privada** nunca sale de tu máquina. Es mucho más segura y, de
  paso, te ahorra escribir la contraseña.

### Generar tu par de claves (en TU máquina)

```bash
# Genera una clave moderna ed25519 (más segura y corta que RSA)
ssh-keygen -t ed25519 -C "deploy@curso-docker"
# Pulsa Enter para aceptar la ruta por defecto (~/.ssh/id_ed25519)
# Opcional: pon una passphrase para proteger la clave privada
```

Esto crea dos ficheros:

```text
~/.ssh/id_ed25519        ← clave PRIVADA (¡nunca la compartas!)
~/.ssh/id_ed25519.pub    ← clave PÚBLICA (esta es la que se copia al servidor)
```

### Copiar la clave pública al servidor

```bash
# Copia tu clave pública al servidor (te pedirá la contraseña una última vez)
ssh-copy-id deploy@192.168.1.50

# A partir de ahora puedes entrar sin contraseña:
ssh deploy@192.168.1.50
```

### Desactivar el login por contraseña (endurecer SSH)

Una vez confirmes que entras **con clave**, desactiva el acceso por contraseña
para que los bots no puedan ni intentarlo:

```bash
# En el SERVIDOR, edita la configuración de SSH
sudo nano /etc/ssh/sshd_config
```

Busca y deja estas líneas así:

```text
PasswordAuthentication no
PubkeyAuthentication yes
```

Recarga el servicio SSH:

```bash
sudo systemctl restart ssh
```

> ⚠️ **No te quedes fuera.** Antes de cerrar la sesión actual, **abre una segunda
> terminal** y comprueba que puedes entrar con la clave. Si algo falla, todavía
> tienes la primera sesión abierta para arreglarlo. Cerrar la única sesión sin
> probarlo es la forma más típica de bloquearte el acceso.

---

## 4. Crear un usuario no-root con sudo

Trabajar siempre como `root` es peligroso: un error o un comando malicioso tiene
poder total sobre el sistema. La buena práctica es usar un usuario normal con
permisos `sudo` para tareas de administración puntuales.

> En un VPS muchas veces entras como `root` la primera vez. En una Raspberry Pi
> con Raspberry Pi OS ya tienes el usuario que creaste en el Imager. Crea (o usa)
> un usuario dedicado al despliegue:

```bash
# Crea el usuario 'deploy' (te pedirá una contraseña y datos opcionales)
sudo adduser deploy

# Dale permisos de administrador añadiéndolo al grupo 'sudo'
sudo usermod -aG sudo deploy
```

Comprueba que el usuario tiene `sudo`:

```bash
# Cambia a ese usuario y prueba un comando con privilegios
su - deploy
sudo whoami        # debe responder: root
```

A partir de aquí, **haz todo el resto del día como `deploy`**, no como `root`.

---

## 5. Instalar Docker en el servidor

Docker se instala igual en Raspberry Pi OS y en Ubuntu, y en ambas
arquitecturas (ARM64 y amd64). La forma oficial más sencilla es el **script de
conveniencia** de Docker:

```bash
# Descarga y ejecuta el script oficial de instalación de Docker
curl -fsSL https://get.docker.com | sh
```

> El script detecta tu distribución y arquitectura automáticamente e instala
> **Docker Engine** + el **plugin de Compose**. Es la vía recomendada para
> servidores (en escritorio usábamos Docker Desktop, ver [Día 02](../02_Instalacion/readme.md)).

### Usar Docker sin `sudo`

Por defecto, Docker exige `sudo`. Añade tu usuario al grupo `docker` para evitarlo:

```bash
# Añade el usuario actual al grupo docker
sudo usermod -aG docker $USER

# El cambio de grupo NO aplica hasta que vuelvas a iniciar sesión:
exit            # cierra la sesión SSH
# ...y vuelve a conectar:
ssh deploy@192.168.1.50
```

### Verificar la instalación

```bash
# Lanza el contenedor de prueba oficial
docker run hello-world
```

Si ves el mensaje *"Hello from Docker!"*, todo funciona: Docker descargó la
imagen, creó el contenedor y lo ejecutó.

---

## 6. Docker Compose

El script anterior ya instala el **plugin de Compose** (el comando moderno
`docker compose`, sin guion). No hay que instalar nada aparte. Verifícalo:

```bash
# Comprueba la versión del plugin de Compose
docker compose version
```

> Si en lugar de `docker compose` (con espacio) necesitaras el binario antiguo
> `docker-compose` (con guion), ya está obsoleto. Todo el curso usa la forma
> moderna que viste desde el [Día 11](../11_Docker_Compose_Intro/).

---

## 7. Firewall con ufw

`ufw` (Uncomplicated Firewall) es la forma sencilla de gestionar el firewall en
Ubuntu/Debian. La idea es **cerrar todo menos lo que necesitas**: SSH (22), HTTP
(80) y HTTPS (443).

> ⚠️ **El orden importa muchísimo.** Si activas el firewall (`ufw enable`)
> **antes** de permitir el puerto 22, perderás tu sesión SSH y no podrás volver a
> entrar (sobre todo en un VPS sin acceso físico). **Permite siempre SSH PRIMERO.**

```bash
# 1) PRIMERO permite SSH — antes de activar nada
sudo ufw allow 22/tcp

# 2) Permite el tráfico web (lo usará la app en el Día 24)
sudo ufw allow 80/tcp     # HTTP
sudo ufw allow 443/tcp    # HTTPS

# 3) AHORA sí, activa el firewall
sudo ufw enable

# 4) Comprueba las reglas activas
sudo ufw status
```

Deberías ver algo como:

```text
Status: active

To                         Action      From
--                         ------      ----
22/tcp                     ALLOW       Anywhere
80/tcp                     ALLOW       Anywhere
443/tcp                    ALLOW       Anywhere
```

---

## 8. Buenas prácticas mínimas

Con el servidor accesible y Docker listo, dedica cinco minutos a lo básico de
seguridad. No necesitas ser un experto, solo cubrir lo esencial:

- **Mantén el sistema actualizado:**

  ```bash
  sudo apt update && sudo apt upgrade -y
  ```

- **Actualizaciones de seguridad automáticas** con `unattended-upgrades`:

  ```bash
  sudo apt install -y unattended-upgrades
  sudo dpkg-reconfigure --priority=low unattended-upgrades
  ```

- **`fail2ban`** (mención breve): bloquea IPs que fallan el login muchas veces.
  Útil si tu servidor está expuesto a internet:

  ```bash
  sudo apt install -y fail2ban
  ```

- **No expongas el daemon de Docker.** Nunca abras el socket de Docker por TCP a
  internet (`-H tcp://0.0.0.0:2375`): es acceso root remoto sin autenticación.
  Recuerda lo que viste en el [Día 19 — Seguridad](../19_Seguridad/).
- **Usa el usuario no-root** que creaste en la sección 4 para todo el trabajo
  diario. Deja `root` solo para emergencias.

---

## 9. Resumen / checklist

Al terminar el día, tu servidor debe cumplir **todo** esto. Verifícalo:

- [ ] Sistema operativo instalado (Raspberry Pi OS Lite / Ubuntu Server).
- [ ] Entras por **SSH con clave** (`ssh deploy@IP` sin pedir contraseña).
- [ ] El **login por contraseña está desactivado** (`PasswordAuthentication no`).
- [ ] Existe un **usuario no-root con sudo** (`deploy`) y lo usas para todo.
- [ ] **Docker instalado** y verificado (`docker run hello-world` funciona).
- [ ] Puedes usar Docker **sin `sudo`** (usuario en el grupo `docker`).
- [ ] **Docker Compose** disponible (`docker compose version` responde).
- [ ] **Firewall `ufw` activo** con 22, 80 y 443 permitidos (`sudo ufw status`).
- [ ] Sistema actualizado y actualizaciones automáticas configuradas.

Si todas las casillas están marcadas, tienes un servidor **listo para
producción**. En el siguiente día le subimos la app.

---

➡️ **Siguiente:** [Día 24 — Desplegar la app](../24_Desplegar_App/)

### Practica y reto

- 🛠️ [Práctica — Preparar un servidor Ubuntu desde cero](practica/comandos.md)
- 🎯 [Reto — Tu servidor listo para producción](reto.md)
