## Task 11: Día 10 — `10_Bases_De_Datos`

**Files:** `10_Bases_De_Datos/readme.md`, `practica/comandos.md`, `practica/init.sql`, `reto.md`.

**readme.md — secciones:** levantar PostgreSQL con `docker run` (variables `POSTGRES_*`); conectarse con `psql` vía `exec`; persistir con volumen; scripts de inicialización (`/docker-entrypoint-initdb.d`); exponer el puerto para clientes externos.

**practica/:** `comandos.md` para levantar Postgres con volumen; `init.sql` que crea una tabla de ejemplo.

**reto.md:** levantar Postgres persistente, crear una tabla, borrar y recrear el contenedor y comprobar que los datos siguen. Solución incluida.

**Verification:** variables de Postgres correctas; (si hay Docker) los datos persisten.

