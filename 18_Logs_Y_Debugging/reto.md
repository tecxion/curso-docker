# Día 18 · Reto — Diagnostica el stack roto

> Parte del [Día 18 — Logs y debugging](readme.md)

## Enunciado

En la carpeta [`practica/roto/`](practica/roto/) hay un stack Flask + PostgreSQL con **3 bugs deliberados**. El stack arranca (`docker compose up -d --build`) pero la app **no funciona**: no responde peticiones y puede quedarse en estado `unhealthy` o reiniciándose.

Tu misión: **usar las herramientas del Día 18** (`docker logs`, `docker inspect`, `docker exec`, `docker ps`) para encontrar los 3 bugs, explicar qué falla en cada caso y corregirlos.

### Cómo trabajar

1. Entra en la carpeta del stack roto:
   ```bash
   cd 18_Logs_Y_Debugging/practica/roto
   ```

2. Copia el `.env` si no existe (ya viene incluido).

3. Levanta el stack:
   ```bash
   docker compose up -d --build
   ```

4. Observa qué pasa:
   ```bash
   docker compose ps
   docker compose logs
   ```

5. Usa las herramientas del día para **diagnosticar cada fallo** antes de tocar el código.

6. Cuando creas haber encontrado los 3 bugs, corrígelos en `docker-compose.yml` y verifica:
   ```bash
   docker compose down -v
   docker compose up -d --build
   # Espera ~30 segundos
   docker compose ps         # ambos deben estar (healthy)
   curl localhost:5001/tareas # debe devolver las 6 tareas
   ```

### Pistas

- Los 3 bugs están **solo** en `docker-compose.yml`. No toques `app.py`, `Dockerfile`, `init.sql` ni `requirements.txt`.
- Un bug es de **red/DNS**, otro de **puertos** y otro de **credenciales**.
- Las herramientas clave para cada uno:
  - Red: `docker logs app` → ¿qué host intenta resolver?
  - Puertos: `docker inspect --format '{{json .NetworkSettings.Ports}}' <app>` → ¿el mapeo es correcto?
  - Credenciales: `docker exec <app> env | grep POSTGRES` y comparar con `docker exec <db> env | grep POSTGRES`

---

<details>
<summary>Solución</summary>

### Los 3 bugs

#### Bug 1 — Hostname incorrecto (`database` en vez de `db`)

**Cómo lo descubres:**

```bash
docker compose logs app
```

```text
[app] BD no disponible (intento 1/10): could not translate host name "database"
      to address: Name or service not known.
      Reintentando en 1.0s...
```

El servicio se llama `db` en el compose, pero la variable `POSTGRES_HOST` dice `database`.

**Fix en `docker-compose.yml`:**

```yaml
# Antes (roto):
    environment:
      POSTGRES_HOST: database

# Después (correcto):
    environment:
      POSTGRES_HOST: db
```

---

#### Bug 2 — Puerto interno incorrecto (`5001:5001` en vez de `5001:5000`)

**Cómo lo descubres:**

Aunque la app arranque, `curl localhost:5001` no responde. El Dockerfile dice `EXPOSE 5000` y la app escucha en el puerto 5000, pero el mapeo del compose dirige el tráfico al puerto 5001 interno (donde no hay nada escuchando).

```bash
docker inspect --format '{{json .NetworkSettings.Ports}}' roto-app-1
```

```text
{"5000/tcp":null,"5001/tcp":[{"HostIp":"0.0.0.0","HostPort":"5001"}]}
```

El host redirige al 5001 interno, pero Flask escucha en 5000.

**Fix en `docker-compose.yml`:**

```yaml
# Antes (roto):
    ports:
      - "5001:5001"

# Después (correcto):
    ports:
      - "5001:5000"
```

---

#### Bug 3 — Password de la BD distinta a la de la app

**Cómo lo descubres:**

Tras corregir los bugs 1 y 2, la app sigue sin poder conectar. Los logs dicen:

```text
[app] BD no disponible (intento 1/10): connection to server at "db" (172.x.x.x),
      port 5432 failed: FATAL:  password authentication failed for user "alumno"
```

Comparas las credenciales:

```bash
docker exec roto-app-1 env | grep POSTGRES_PASSWORD
# POSTGRES_PASSWORD=secreta_app

docker exec roto-db-1 env | grep POSTGRES_PASSWORD
# POSTGRES_PASSWORD=clave_segura_2025
```

El `.env` dice `secreta_app` (la app lo recibe vía `env_file`), pero el compose del servicio `db` tiene hardcodeado `clave_segura_2025`.

**Fix en `docker-compose.yml`:**

```yaml
# Antes (roto):
    environment:
      POSTGRES_PASSWORD: clave_segura_2025

# Después (correcto — usa la variable del .env):
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
```

---

### `docker-compose.yml` corregido completo

```yaml
services:

  db:
    image: postgres:16
    restart: unless-stopped
    environment:
      POSTGRES_USER:     ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}       # ← corregido: usa .env
      POSTGRES_DB:       ${POSTGRES_DB}
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $$POSTGRES_USER -d $$POSTGRES_DB"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 20s

  app:
    build: ./app
    restart: unless-stopped
    ports:
      - "5001:5000"                                 # ← corregido: 5000 interno
    env_file:
      - .env
    environment:
      POSTGRES_HOST: db                             # ← corregido: nombre del servicio
    depends_on:
      db:
        condition: service_healthy
    healthcheck:
      test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:5000/salud')\""]
      interval: 15s
      timeout: 5s
      retries: 3
      start_period: 15s

volumes:
  pgdata:
```

### Verificación tras corregir

```bash
docker compose down -v
docker compose up -d --build
# Espera ~30 segundos para que los healthchecks pasen
docker compose ps
```

```text
NAME           IMAGE           COMMAND                  SERVICE   STATUS                    PORTS
roto-app-1     roto-app        "python app.py"          app       Up 30 seconds (healthy)   0.0.0.0:5001->5000/tcp
roto-db-1      postgres:16     "docker-entrypoint.s…"   db        Up 30 seconds (healthy)   5432/tcp
```

```bash
curl localhost:5001/tareas
```

```text
{"tareas":[...],"total":6}
```

### Limpieza

```bash
docker compose down -v
```

</details>

---

[Volver al readme del día](readme.md) | [Día 19 — Seguridad](../19_Seguridad/)
