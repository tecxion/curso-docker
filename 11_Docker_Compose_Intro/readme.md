# Día 11 — Introducción a Docker Compose

Hasta ahora has levantado contenedores con `docker run` escribiendo flags y opciones directamente en la terminal. Funciona, pero cuando el comando crece —con puertos, variables de entorno, volúmenes y redes— se vuelve difícil de recordar, compartir y repetir. Hoy conoces **Docker Compose**: una forma de describir todo eso en un archivo YAML y levantarlo con un único comando.

---

## Índice

1. [¿Qué problema resuelve Docker Compose?](#1-qué-problema-resuelve-docker-compose)
2. [Anatomía de un `docker-compose.yml`](#2-anatomía-de-un-docker-composeyml)
3. [De `docker run` a Compose: antes y después](#3-de-docker-run-a-compose-antes-y-después)
4. [Comandos esenciales](#4-comandos-esenciales)
5. [Nota sobre la versión de Compose](#5-nota-sobre-la-versión-de-compose)
6. [Resumen](#6-resumen)

---

## 1. ¿Qué problema resuelve Docker Compose?

Imagina que tienes que levantar PostgreSQL con un usuario, una contraseña, un volumen y un puerto mapeado:

```bash
docker run -d \
  --name mi-postgres \
  -e POSTGRES_USER=app_user \
  -e POSTGRES_PASSWORD=secreto123 \
  -e POSTGRES_DB=app_db \
  -v postgres_data:/var/lib/postgresql/data \
  -p 5432:5432 \
  --restart unless-stopped \
  postgres:16
```

Ese comando tiene siete flags. Si te equivocas en uno, tienes que destruir el contenedor y volver a escribirlo. Si tu compañero quiere levantarlo en su máquina, le mandas el comando por Slack esperando que no haya un salto de línea de más. Y si en el futuro añades la app Flask, tienes otro comando igual de largo.

**Docker Compose resuelve los tres problemas:**

1. **Repetibilidad:** todo queda en un archivo versionable que puede vivir en el repositorio junto al código.
2. **Legibilidad:** YAML con indentación es más fácil de leer que una sola línea con backslashes.
3. **Orquestación mínima:** puedes declarar varios servicios (app + base de datos + proxy) y levantarlos todos de un golpe. Compose también crea automáticamente una red para que los servicios se hablen entre sí por nombre.

---

## 2. Anatomía de un `docker-compose.yml`

Un archivo Compose describe **servicios**. Cada servicio es, en esencia, un contenedor. Este es el esqueleto básico:

```yaml
# docker-compose.yml
services:                         # <-- raíz obligatoria; aquí van los contenedores
  nombre-del-servicio:            # <-- identificador del servicio (puedes elegir el nombre)
    image: imagen:etiqueta        # <-- imagen a usar (si no construyes tú)
    build: ./ruta                 # <-- si en vez de imagen usas un Dockerfile local
    ports:                        # <-- lista de mapeos host:contenedor
      - "8080:80"
    environment:                  # <-- variables de entorno
      VARIABLE: valor
    volumes:                      # <-- montajes de volumen
      - nombre_volumen:/ruta/dentro/contenedor
    restart: unless-stopped       # <-- política de reinicio

volumes:                          # <-- si usas named volumes, declara los nombres aquí
  nombre_volumen:
```

### Claves principales

| Clave | Qué hace |
|---|---|
| `services` | Agrupa todos los contenedores del proyecto. Es la raíz del archivo. |
| `image` | Imagen a descargar de un registry (Docker Hub u otro). |
| `build` | Ruta a un directorio con un `Dockerfile`; Compose lo construye por ti. |
| `ports` | Mapea puertos del host al contenedor, igual que `-p` en `docker run`. |
| `environment` | Variables de entorno, igual que `-e`. |
| `volumes` | Monta directorios o named volumes, igual que `-v`. |
| `restart` | Política de reinicio: `no`, `always`, `on-failure`, `unless-stopped`. |

> **`image` vs `build`:** usa `image` cuando la imagen ya existe en un registry. Usa `build` cuando tienes un `Dockerfile` local y quieres que Compose construya la imagen antes de levantar el servicio.

---

## 3. De `docker run` a Compose: antes y después

El equivalente exacto de un `docker run` largo en formato Compose. Lee los dos en paralelo:

```text
ANTES — docker run                    DESPUÉS — docker-compose.yml
──────────────────────────────────    ──────────────────────────────────
docker run -d \                       services:
  --name mi-postgres \                  mi-postgres:
  -e POSTGRES_USER=app_user \             image: postgres:16
  -e POSTGRES_PASSWORD=secreto123 \       environment:
  -e POSTGRES_DB=app_db \                   POSTGRES_USER: app_user
  -v postgres_data:/var/lib/ \              POSTGRES_PASSWORD: secreto123
        postgresql/data \                   POSTGRES_DB: app_db
  -p 5432:5432 \                          volumes:
  --restart unless-stopped \               - postgres_data:/var/lib/postgresql/data
  postgres:16                            ports:
                                           - "5432:5432"
                                         restart: unless-stopped

                                      volumes:
                                        postgres_data:
```

La semántica es idéntica; cambia solo el formato. Cada flag de `docker run` tiene su clave equivalente en el YAML.

---

## 4. Comandos esenciales

Todos estos comandos se ejecutan desde la carpeta donde está el `docker-compose.yml`. El binario es `docker compose` (con espacio), que es el plugin integrado en Docker v2.

### Levantar los servicios

```bash
# Levanta los servicios en primer plano (ves los logs en tiempo real)
docker compose up

# Levanta en segundo plano (detached); el terminal queda libre
docker compose up -d

# Si cambiaste un Dockerfile, añade --build para reconstruir la imagen
docker compose up -d --build
```

### Ver el estado

```bash
# Lista los contenedores del proyecto y su estado
docker compose ps
```

Salida de ejemplo:

```text
NAME                          IMAGE        COMMAND                  SERVICE      CREATED         STATUS         PORTS
11dockercomposeintro-web-1    nginx:alpine "/docker-entrypoint.…"   web          5 seconds ago   Up 4 seconds   0.0.0.0:8080->80/tcp
```

### Ver los logs

```bash
# Muestra los logs de todos los servicios
docker compose logs

# Sigue los logs en tiempo real (como tail -f)
docker compose logs -f

# Solo los logs de un servicio concreto
docker compose logs -f web
```

### Parar y eliminar

```bash
# Para los contenedores y elimina los contenedores y la red creada por Compose
# Los volúmenes con nombre NO se borran (los datos sobreviven)
docker compose down

# Igual que down pero también elimina los volúmenes con nombre
# ¡Cuidado: borra los datos!
docker compose down -v
```

### Construir imágenes

```bash
# Construye (o reconstruye) las imágenes definidas con 'build:'
# sin levantar los contenedores
docker compose build
```

### Referencia rápida

| Comando | Qué hace |
|---|---|
| `docker compose up -d` | Levanta todos los servicios en segundo plano |
| `docker compose down` | Para y elimina los contenedores (no los volúmenes) |
| `docker compose ps` | Muestra el estado de los servicios |
| `docker compose logs -f` | Sigue los logs en tiempo real |
| `docker compose build` | Construye las imágenes sin levantar |

---

## 5. Nota sobre la versión de Compose

En versiones antiguas de Docker Compose (v1, el binario `docker-compose` con guión) era obligatorio declarar la versión del formato al principio del archivo:

```yaml
# ANTIGUO — ya no hace falta
version: "3.9"
services:
  ...
```

Con **Compose v2** (integrado en Docker como `docker compose`) esta línea es **obsoleta**. No hace falta escribirla. Si la pones, Docker la ignora y muestra un aviso. En todos los archivos de este curso verás que no la usamos.

> **Regla práctica:** si lees documentación o ejemplos en internet que empiezan con `version:`, es código de la era v1. El resto del YAML sigue siendo válido en v2, solo quita esa línea.

---

## 6. Resumen

- Docker Compose convierte comandos `docker run` largos en archivos YAML legibles y versionables.
- Un `docker-compose.yml` describe servicios bajo la clave `services`; cada servicio tiene `image`/`build`, `ports`, `environment`, `volumes` y `restart`.
- `docker compose up -d` levanta todo; `docker compose down` lo para y limpia.
- La línea `version:` no se usa en Compose v2.
- Mañana usarás Compose para levantar la app Flask junto a PostgreSQL en una sola declaración.

---

**Práctica:** ve a la carpeta `practica/` y ejecuta el `docker-compose.yml` de ejemplo. Observa cómo el mismo resultado que conseguías con `docker run` ahora se logra con `docker compose up -d`.

[Ir a la práctica](practica/docker-compose.yml) | [Ir al reto](reto.md) | [Día 12 — Compose multicontenedor](../12_Compose_Multicontenedor/)
