# Día 19 — Seguridad de contenedores

Ya sabes construir imágenes pequeñas y desplegar tu app. Pero antes de exponerla a internet, hay que **protegerla**. Hoy aprendes las prácticas de seguridad esenciales: no correr como root, restringir privilegios, gestionar secretos sin filtrarlos y escanear tus imágenes en busca de vulnerabilidades.

---

## 1. Por qué importa la seguridad en contenedores

Los contenedores comparten el kernel del sistema operativo con el host. Esto significa que si un proceso dentro de un contenedor corre como **root** y un atacante consigue escapar del contenedor (*container breakout*), tiene privilegios de root en la máquina anfitriona.

La superficie de ataque de un contenedor incluye:

- **Imagen base**: vulnerabilidades en el sistema operativo y paquetes instalados.
- **Dependencias de la app**: bibliotecas con CVEs conocidos.
- **Configuración del contenedor**: permisos, capabilities, sistema de ficheros.
- **Secretos**: credenciales expuestas en variables de entorno o capas de la imagen.

Docker aísla, pero no es una barrera de seguridad tan fuerte como una máquina virtual. La buena noticia es que con unas pocas prácticas podemos reducir el riesgo significativamente.

---

## 2. Usuario no-root

En el [Día 16 — Optimización de imágenes](../16_Optimizacion_Imagenes/readme.md) ya vimos un adelanto de esta técnica. Ahora la desarrollamos completa.

Por defecto, el proceso principal de un contenedor corre como **root** (uid 0). La solución es crear un usuario sin privilegios y cambiar a él antes de ejecutar la app.

```dockerfile
# Crear usuario sin privilegios
RUN useradd --create-home --uid 1001 --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

# Cambiar al usuario no-root
USER appuser
```

Explicación de las opciones de `useradd`:

| Opción              | Función                                              |
|----------------------|------------------------------------------------------|
| `--create-home`      | Crea `/home/appuser` (necesario para algunas libs)    |
| `--uid 1001`         | UID fijo, evita conflictos con usuarios del host      |
| `--shell /usr/sbin/nologin` | Impide login interactivo (seguridad extra)    |

### Verificar que funciona

```bash
# Construir la imagen
docker build -t mi-app-segura -f Dockerfile.seguro .

# Comprobar que el proceso corre como appuser, no como root
docker run --rm mi-app-segura whoami
# Salida esperada: appuser

docker run --rm mi-app-segura id
# Salida esperada: uid=1001(appuser) gid=1001(appuser) groups=1001(appuser)
```

Si el resultado fuera `root`, revisa que la instrucción `USER appuser` esté presente en el Dockerfile y que no haya un `USER root` posterior.

---

## 3. Principio de mínimo privilegio

Además del usuario no-root, Docker ofrece varias opciones para restringir lo que un contenedor puede hacer.

### 3.1 Sistema de ficheros de solo lectura

Con `--read-only` el contenedor no puede escribir en su sistema de ficheros. Si la app necesita escribir archivos temporales, le proporcionamos un tmpfs:

```bash
docker run --read-only --tmpfs /tmp mi-app-segura
```

Esto impide que un atacante modifique binarios o scripts dentro del contenedor.

### 3.2 Linux capabilities

El kernel de Linux divide los privilegios de root en *capabilities* individuales. Por defecto, Docker concede un subconjunto de capabilities a cada contenedor. La práctica recomendada es eliminar todas y devolver solo las necesarias:

```bash
docker run \
  --cap-drop ALL \
  --cap-add NET_BIND_SERVICE \
  mi-app-segura
```

| Capability            | Permite                                             |
|------------------------|-----------------------------------------------------|
| `NET_BIND_SERVICE`     | Escuchar en puertos < 1024 (80, 443)                |
| `CHOWN`                | Cambiar propietario de archivos                     |
| `DAC_OVERRIDE`         | Ignorar permisos de archivos                        |
| `SYS_ADMIN`            | Operaciones de administración (mount, etc.)          |

