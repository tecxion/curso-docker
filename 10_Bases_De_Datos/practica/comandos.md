# Día 10 · Práctica — Comandos PostgreSQL en Docker

> Parte del [Día 10 — Bases de datos en contenedores](../readme.md)

Secuencia completa para levantar Postgres con volumen y script de inicialización, verificar los datos y demostrar la persistencia.

---

## 1. Levantar Postgres con volumen + init.sql

Ejecuta este comando desde la carpeta `10_Bases_De_Datos/` (donde está `practica/`):

```bash
docker run -d \
  --name pg-curso \
  -e POSTGRES_USER=app_user \
  -e POSTGRES_PASSWORD=secreto123 \
  -e POSTGRES_DB=app_db \
  -v pg_curso_data:/var/lib/postgresql/data \
  -v "$(pwd)/practica/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" \
  -p 5432:5432 \
  postgres:16
```

Espera a que Postgres esté listo (tarda unos segundos):

```bash
# Opción 1: seguir los logs hasta ver "ready to accept connections"
docker logs -f pg-curso

# Opción 2: usar pg_isready (sale automáticamente cuando el servidor está listo)
until docker exec pg-curso pg_isready -U app_user -d app_db; do sleep 1; done
```

---

## 2. Conectarse con psql y verificar los datos

```bash
docker exec -it pg-curso psql -U app_user -d app_db
```

Dentro del prompt de psql:

```sql
-- Ver las tablas disponibles
\dt

-- Ver todas las tareas insertadas por init.sql
SELECT * FROM tareas;

-- Salir de psql
\q
```

Salida esperada del SELECT:

```text
 id |               titulo                | completada |         creada_en
----+-------------------------------------+------------+----------------------------
  1 | Aprender Docker                     | t          | 2026-06-19 10:32:14.512033
  2 | Levantar PostgreSQL en un contenedor| t          | 2026-06-19 10:32:14.512033
  3 | Conectar Flask con PostgreSQL       | f          | 2026-06-19 10:32:14.512033
  4 | Desplegar en un VPS                 | f          | 2026-06-19 10:32:14.512033
(4 rows)
```

> La columna `creada_en` mostrará la **fecha y hora del momento en que se insertaron las filas** (es lo que devuelve `NOW()`), así que en tu máquina verás una fecha distinta a la de este ejemplo.

---

## 3. Demostrar la persistencia

Borra el contenedor (pero **no** el volumen):

```bash
docker rm -f pg-curso
```

Vuelve a crear el contenedor con el **mismo volumen**:

```bash
docker run -d \
  --name pg-curso \
  -e POSTGRES_USER=app_user \
  -e POSTGRES_PASSWORD=secreto123 \
  -e POSTGRES_DB=app_db \
  -v pg_curso_data:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:16
```

> Nota: esta vez **no** montamos `init.sql` porque el volumen ya tiene datos. El script de inicialización no se volvería a ejecutar de todos modos (solo corre cuando el volumen está vacío), pero no es necesario incluirlo.

Espera a que arranque y conéctate de nuevo:

```bash
until docker exec pg-curso pg_isready -U app_user -d app_db; do sleep 1; done
docker exec -it pg-curso psql -U app_user -d app_db -c "SELECT * FROM tareas;"
```

Los datos siguen ahí. El volumen `pg_curso_data` sobrevivió al borrado del contenedor.

---

## 4. Limpieza

```bash
# Borrar el contenedor
docker rm -f pg-curso

# Borrar el volumen (¡esto sí elimina los datos!)
docker volume rm pg_curso_data
```
