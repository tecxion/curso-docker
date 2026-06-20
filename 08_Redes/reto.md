# Día 08 — Reto: conectar un cliente a PostgreSQL por nombre de servicio

## Objetivo

Demostrar que dos contenedores en la misma red personalizada pueden comunicarse **por nombre de servicio**, sin conocer IPs, usando el DNS interno de Docker. El escenario es el que verás en el Día 12: una base de datos PostgreSQL y un cliente que la contacta por nombre.

---

## Requisitos

- Crear una red personalizada llamada `dia08_reto`.
- Arrancar un contenedor PostgreSQL con:
  - Nombre: `db`
  - Variable de entorno `POSTGRES_PASSWORD=secreto`
  - Conectado a `dia08_reto`
  - **Sin publicar puertos al host** (solo acceso interno)
- Desde otro contenedor en la misma red, verificar que el servidor PostgreSQL responde **usando el nombre `db`** como hostname (no su IP).
- Limpiar todo al terminar.

---

## Enunciado

1. Crea la red `dia08_reto`.
2. Arranca el contenedor `db` (imagen `postgres:16`) con la contraseña configurada y en la red `dia08_reto`.
3. Espera unos segundos a que PostgreSQL termine de arrancar.
4. Desde un contenedor cliente (imagen `postgres:16` también sirve, ya que incluye las herramientas de cliente), ejecuta `pg_isready -h db` para verificar que el servidor está listo y responde por nombre.
5. Opcionalmente, abre `psql` y ejecuta `\l` para listar las bases de datos.
6. Limpia: borra los contenedores y la red.

> **Pistas:**
> - `pg_isready -h <host>` comprueba si PostgreSQL acepta conexiones. Código de salida 0 = servidor listo.
> - `psql -h <host> -U postgres` abre el cliente interactivo. La contraseña es la que pusiste en `POSTGRES_PASSWORD`.
> - PostgreSQL tarda unos 2-3 segundos en arrancar. Si `pg_isready` devuelve "no response", espera un poco más.

---

<details>
<summary>Solución</summary>

### Paso 1: crear la red

```bash
docker network create dia08_reto
```

### Paso 2: arrancar PostgreSQL

```bash
# postgres:16: imagen oficial de PostgreSQL versión 16
# --name db: este nombre será el hostname DNS dentro de la red
# --network dia08_reto: red personalizada con DNS interno
# -e POSTGRES_PASSWORD=secreto: contraseña del superusuario postgres
# -d: modo detached (en segundo plano)
# No hay -p: el puerto 5432 NO está expuesto al host
docker run -d \
  --name db \
  --network dia08_reto \
  -e POSTGRES_PASSWORD=secreto \
  postgres:16
```

Verifica que está corriendo:

```bash
docker ps
```

```text
CONTAINER ID   IMAGE         COMMAND                  CREATED        STATUS        NAMES
aabbccdd1122   postgres:16   "docker-entrypoint.s…"   3 seconds ago  Up 2 seconds  db
```

### Paso 3: esperar a que PostgreSQL arranque

PostgreSQL necesita unos segundos para inicializar. Puedes comprobarlo con `pg_isready` en un bucle, o simplemente esperar 3 segundos:

```bash
# Desde un contenedor cliente en la misma red
# --rm: se borra automáticamente al salir
# --network dia08_reto: misma red que "db" → puede resolver el nombre
# postgres:16: incluye las herramientas de cliente (psql, pg_isready, etc.)
# pg_isready -h db: comprueba si el servidor "db" acepta conexiones
docker run --rm --network dia08_reto postgres:16 pg_isready -h db
```

Salida cuando el servidor ya está listo:

```text
db:5432 - accepting connections
```

Si ves `db:5432 - no response`, espera 2-3 segundos y repite el comando. PostgreSQL aún está inicializando.

El punto clave: usamos `db` como hostname. Docker lo resuelve a la IP interna del contenedor automáticamente.

### Paso 4 (opcional): conectarse con psql

```bash
# -it: modo interactivo (necesario para psql)
# PGPASSWORD: variable de entorno para que psql no pida la contraseña
# psql -h db -U postgres: conectarse al servidor "db" con el usuario postgres
docker run --rm -it \
  --network dia08_reto \
  -e PGPASSWORD=secreto \
  postgres:16 \
  psql -h db -U postgres
```

Dentro del cliente, listar las bases de datos:

```text
postgres=# \l
                                                  List of databases
   Name    |  Owner   | Encoding | Locale Provider |  Collate   |   Ctype    | ICU Locale | ICU Rules |   Access privileges
-----------+----------+----------+-----------------+------------+------------+------------+-----------+-----------------------
 postgres  | postgres | UTF8     | libc            | en_US.utf8 | en_US.utf8 |            |           |
 template0 | postgres | UTF8     | libc            | en_US.utf8 | en_US.utf8 |            |           | =c/postgres          +
           |          |          |                 |            |            |            |           | postgres=CTc/postgres
 template1 | postgres | UTF8     | libc            | en_US.utf8 | en_US.utf8 |            |           | =c/postgres          +
           |          |          |                 |            |            |            |           | postgres=CTc/postgres
(3 rows)
```

Salir de psql:

```text
postgres=# \q
```

### Paso 5: limpieza

```bash
# Borrar el contenedor de la base de datos
docker rm -f db

# Borrar la red
docker network rm dia08_reto
```

Verificar que todo está limpio:

```bash
docker ps -a
docker network ls
```

### ¿Por qué importa esto?

En el Día 12, cuando configures Docker Compose, la app Flask usará exactamente este mecanismo. En el fichero `docker-compose.yml` habrá un servicio llamado `db` (o `postgres`) y Flask se conectará con una cadena de conexión como:

```text
postgresql://postgres:secreto@db:5432/mi_base_de_datos
```

El nombre `db` es el nombre del servicio en Compose, y Docker Compose crea automáticamente una red personalizada para que funcione el DNS interno. Hoy ya has visto cómo funciona por debajo.

</details>

---

[Volver al readme del día](readme.md) | [Día 09 — Configuración y variables de entorno](../09_Configuracion_Y_Variables/)
