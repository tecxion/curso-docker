# Día 10 — Reto: Persistencia de datos en PostgreSQL

## Enunciado

Vas a demostrar que los datos en PostgreSQL sobreviven al ciclo de vida del contenedor.

### Pasos

1. Levanta un contenedor `postgres:16` llamado `pg-reto` con las siguientes características:
   - Usuario: `reto_user`
   - Contraseña: `reto_pass`
   - Base de datos: `reto_db`
   - Named volume: `pg_reto_data` montado en `/var/lib/postgresql/data`
   - Puerto expuesto: `5433:5432` (usamos 5433 para no colisionar con el 5432 si lo tienes ocupado)

2. Conéctate con `psql` y crea una tabla llamada `visitas` con estas columnas:
   - `id` (entero, autoincremental, clave primaria)
   - `pagina` (texto, no nulo)
   - `visitas` (entero, no nulo, valor por defecto 0)

3. Inserta al menos tres filas de ejemplo.

4. Haz un `SELECT * FROM visitas;` y confirma que los datos están ahí.

5. **Borra el contenedor** con `docker rm -f pg-reto`.

6. **Recrea el contenedor** con el mismo nombre, las mismas variables de entorno y el **mismo volumen** `pg_reto_data`.

7. Conéctate de nuevo y comprueba que la tabla `visitas` y los datos siguen existiendo.

8. Limpia: borra el contenedor y el volumen.

---

## Pista

El truco está en el volumen. Los datos no viven en el contenedor, viven en `pg_reto_data`. El contenedor es efímero; el volumen, no.

---

<details>
<summary>Solución</summary>

### Paso 1 — Levantar el contenedor

```bash
docker run -d \
  --name pg-reto \
  -e POSTGRES_USER=reto_user \
  -e POSTGRES_PASSWORD=reto_pass \
  -e POSTGRES_DB=reto_db \
  -v pg_reto_data:/var/lib/postgresql/data \
  -p 5433:5432 \
  postgres:16
```

Esperar a que esté listo:

```bash
until docker exec pg-reto pg_isready -U reto_user -d reto_db; do sleep 1; done
```

### Paso 2 y 3 — Crear tabla e insertar datos

```bash
docker exec -it pg-reto psql -U reto_user -d reto_db
```

Dentro de psql:

```sql
CREATE TABLE visitas (
    id      SERIAL PRIMARY KEY,
    pagina  TEXT NOT NULL,
    visitas INTEGER NOT NULL DEFAULT 0
);

INSERT INTO visitas (pagina, visitas) VALUES
    ('/', 142),
    ('/tareas', 87),
    ('/acerca', 23);
```

### Paso 4 — Verificar

```sql
SELECT * FROM visitas;
```

```text
 id |  pagina  | visitas
----+----------+---------
  1 | /        |     142
  2 | /tareas  |      87
  3 | /acerca  |      23
(3 rows)
```

```sql
\q
```

### Paso 5 — Borrar el contenedor

```bash
docker rm -f pg-reto
```

Verifica que el contenedor ya no existe pero el volumen sí:

```bash
docker ps -a | grep pg-reto        # no debe aparecer
docker volume ls | grep pg_reto    # debe aparecer pg_reto_data
```

### Paso 6 — Recrear el contenedor con el mismo volumen

```bash
docker run -d \
  --name pg-reto \
  -e POSTGRES_USER=reto_user \
  -e POSTGRES_PASSWORD=reto_pass \
  -e POSTGRES_DB=reto_db \
  -v pg_reto_data:/var/lib/postgresql/data \
  -p 5433:5432 \
  postgres:16
```

```bash
until docker exec pg-reto pg_isready -U reto_user -d reto_db; do sleep 1; done
```

### Paso 7 — Comprobar que los datos siguen

```bash
docker exec pg-reto psql -U reto_user -d reto_db -c "SELECT * FROM visitas;"
```

```text
 id |  pagina  | visitas
----+----------+---------
  1 | /        |     142
  2 | /tareas  |      87
  3 | /acerca  |      23
(3 rows)
```

Los datos están intactos. El volumen `pg_reto_data` conservó todo aunque el contenedor fue destruido.

### Paso 8 — Limpieza

```bash
docker rm -f pg-reto
docker volume rm pg_reto_data
```

</details>

---

[Volver al readme del día](readme.md) | [Día 11 — Introducción a Docker Compose](../11_Docker_Compose_Intro/)
