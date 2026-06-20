# Día 11 — Reto: Convierte el contenedor de PostgreSQL del Día 10 a Compose

> **Antes de empezar:** si todavía tienes corriendo el contenedor de PostgreSQL del Día 10, párelo para que no choque por el puerto `5432`. Compruébalo con `docker ps` y, si hace falta, `docker rm -f mi-postgres`.

## Enunciado

En el [Día 10](../10_Bases_De_Datos/readme.md) levantaste PostgreSQL con este comando:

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

Tu reto es **traducir ese `docker run` a un `docker-compose.yml`** y levantarlo con Compose.

### Pasos

1. Crea una carpeta nueva (p. ej. `reto-postgres/`) y dentro crea el archivo `docker-compose.yml`.
2. Traduce cada flag del comando a su clave equivalente en el YAML.
3. Valida la sintaxis con `docker compose config`.
4. Levanta el servicio con `docker compose up -d`.
5. Comprueba que está en estado `Up` con `docker compose ps`.
6. Conéctate al contenedor y verifica que Postgres responde:
   ```bash
   docker compose exec postgres pg_isready -U app_user -d app_db
   ```
7. Baja los servicios y elimina los volúmenes con `docker compose down -v`.

### Criterio de éxito

- El archivo YAML no tiene la línea `version:`.
- `docker compose config` no muestra errores.
- `docker compose ps` muestra el servicio en estado `Up`.
- `pg_isready` responde con `/var/run/postgresql:5432 - accepting connections`.

---

<details>
<summary>Solución</summary>

### `docker-compose.yml`

```yaml
# Día 11 — Reto — PostgreSQL del Día 10 traducido a Compose
services:

  postgres:                                        # nombre del servicio
    image: postgres:16                             # misma imagen que en docker run
    environment:                                   # equivale a los flags -e
      POSTGRES_USER: app_user
      POSTGRES_PASSWORD: secreto123
      POSTGRES_DB: app_db
    volumes:                                       # equivale a -v
      - postgres_data:/var/lib/postgresql/data
    ports:                                         # equivale a -p
      - "5432:5432"
    restart: unless-stopped                        # equivale a --restart unless-stopped

volumes:                                           # declara el named volume
  postgres_data:
```

### Validar la sintaxis

```bash
docker compose config
```

Salida esperada (Compose imprime el YAML normalizado sin errores):

```text
name: reto-postgres
services:
  postgres:
    environment:
      POSTGRES_DB: app_db
      POSTGRES_PASSWORD: secreto123
      POSTGRES_USER: app_user
    image: postgres:16
    networks:
      default: null
    ports:
      - mode: ingress
        target: 5432
        published: "5432"
        protocol: tcp
    restart: unless-stopped
    volumes:
      - type: volume
        source: postgres_data
        target: /var/lib/postgresql/data
        volume: {}
networks:
  default:
    name: reto-postgres_default
volumes:
  postgres_data:
    name: reto-postgres_postgres_data
```

### Levantar el servicio

```bash
docker compose up -d
```

Salida esperada:

```text
[+] Running 2/2
 ✔ Volume "reto-postgres_postgres_data"  Created
 ✔ Container reto-postgres-postgres-1    Started
```

### Verificar el estado

```bash
docker compose ps
```

Salida esperada:

```text
NAME                         IMAGE         COMMAND                  SERVICE    CREATED          STATUS          PORTS
reto-postgres-postgres-1     postgres:16   "docker-entrypoint.s…"   postgres   10 seconds ago   Up 9 seconds    0.0.0.0:5432->5432/tcp
```

### Comprobar que Postgres acepta conexiones

```bash
docker compose exec postgres pg_isready -U app_user -d app_db
```

Salida esperada:

```text
/var/run/postgresql:5432 - accepting connections
```

### Limpiar todo

```bash
# Para y elimina contenedores, red Y volúmenes (borra los datos)
docker compose down -v
```

Salida esperada:

```text
[+] Running 3/3
 ✔ Container reto-postgres-postgres-1    Removed
 ✔ Volume reto-postgres_postgres_data    Removed
 ✔ Network reto-postgres_default         Removed
```

</details>

---

[Volver al readme del día](readme.md) | [Día 12 — Compose multicontenedor](../12_Compose_Multicontenedor/)
