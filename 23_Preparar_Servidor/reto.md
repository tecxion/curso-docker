# Día 23 · Reto — Tu servidor listo para producción

> Parte del [Día 23 — Preparar el servidor](readme.md)

---

## Enunciado

Consigue un servidor real y déjalo **preparado para producción**. Da igual de
dónde salga:

- 🥧 Una **Raspberry Pi** (4 o 5).
- ☁️ Un **VPS** de gama baja (Hetzner, DigitalOcean… ~5 €/mes).
- 💻 Un **PC viejo** con Ubuntu Server.
- 🧪 **¿Sin hardware ni ganas de pagar?** Monta una **máquina virtual** con
  VirtualBox + Ubuntu Server (repasa el montaje de VM del
  [Día 02](../02_Instalacion/readme.md)) o usa una **capa gratuita** de un VPS.
  Para practicar este día, una VM sirve perfectamente.

El objetivo es que ese servidor cumpla **toda** esta checklist verificable:

- [ ] Es accesible por **SSH con autenticación por clave** (sin contraseña).
- [ ] El **login por contraseña en SSH está desactivado**.
- [ ] Tiene un **usuario no-root con permisos sudo**.
- [ ] Tiene **Docker instalado** y funcionando (`docker run hello-world`).
- [ ] Puedes usar Docker **sin `sudo`**.
- [ ] Tiene **`ufw` activo** permitiendo solo 22, 80 y 443.
- [ ] El sistema está **actualizado**.

> 💡 Pista: el orden importa. Permite SSH en `ufw` **antes** de activar el
> firewall, y prueba el acceso por clave en una segunda terminal **antes** de
> desactivar las contraseñas. Así no te bloqueas.

---

<details>
<summary>Solución</summary>

Secuencia completa, desde un Ubuntu/Raspberry Pi OS recién instalado. Sustituye
`IP` por la IP de tu servidor y `deploy` por tu usuario.

### 1. En tu máquina: clave SSH

```bash
# Genera el par de claves (si no lo tienes ya)
ssh-keygen -t ed25519 -C "deploy@curso-docker"
```

### 2. Conectar y actualizar

```bash
ssh deploy@IP                          # primer acceso (o root@IP en un VPS)
sudo apt update && sudo apt upgrade -y
```

### 3. Usuario no-root con sudo

```bash
sudo adduser deploy                    # crea el usuario
sudo usermod -aG sudo deploy           # le da permisos sudo
```

### 4. Copiar la clave y desactivar contraseñas

```bash
# DESDE TU MÁQUINA:
ssh-copy-id deploy@IP                   # copia la clave pública
ssh deploy@IP                           # comprueba que entras sin contraseña

# EN EL SERVIDOR: edita /etc/ssh/sshd_config y deja:
#   PasswordAuthentication no
#   PubkeyAuthentication yes
sudo nano /etc/ssh/sshd_config
sudo systemctl restart ssh
# (verifica el acceso por clave en una SEGUNDA terminal antes de cerrar)
```

### 5. Instalar Docker

```bash
curl -fsSL https://get.docker.com | sh   # script oficial (ARM64 y amd64)
sudo usermod -aG docker $USER            # Docker sin sudo
exit                                     # re-loguear para aplicar el grupo
ssh deploy@IP
```

### 6. Firewall ufw (SSH PRIMERO)

```bash
sudo ufw allow 22/tcp     # ¡antes de enable!
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### Verificación

```bash
ssh deploy@IP                # entra sin pedir contraseña (clave)
sudo whoami                  # → root  (el usuario tiene sudo)
docker run hello-world       # → "Hello from Docker!"
docker compose version       # → muestra la versión del plugin
sudo ufw status              # → active, con 22/80/443 ALLOW
```

Si las cinco comprobaciones pasan, el servidor está listo para producción y
puedes avanzar al despliegue.

</details>

---

[Volver al readme del día](readme.md) | [Día 24 — Desplegar la app](../24_Desplegar_App/)