> La mayoría de apps web solo necesitan `NET_BIND_SERVICE` (si escuchan en el puerto 80). Si tu app escucha en un puerto > 1024 (como el 5000), no necesitas ninguna capability adicional.

### 3.3 No-new-privileges

Impide que un proceso dentro del contenedor gane privilegios adicionales (por ejemplo, vía `setuid`):

```bash
docker run --security-opt no-new-privileges mi-app-segura
```

### Combinación completa

```bash
docker run -d \
  --name app-segura \
  --read-only \
  --tmpfs /tmp \
  --cap-drop ALL \
  --cap-add NET_BIND_SERVICE \
  --security-opt no-new-privileges \
  -p 5001:5000 \
  mi-app-segura
```

---

## 4. Secretos: variables de entorno vs Docker secrets

### El problema con variables de entorno

Las variables de entorno son la forma más común de pasar credenciales a un contenedor. El problema es que son visibles en varios sitios:

```bash
# Cualquiera con acceso al daemon de Docker puede ver las variables
docker inspect mi-contenedor | grep -A 5 Env

# También aparecen en el proceso (host)
cat /proc/<PID>/environ
```

Esto significa que la contraseña de la base de datos, las API keys y otros secretos quedan expuestos.

### Docker secrets (modo Swarm)

Docker Swarm incluye un sistema de secretos encriptados. Los secretos se almacenan encriptados en el clúster y solo se montan como archivo dentro del contenedor que los necesita:

```bash
# Crear un secreto
echo "mi_contrasena_segura" | docker secret create db_password -

# Usar en Compose (requiere modo Swarm)
```

```yaml
services:
  app:
    image: mi-app-segura
    secrets:
      - db_password

secrets:
  db_password:
    external: true
```

Dentro del contenedor, el secreto está disponible en `/run/secrets/db_password` como un archivo de texto plano, accesible solo por el proceso de la app.

> **Nota:** Docker secrets solo funciona en modo Swarm (lo verás en el [Día 27](../27_Docker_Swarm/readme.md)). Para desarrollo local o despliegues sin Swarm, la alternativa más segura es montar el fichero de secretos como un volumen de solo lectura.

### Alternativa práctica: fichero .env montado como volumen

```yaml
services:
  app:
    image: mi-app-segura
    env_file:
      - .env
    volumes:
      - ./.env:/app/.env:ro   # ro = read-only
```

Lo importante es que el fichero `.env` **nunca** se meta dentro de la imagen (ver siguiente sección).

---

## 5. No meter secretos en la imagen

### Ejemplo MALO: secretos en la imagen

```dockerfile
# MAL: el secreto queda grabado en una capa de la imagen
COPY .env .
```

```dockerfile
# MAL: el ARG queda en docker history
ARG DB_PASSWORD=mi_contrasena
ENV POSTGRES_PASSWORD=$DB_PASSWORD
```

Aunque borres el archivo después con `RUN rm .env`, el secreto sigue presente en la capa anterior de la imagen. Docker almacena cada instrucción como una capa independiente.

### Ejemplo BUENO: secretos fuera de la imagen

```dockerfile
# BIEN: no copiar .env a la imagen
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
# NO hay COPY .env
```

Los secretos se inyectan en tiempo de ejecución con `env_file` en Compose o con `--env-file` en `docker run`.

### Cómo detectar secretos filtrados en capas

```bash
# Inspeccionar todas las capas de una imagen
docker history --no-trunc mi-app-segura
```

Si ves algo como `COPY .env .` o un `ARG` con una contraseña, esa imagen está comprometida. Hay que reconstruirla sin el secreto y no distribuirla.

```text
# Ejemplo de salida sospechosa:
# ARG DB_PASSWORD=secreto123    <-- EXPUESTO
# COPY .env /app/.env           <-- EXPUESTO
```

---

## 6. Escaneo de vulnerabilidades

Escanear imágenes busca vulnerabilidades conocidas (CVEs) en los paquetes del sistema operativo y las dependencias de la app.

### 6.1 Docker Scout

