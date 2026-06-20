# Día 20 — Registries: almacenar y distribuir imágenes

Hasta ahora hemos construido imágenes y las hemos usado **localmente**.
Pero en el mundo real necesitas compartirlas: con tu equipo, con un servidor
de produccion, o con tu propia Raspberry Pi en casa.

Para eso existen los **registries** (registros de imágenes).

---

## 1 · ¿Qué es un registry?

Un **registry** es un servidor que almacena y distribuye imágenes Docker.

Piensa en GitHub, pero en vez de código fuente, guarda **imágenes de
contenedores**.

| Concepto   | Analogía con Git          |
|------------|---------------------------|
| Registry   | GitHub / GitLab           |
| Repositorio| Un repo dentro de GitHub  |
| Tag        | Una release o versión     |
| `push`     | `git push`                |
| `pull`     | `git clone` / `git pull`  |

El registry por defecto de Docker es **Docker Hub** (`hub.docker.com`),
pero puedes montar el tuyo propio en tu red local.

---

## 2 · Docker Hub

Docker Hub es el registry **público y gratuito** de Docker.

- Repositorios públicos ilimitados.
- 1 repositorio privado en la cuenta gratuita.
- Imágenes oficiales (`nginx`, `postgres`, `node`...) viven aquí.

### Login

```bash
docker login
```

Te pide usuario y contraseña (o token de acceso).

### Convención de nombres

Las imágenes en Docker Hub siguen este formato:

```
usuario/imagen:tag
```

Ejemplos:

```
miusuario/mi-app:1.0.0
miusuario/mi-app:latest
library/nginx:1.25          # las oficiales usan "library/" (se omite)
```

### Flujo: tag + push + pull

```bash
# 1. Construir la imagen
docker build -t mi-app .

# 2. Etiquetar con tu usuario de Docker Hub
docker tag mi-app miusuario/mi-app:1.0.0

# 3. Subir al registry
docker push miusuario/mi-app:1.0.0

# 4. Descargar desde otro equipo
docker pull miusuario/mi-app:1.0.0
```

---

## 3 · Versionado de imágenes

Usa **semver** (versionado semántico) para etiquetar tus imágenes:

```
mi-app:1.0.0    ← versión exacta (la más segura)
mi-app:1.0      ← última patch de la 1.0
mi-app:1        ← última minor de la 1
mi-app:latest   ← ⚠️  la última que subiste
```

### ¿Por qué `:latest` NO es buena idea en producción?

- `:latest` no significa "la más reciente" automáticamente. Es solo un tag
  que se asigna por defecto si no especificas otro.
- Si haces `docker push mi-app` dos veces con código distinto, ambas
  sobrescriben `:latest`. No sabes cuál tienes.
- En producción, **fija la versión exacta**:

```yaml
# Mal
image: mi-app:latest

# Bien
image: mi-app:1.2.3
```

---

## 4 · Registry privado con `registry:2`

Docker ofrece una imagen oficial llamada `registry:2` que te permite
levantar tu **propio registry** en cualquier máquina.

### ¿Para qué sirve?

- Guardar imágenes en tu **red local** (LAN) sin depender de internet.
- Desplegar en una **Raspberry Pi** o un VPS propio.
- **Privacidad**: tus imágenes no salen de tu red.
- **Velocidad**: pulls y pushes instantáneos en LAN.

### docker-compose.yml

```yaml
# Día 20 — Curso de Docker — Registry privado local
services:
  registry:
    image: registry:2
    ports:
      - "5050:5000"
    volumes:
      - registry-data:/var/lib/registry

volumes:
  registry-data:
```

> Usamos el puerto **5050** en el host porque macOS usa el 5000 para
> AirPlay Receiver. Internamente el registry sigue escuchando en 5000.

```bash
# Levantar el registry
docker compose up -d

# Comprobar que funciona
curl http://localhost:5050/v2/
# Respuesta: {}
```

---

## 5 · Push y pull contra el registry privado

El flujo es igual que con Docker Hub, pero el prefijo cambia de
`usuario/` a `localhost:5050/`:

