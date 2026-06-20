# Día 10 — Bases de datos en contenedores

Hasta ahora has levantado contenedores de aplicación, gestionado volúmenes (Día 07) y redes (Día 08), y aprendiste a pasar configuración mediante variables de entorno (Día 09). Hoy das un paso decisivo: **levantar PostgreSQL dentro de un contenedor**, conectarte a él, persistir los datos con un volumen y precargarlo con un script de inicialización. Esta base será la que use la app Flask en el Día 12.

---

## Índice

1. [¿Por qué una base de datos en un contenedor?](#1-por-qué-una-base-de-datos-en-un-contenedor)
2. [Levantar PostgreSQL con `docker run`](#2-levantar-postgresql-con-docker-run)
3. [Conectarse con `psql` desde dentro del contenedor](#3-conectarse-con-psql-desde-dentro-del-contenedor)
4. [Persistir los datos con un volumen](#4-persistir-los-datos-con-un-volumen)
5. [Scripts de inicialización](#5-scripts-de-inicialización)
6. [Exponer el puerto para clientes externos](#6-exponer-el-puerto-para-clientes-externos)
7. [Cuándo NO exponer el puerto](#7-cuándo-no-exponer-el-puerto)
8. [Resumen](#8-resumen)

---

## 1. ¿Por qué una base de datos en un contenedor?

En producción se puede discutir si la BD debe ir en un contenedor o en un servicio gestionado (RDS, Cloud SQL…). En desarrollo y en self-hosting (Raspberry Pi / VPS) es habitual tenerla en contenedor porque:

- El entorno es reproducible: cualquier miembro del equipo levanta exactamente la misma versión de Postgres con un comando.
- La migración a otro servidor es simple: llevas el volumen de datos y listo.
- No ensucian el sistema operativo con instalaciones nativas.

---

## 2. Levantar PostgreSQL con `docker run`

La imagen oficial es `postgres:16`. Acepta su configuración mediante variables de entorno, exactamente como aprendiste en el Día 09.

```bash
docker run -d \
  --name mi-postgres \
  -e POSTGRES_USER=app_user \
  -e POSTGRES_PASSWORD=secreto123 \
  -e POSTGRES_DB=app_db \
  postgres:16
```

| Variable           | Qué hace                                                              |
|--------------------|-----------------------------------------------------------------------|
| `POSTGRES_USER`    | Crea un superusuario con ese nombre (por defecto sería `postgres`).   |
| `POSTGRES_PASSWORD`| Contraseña obligatoria para ese usuario.                              |
| `POSTGRES_DB`      | Crea esta base de datos al arrancar (por defecto usa `POSTGRES_USER`).|

> **Nota:** si no indicas `POSTGRES_PASSWORD`, el contenedor falla a propósito con un error claro. Es una medida de seguridad: Postgres no arranca sin contraseña explícita.

Comprueba que está corriendo:

```bash
docker ps
# Deberías ver mi-postgres con estado "Up"

docker logs mi-postgres
# Al final verás: "database system is ready to accept connections"
```

---

## 3. Conectarse con `psql` desde dentro del contenedor

No necesitas tener `psql` instalado en tu máquina. La imagen de Postgres ya lo incluye. Usa `docker exec` para abrir una terminal interactiva dentro del contenedor:

```bash
docker exec -it mi-postgres psql -U app_user -d app_db
```

- `-it` → terminal interactiva (necesario para el cliente `psql`).
- `psql -U app_user -d app_db` → el cliente se conecta como `app_user` a la base `app_db`.

Una vez dentro del prompt `psql`, puedes ejecutar SQL:

```sql
-- Listar todas las tablas
\dt

-- Salir
\q
```

---

## 4. Persistir los datos con un volumen

Por defecto Postgres almacena sus datos en `/var/lib/postgresql/data` dentro del contenedor. Si borras el contenedor, **los datos se pierden**. Para evitarlo, monta un named volume en esa ruta:

```bash
docker run -d \
  --name mi-postgres \
  -e POSTGRES_USER=app_user \
  -e POSTGRES_PASSWORD=secreto123 \
  -e POSTGRES_DB=app_db \
  -v postgres_data:/var/lib/postgresql/data \
  postgres:16
```

`-v postgres_data:/var/lib/postgresql/data` hace que Docker cree (o reutilice) un volumen llamado `postgres_data` y lo monte en la carpeta de datos de Postgres. Aunque destruyas y recreyes el contenedor, el volumen —y todos los datos— sobrevive.

```bash
# Ver los volúmenes existentes
docker volume ls

# Inspeccionar el volumen
docker volume inspect postgres_data
```

> Recuerda el Día 07: los named volumes son la forma recomendada de persistir datos en Docker porque Docker los gestiona de forma independiente al ciclo de vida del contenedor.

---

## 5. Scripts de inicialización

La imagen `postgres:16` tiene un mecanismo muy útil: **cualquier archivo `.sql` o `.sh` que coloques en `/docker-entrypoint-initdb.d/` se ejecuta automáticamente la primera vez que el contenedor arranca con el volumen vacío**.

Esto te permite precargar la base de datos con tablas, datos de prueba o configuración sin necesidad de conectarte manualmente.

```text
/docker-entrypoint-initdb.d/
├── 01_schema.sql    ← crea tablas
└── 02_datos.sql     ← inserta datos iniciales
```

Para usar esta funcionalidad, monta un archivo local en esa carpeta:

```bash
docker run -d \
  --name mi-postgres \
  -e POSTGRES_USER=app_user \
  -e POSTGRES_PASSWORD=secreto123 \
  -e POSTGRES_DB=app_db \
  -v postgres_data:/var/lib/postgresql/data \
  -v "$(pwd)/practica/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" \
  postgres:16
```

- `:ro` al final del bind mount lo hace de solo lectura: el contenedor puede leer el archivo pero no modificarlo.
- Los archivos se ejecutan en **orden alfabético**. Si tienes varios, nómbralos `01_`, `02_`… para controlar el orden.

> **Importante:** los scripts de inicialización **solo se ejecutan la primera vez**, cuando el directorio de datos está vacío. Si el volumen ya contiene datos (porque el contenedor se reinició), los scripts no se vuelven a ejecutar. Esto evita duplicar datos accidentalmente.

---

## 6. Exponer el puerto para clientes externos

Por defecto, Postgres escucha en el puerto `5432` dentro del contenedor, pero ese puerto **no es accesible desde fuera de Docker**. Para conectarte desde tu máquina con una herramienta como DBeaver, TablePlus o pgAdmin, añade `-p`:

```bash
docker run -d \
  --name mi-postgres \
  -e POSTGRES_USER=app_user \
  -e POSTGRES_PASSWORD=secreto123 \
  -e POSTGRES_DB=app_db \
  -v postgres_data:/var/lib/postgresql/data \
  -v "$(pwd)/practica/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" \
  -p 5432:5432 \
  postgres:16
```

Ahora puedes conectarte desde tu cliente favorito con:

```text
Host:     localhost
Puerto:   5432
Usuario:  app_user
Password: secreto123
Base:     app_db
```

---

## 7. Cuándo NO exponer el puerto

Exponer el puerto `5432` tiene sentido en **desarrollo**, pero en producción no es necesario ni recomendable:

- Si la app Flask y Postgres están en la **misma red Docker** (Día 08), la app se conecta directamente al contenedor de Postgres por su nombre de servicio. El puerto no necesita exponerse al host.
- Exponer Postgres al exterior amplía la superficie de ataque: un escaneo de red podría detectarlo.
- En un VPS, lo habitual es no exponer el puerto y acceder mediante SSH tunnel si necesitas administración puntual.

```bash
# Conectarse por SSH tunnel al VPS sin exponer el puerto
ssh -L 5432:localhost:5432 usuario@tu-vps
# Ahora puedes conectarte a localhost:5432 desde tu máquina local
```

> En el Día 08 aprendiste a crear redes Docker. En el Día 12 verás cómo Flask y Postgres se comunican en la misma red sin exponer ningún puerto al exterior.

---

## 8. Resumen

| Concepto                        | Comando / recurso clave                                      |
|---------------------------------|--------------------------------------------------------------|
| Levantar Postgres               | `docker run -e POSTGRES_USER=... -e POSTGRES_PASSWORD=...`  |
| Conectarse con psql             | `docker exec -it <contenedor> psql -U <user> -d <db>`        |
| Persistir datos                 | `-v nombre_volumen:/var/lib/postgresql/data`                 |
| Script de inicialización        | `-v ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro`      |
| Exponer para clientes externos  | `-p 5432:5432`                                               |

Los datos de Postgres viven en el volumen, no en el contenedor. Puedes borrar y recrear el contenedor tantas veces como quieras; mientras uses el mismo volumen, los datos estarán ahí.

---

[Día 11 — Introducción a Docker Compose](../11_Docker_Compose_Intro/)