Docker Scout viene integrado con Docker Desktop. No necesita instalación adicional.

```bash
# Vista rápida: resumen de vulnerabilidades
docker scout quickview mi-app-segura
```

```text
# Salida de ejemplo:
# mi-app-segura:latest
#
#   Target     : mi-app-segura:latest
#   digest     : sha256:abc123...
#   Base image : python:3.12-slim
#
#   Vulnerabilities
#   ┌──────────┬──────────┬──────────┬──────────┐
#   │ Critical │   High   │  Medium  │   Low    │
#   ├──────────┼──────────┼──────────┼──────────┤
#   │    0     │    2     │    5     │    12    │
#   └──────────┴──────────┴──────────┴──────────┘
```

```bash
# Detalle completo de CVEs
docker scout cves mi-app-segura
```

### 6.2 Trivy (Aqua Security)

Trivy es una herramienta open-source gratuita. Necesita instalación:

```bash
# macOS
brew install trivy

# Linux (Debian/Ubuntu)
sudo apt-get install -y trivy

# O como contenedor (no necesita instalación)
docker run --rm \
  -v /var/run/docker.sock:/var/run/docker.sock \
  aquasec/trivy image mi-app-segura
```

```bash
# Escaneo básico
trivy image mi-app-segura
```

```text
# Salida de ejemplo:
# mi-app-segura (debian 12.5)
#
# Total: 19 (UNKNOWN: 0, LOW: 12, MEDIUM: 5, HIGH: 2, CRITICAL: 0)
#
# ┌──────────────┬──────────────┬──────────┬────────────────────┐
# │   Library    │ Vulnerability│ Severity │  Installed Version │
# ├──────────────┼──────────────┼──────────┼────────────────────┤
# │ libssl3      │ CVE-2024-XXX │ HIGH     │ 3.0.11-1           │
# │ zlib1g       │ CVE-2023-XXX │ MEDIUM   │ 1:1.2.13           │
# └──────────────┴──────────────┴──────────┴────────────────────┘
```

> **Consejo:** integra el escaneo en tu flujo de CI/CD (lo veremos en el [Día 22 — CI/CD](../22_CICD/readme.md)). Así cada imagen se analiza antes de llegar a producción.

---

## 7. Imágenes oficiales y fijar versiones

### Usar imágenes oficiales

Las imágenes oficiales de Docker Hub (marcadas con el sello "Docker Official Image") reciben parches de seguridad más rápido y siguen buenas prácticas.

```dockerfile
# BIEN: imagen oficial
FROM python:3.12-slim

# MAL: imagen de origen desconocido
FROM random-usuario/python-custom
```

### Fijar versiones

Usar `latest` es peligroso: hoy puede funcionar, pero mañana una actualización puede romper tu app o introducir una vulnerabilidad.

```dockerfile
# BIEN: versión fijada
FROM python:3.12-slim
FROM postgres:16

# MAL: latest puede cambiar sin aviso
FROM python:latest
FROM postgres:latest
```

### Verificar la procedencia

```bash
# Inspeccionar las firmas de una imagen oficial
docker trust inspect --pretty python:3.12-slim
```

---

## 8. Resumen

| Práctica                        | Comando / técnica                                   |
|----------------------------------|-----------------------------------------------------|
| Usuario no-root                  | `RUN useradd ... && USER appuser`                   |
| Filesystem de solo lectura       | `--read-only --tmpfs /tmp`                          |
| Eliminar capabilities            | `--cap-drop ALL --cap-add <necesaria>`              |
| No-new-privileges                | `--security-opt no-new-privileges`                  |
| Secretos fuera de la imagen      | `env_file` en Compose, no `COPY .env`               |
| Escaneo de vulnerabilidades      | `docker scout quickview` / `trivy image`            |
| Imágenes oficiales               | `FROM python:3.12-slim` (no `random/python`)        |
| Fijar versiones                  | `python:3.12-slim` (no `python:latest`)             |

---

**Siguiente:** [Día 20 — Registries](../20_Registries/)