```bash
# 1. Tienes una imagen local
docker build -t mi-app .

# 2. Etiquetar apuntando al registry privado
docker tag mi-app localhost:5050/mi-app:1.0

# 3. Subir
docker push localhost:5050/mi-app:1.0

# 4. Descargar (desde la misma máquina u otra en la red)
docker pull localhost:5050/mi-app:1.0
```

### Ver las imágenes almacenadas

El registry expone una API REST:

```bash
# Listar repositorios
curl http://localhost:5050/v2/_catalog
# {"repositories":["mi-app"]}

# Listar tags de un repositorio
curl http://localhost:5050/v2/mi-app/tags/list
# {"name":"mi-app","tags":["1.0"]}
```

---

## 6 · Autenticación básica (htpasswd)

Por defecto el registry privado **no tiene autenticación**: cualquiera en
la red puede hacer push y pull. Para protegerlo, usamos **htpasswd**.

### Paso 1 — Generar el archivo de contraseñas

```bash
# Crear directorio para auth
mkdir auth

# Generar usuario y contraseña
docker run --rm --entrypoint htpasswd \
  httpd:2 -Bbn miusuario mipassword > auth/htpasswd
```

### Paso 2 — docker-compose.yml con autenticación

```yaml
services:
  registry:
    image: registry:2
    ports:
      - "5050:5000"
    volumes:
      - registry-data:/var/lib/registry
      - ./auth:/auth
    environment:
      REGISTRY_AUTH: htpasswd
      REGISTRY_AUTH_HTPASSWD_REALM: "Mi Registry Privado"
      REGISTRY_AUTH_HTPASSWD_PATH: /auth/htpasswd

volumes:
  registry-data:
```

### Paso 3 — Login y push

```bash
# Ahora necesitas autenticarte
docker login localhost:5050
# Introduce usuario y contraseña

# Push funciona igual
docker push localhost:5050/mi-app:1.0
```

---

## 7 · ¿Docker Hub o registry privado?

| Criterio               | Docker Hub                     | Registry privado (`registry:2`)      |
|------------------------|--------------------------------|--------------------------------------|
| **Accesibilidad**      | Desde cualquier lugar          | Solo tu red (o VPN)                  |
| **Coste**              | Gratis (repos públicos)        | Gratis (tu hardware)                 |
| **Privacidad**         | Repos públicos por defecto     | Todo privado por defecto             |
| **CI/CD**              | Integración directa            | Requiere configuración               |
| **Velocidad**          | Depende de tu conexión         | Velocidad de LAN                     |
| **Ideal para**         | Open source, compartir         | Raspberry Pi, LAN, proyectos internos|
| **Sin internet**       | No funciona                    | Funciona perfecto                    |

**Recomendación**: usa Docker Hub para proyectos públicos y CI/CD. Usa un
registry privado para tu homelab, Raspberry Pi, o proyectos internos.

---

## 8 · Docker Desktop: pestaña Images

Si usas Docker Desktop, la pestaña **Images** te muestra todas las
imágenes locales de tu máquina.

Desde ahí puedes:

- Ver el tamaño de cada imagen.
- Inspeccionar las capas (layers).
- Hacer **push a Docker Hub** directamente desde la interfaz gráfica.
- Eliminar imágenes que ya no necesitas.

Es una forma visual de gestionar lo mismo que haces con `docker images`
y `docker rmi` en la terminal.

---

## 9 · Resumen

| Comando / Concepto                              | Qué hace                                      |
|--------------------------------------------------|------------------------------------------------|
| `docker login`                                   | Autenticarse en Docker Hub                     |
| `docker tag img usuario/img:tag`                 | Etiquetar imagen para un registry              |
| `docker push usuario/img:tag`                    | Subir imagen al registry                       |
| `docker pull usuario/img:tag`                    | Descargar imagen del registry                  |
| `registry:2`                                     | Imagen oficial para registry privado           |
| `localhost:5050/img:tag`                          | Prefijo para registry privado local            |
| `curl localhost:5050/v2/_catalog`                | Listar repos en el registry privado            |
| `:1.0.0` en vez de `:latest`                     | Fijar versión en producción                    |

---

**Siguiente** -- [Día 21 — Multiarquitectura](../21_Multiarquitectura/)
