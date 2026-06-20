# Día 23 · Práctica — Preparar un servidor Ubuntu desde cero

> Parte del [Día 23 — Preparar el servidor](../readme.md)

---

Este fichero es un **runbook**: una secuencia de comandos en orden, desde un
Ubuntu Server (o Raspberry Pi OS) recién instalado hasta un servidor **seguro y
listo para Docker**. Sigue los pasos de arriba abajo.

Sustituye en todos los ejemplos:

- `IP` → la IP de tu servidor (ej. `192.168.1.50` o la pública del VPS).
- `deploy` → el nombre de usuario que quieras para el despliegue.

---

## Paso 0 — En TU máquina: generar la clave SSH (una sola vez)

```bash
# Genera un par de claves ed25519 si aún no tienes una
ssh-keygen -t ed25519 -C "deploy@curso-docker"
# Enter para la ruta por defecto (~/.ssh/id_ed25519); passphrase opcional

# Comprueba que se han creado la privada y la pública
ls -l ~/.ssh/id_ed25519*
```

---

## Paso 1 — Primer acceso al servidor

```bash
# Entra por SSH por primera vez (con la contraseña que pusiste al instalar)
ssh deploy@IP
# En un VPS quizá entres como root la primera vez: ssh root@IP
```

---

## Paso 2 — Actualizar el sistema

```bash
# Refresca la lista de paquetes e instala las actualizaciones disponibles
sudo apt update && sudo apt upgrade -y
```

---

## Paso 3 — Crear el usuario no-root con sudo

> Sáltate este paso si ya creaste el usuario `deploy` en el Raspberry Pi Imager.
> Si entraste como `root` (típico en VPS), créalo ahora.

```bash
# Crea el usuario (pide contraseña y datos opcionales)
sudo adduser deploy

# Dale permisos de administración (grupo sudo)
sudo usermod -aG sudo deploy

# Comprueba que puede usar sudo
su - deploy
sudo whoami        # debe imprimir: root
exit
```

---

## Paso 4 — Copiar tu clave pública (desde TU máquina)

```bash
# DESDE TU MÁQUINA (abre otra terminal local), copia la clave al usuario deploy
ssh-copy-id deploy@IP

# Comprueba que ahora entras SIN contraseña
ssh deploy@IP
```

A partir de aquí, **trabaja conectado como `deploy`**.

---

## Paso 5 — Endurecer SSH (desactivar contraseñas)

> ⚠️ Mantén ESTA sesión abierta. Abre una segunda terminal y prueba el acceso por
> clave antes de cerrar nada.

```bash
# Edita la configuración del servidor SSH
sudo nano /etc/ssh/sshd_config
```

Deja estas líneas así (descomenta si hace falta):

```text
PasswordAuthentication no
PubkeyAuthentication yes
```

```bash
# Aplica los cambios reiniciando el servicio SSH
sudo systemctl restart ssh

# En una SEGUNDA terminal, verifica que sigues entrando:
#   ssh deploy@IP   → debe funcionar sin pedir contraseña
```

---

## Paso 6 — Instalar Docker

```bash
# Script oficial de Docker (detecta distro y arquitectura solo)
curl -fsSL https://get.docker.com | sh

# Permite usar Docker sin sudo: añade tu usuario al grupo docker
sudo usermod -aG docker $USER

# El grupo nuevo no aplica hasta re-loguear: sal y vuelve a entrar
exit
```

```bash
# Vuelve a conectar para que el grupo docker tenga efecto
ssh deploy@IP
```

---

## Paso 7 — Verificar Docker y Compose

```bash
# Versión de Docker Engine
docker --version

# Contenedor de prueba (debe imprimir "Hello from Docker!")
docker run hello-world

# Plugin de Docker Compose (forma moderna, sin guion)
docker compose version
```

---

## Paso 8 — Configurar el firewall ufw

> ⚠️ **Permite SSH (22) ANTES de activar el firewall** o te quedarás fuera.

```bash
# 1) PRIMERO: permitir SSH
sudo ufw allow 22/tcp

# 2) Permitir tráfico web (lo usará la app en el Día 24)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# 3) Activar el firewall
sudo ufw enable

# 4) Verificar las reglas
sudo ufw status
```

---

## Paso 9 — Buenas prácticas mínimas

```bash
# Actualizaciones de seguridad automáticas
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure --priority=low unattended-upgrades

# (Opcional) fail2ban para bloquear ataques de fuerza bruta a SSH
sudo apt install -y fail2ban
```

---

## Verificación final

Si todos estos comandos responden correctamente, el servidor está listo:

```bash
ssh deploy@IP                # entras sin contraseña (clave)
sudo whoami                  # root  → tienes sudo
docker run hello-world       # "Hello from Docker!"
docker compose version       # muestra la versión del plugin
sudo ufw status              # active, con 22/80/443 permitidos
```

Servidor preparado. En el [Día 24 — Desplegar la app](../../24_Desplegar_App/)
subimos la app Flask + PostgreSQL encima.
