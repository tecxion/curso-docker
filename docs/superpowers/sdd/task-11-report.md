# Task 11 Report — Día 10: Bases de datos en contenedores

## Archivos creados / editados

| Archivo | Acción |
|---|---|
| `10_Bases_De_Datos/readme.md` | Reescrito (sustituye el placeholder) |
| `10_Bases_De_Datos/practica/init.sql` | Creado |
| `10_Bases_De_Datos/practica/comandos.md` | Creado |
| `10_Bases_De_Datos/reto.md` | Creado |

---

## Verificación Docker ejecutada

### 1. Levantar postgres:16 con volumen + init.sql

```bash
docker run -d \
  --name pg-verificacion \
  -e POSTGRES_USER=app_user \
  -e POSTGRES_PASSWORD=secreto123 \
  -e POSTGRES_DB=app_db \
  -v pg_verif_data:/var/lib/postgresql/data \
  -v "/Users/kikomontero/Documents/curso docker/10_Bases_De_Datos/practica/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" \
  -p 5432:5432 \
  postgres:16
```

Resultado: contenedor `7c829478c343` arrancado. `pg_isready` respondió en el intento 1 (ya había imagen cacheada).

### 2. SELECT real tras init.sql

```bash
docker exec pg-verificacion psql -U app_user -d app_db -c "SELECT * FROM tareas;"
```

Salida real:

```
 id |                titulo                | completada |         creada_en          
----+--------------------------------------+------------+----------------------------
  1 | Aprender Docker                      | t          | 2026-06-19 08:25:53.095987
  2 | Levantar PostgreSQL en un contenedor | t          | 2026-06-19 08:25:53.095987
  3 | Conectar Flask con PostgreSQL        | f          | 2026-06-19 08:25:53.095987
  4 | Desplegar en un VPS                  | f          | 2026-06-19 08:25:53.095987
(4 rows)
```

### 3. Prueba de persistencia

```bash
docker rm -f pg-verificacion
# → pg-verificacion (borrado)

docker volume ls | grep pg_verif_data
# → local     pg_verif_data   (volumen sigue vivo)

docker run -d \
  --name pg-verificacion \
  -e POSTGRES_USER=app_user \
  -e POSTGRES_PASSWORD=secreto123 \
  -e POSTGRES_DB=app_db \
  -v pg_verif_data:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:16
# → 0a8b3b1c5d24... (nuevo contenedor, mismo volumen)

docker exec pg-verificacion psql -U app_user -d app_db -c "SELECT * FROM tareas;"
```

Salida real (datos intactos, timestamps idénticos al INSERT original):

```
 id |                titulo                | completada |         creada_en          
----+--------------------------------------+------------+----------------------------
  1 | Aprender Docker                      | t          | 2026-06-19 08:25:53.095987
  2 | Levantar PostgreSQL en un contenedor | t          | 2026-06-19 08:25:53.095987
  3 | Conectar Flask con PostgreSQL        | f          | 2026-06-19 08:25:53.095987
  4 | Desplegar en un VPS                  | f          | 2026-06-19 08:25:53.095987
(4 rows)
```

Los timestamps coinciden exactamente con la primera inserción: el init.sql NO se volvió a ejecutar (comportamiento correcto).

### 4. Limpieza

```bash
docker rm -f pg-verificacion && docker volume rm pg_verif_data
# → pg-verificacion / pg_verif_data eliminados
```

---

## Concerns / notas

- Ninguno. El init.sql funcionó en la primera arrancada y no se repitió en la segunda (volumen no vacío), que es el comportamiento esperado y documentado.
- Se usó `postgres:16` coherentemente con el reto del Día 08 y el contexto del Día 12 (Flask).
- El puerto 5432 se expone en la práctica/verificación (desarrollo). El readme documenta cuándo no hacerlo (producción / redes internas Docker).
