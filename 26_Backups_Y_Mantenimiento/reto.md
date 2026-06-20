# Día 26 · Reto — Backup, borra y restaura

> Parte del [Día 26 — Backups y mantenimiento](readme.md)

## El reto

Un backup que nunca has restaurado no es un backup: es una esperanza. Hoy lo
pones a prueba de verdad. Vas a **romper** la base de datos a propósito y
recuperarla desde la copia.

Con el stack del [Día 14](../14_App_Python_Completa/) en marcha (`postgres:16`,
usuario `alumno`, base `cursodocker`, tabla `tareas` con 6 filas):

1. Haz un backup con `pg_dump` de la base de datos (la tabla `tareas`).
2. Provoca un desastre: borra todas las filas de `tareas` (o tira la tabla
   entera con `DROP TABLE`).
3. Restaura desde el backup con `psql` y **verifica** que las **6 tareas**
   vuelven a estar (`SELECT count(*) FROM tareas;` → `6`).

> El objetivo no es solo "que funcione", sino **comprobar el número antes y
> después**: 6 → 0 → 6. Ese ciclo es lo que demuestra que tu backup sirve.

---

<details>
<summary>Solución</summary>

Partimos del proyecto del Día 14 arrancado con `docker compose up -d`. El
contenedor de la BD se llama `practica-db-1` (compruébalo con `docker ps`); con
Compose lo referimos por el nombre del servicio, `db`.

```bash
# 0. Punto de partida: confirmamos que hay 6 tareas
docker compose exec db psql -U alumno cursodocker -c "SELECT count(*) FROM tareas;"
#  count
# -------
#      6
# (1 fila)

# 1. BACKUP con pg_dump (se guarda en el host como backup.sql)
docker compose exec db pg_dump -U alumno cursodocker > backup.sql
ls -lh backup.sql              # debe existir y pesar > 0

# 2. DESASTRE: borramos todas las filas de la tabla
docker compose exec db psql -U alumno cursodocker -c "DELETE FROM tareas;"
docker compose exec db psql -U alumno cursodocker -c "SELECT count(*) FROM tareas;"
#  count
# -------
#      0
# (1 fila)
#   ↑ datos perdidos. (Si en vez de DELETE hiciste DROP TABLE tareas;, la
#     restauración del paso 3 también recrea la tabla, porque el dump incluye
#     el CREATE TABLE.)

# 3. RESTAURAR desde el backup. Ojo al -T: imprescindible al canalizar (<).
docker compose exec -T db psql -U alumno cursodocker < backup.sql

# 4. VERIFICAR: las 6 tareas están de vuelta
docker compose exec db psql -U alumno cursodocker -c "SELECT count(*) FROM tareas;"
#  count
# -------
#      6
# (1 fila)
```

### Resultado esperado

El recuento de filas debe seguir la secuencia **6 → 0 → 6**. Y al listar el
contenido, deben reaparecer las 6 tareas oficiales del curso:

```bash
docker compose exec db psql -U alumno cursodocker -c "SELECT id, titulo, completada FROM tareas ORDER BY id;"
```

```text
 id |               titulo                | completada
----+-------------------------------------+------------
  1 | Instalar Docker y Docker Desktop    | t
  2 | Entender imágenes y contenedores    | t
  3 | Escribir el primer Dockerfile       | t
  4 | Conectar Flask con PostgreSQL       | t
  5 | Usar volúmenes y redes en Compose   | t
  6 | Añadir healthchecks al Compose      | f
(6 filas)
```

> Si tras restaurar ves **12** filas en vez de 6, restauraste un dump con
> `INSERT` sobre una tabla que aún tenía datos (duplicaste). Para una
> restauración limpia, vacía la tabla antes (paso 2) o usa
> `pg_dump --clean cursodocker` para que el dump incluya los `DROP` previos.

### Extra: probar `backup.sh` de una vez

Adapta `CONTENEDOR_DB` en [`practica/backup.sh`](practica/backup.sh) al nombre
real (`docker ps`) y lánzalo:

```bash
chmod +x practica/backup.sh
./practica/backup.sh
```

Verás el resumen y un fichero `cursodocker_FECHA.sql.gz` comprimido en tu
directorio de backups, con la rotación de copias antiguas ya hecha.

</details>

---

[Volver al readme del día](readme.md) | [Día 27 — Docker Swarm](../27_Docker_Swarm/)
