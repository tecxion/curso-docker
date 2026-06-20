# Task 12 Report — Día 11: Introducción a Docker Compose

## Archivos creados / modificados

| Archivo | Acción |
|---|---|
| `11_Docker_Compose_Intro/readme.md` | Reescrito (sustituye placeholder) |
| `11_Docker_Compose_Intro/practica/docker-compose.yml` | Creado (carpeta practica/ creada) |
| `11_Docker_Compose_Intro/reto.md` | Creado |

---

## Comandos ejecutados y salida real

### 1. Validación YAML de la práctica

```bash
cd 11_Docker_Compose_Intro/practica
docker compose config
```

Salida:
```text
name: practica
services:
  web:
    image: nginx:alpine
    networks:
      default: null
    ports:
      - mode: ingress
        target: 80
        published: "8080"
        protocol: tcp
    restart: unless-stopped
networks:
  default:
    name: practica_default
```

Sin errores. YAML válido.

### 2. Up, ps, curl, down de la práctica

```bash
docker compose up -d
```

Salida:
```text
Image nginx:alpine Pulling
Image nginx:alpine Pulled
Network practica_default Creating
Network practica_default Created
Container practica-web-1 Creating
Container practica-web-1 Created
Container practica-web-1 Starting
Container practica-web-1 Started
```

```bash
docker compose ps
```

Salida:
```text
NAME             IMAGE          COMMAND                  SERVICE   CREATED         STATUS         PORTS
practica-web-1   nginx:alpine   "/docker-entrypoint.…"   web       2 seconds ago   Up 2 seconds   0.0.0.0:8080->80/tcp, [::]:8080->80/tcp
```

```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8080
```

Salida: `200` — nginx responde correctamente.

```bash
docker compose down
```

Salida:
```text
Container practica-web-1 Stopping
Container practica-web-1 Stopped
Container practica-web-1 Removing
Container practica-web-1 Removed
Network practica_default Removing
Network practica_default Removed
```

### 3. Validación del reto (compose de PostgreSQL)

Compose del reto guardado en `/tmp/reto-postgres/docker-compose.yml`.

```bash
cd /tmp/reto-postgres
docker compose config
```

Salida (extracto):
```text
name: reto-postgres
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: app_db
      POSTGRES_PASSWORD: secreto123
      POSTGRES_USER: app_user
    ...
volumes:
  postgres_data:
    name: reto-postgres_postgres_data
```

Sin errores.

```bash
docker compose up -d
docker compose ps
```

Salida de ps:
```text
NAME                       IMAGE         COMMAND                  SERVICE    CREATED         STATUS         PORTS
reto-postgres-postgres-1   postgres:16   "docker-entrypoint.s…"   postgres   5 seconds ago   Up 4 seconds   0.0.0.0:5432->5432/tcp, [::]:5432->5432/tcp
```

```bash
docker compose exec -T postgres pg_isready -U app_user -d app_db
```

Salida: `/var/run/postgresql:5432 - accepting connections`

### 4. Limpieza total

```bash
docker compose down -v   # en /tmp/reto-postgres
```

Salida:
```text
Container reto-postgres-postgres-1 Stopped
Container reto-postgres-postgres-1 Removed
Volume reto-postgres_postgres_data Removed
Network reto-postgres_default Removed
```

Carpeta temporal eliminada con `rm -rf /tmp/reto-postgres`.

---

## Verificación

- `docker compose config` pasa sin errores en ambos composes.
- Nginx respondió HTTP 200 en localhost:8080.
- PostgreSQL respondió "accepting connections" via `pg_isready`.
- Todo limpio: sin contenedores ni volúmenes de prueba colgando.

---

## Concerns / notas

Ninguno. El reto usa postgres:16 en el mismo puerto 5432 que el Día 10, lo cual puede colisionar si el alumno tiene el contenedor del Día 10 corriendo. Se podría advertir en el reto, pero el brief no lo requiere y el enunciado asume entorno limpio.

---

## Docker version utilizada

- Docker Engine: 29.5.3
- Compose: v5.1.4
