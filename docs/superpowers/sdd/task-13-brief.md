## Task 13: Día 12 — `12_Compose_Multicontenedor`

**Files:** `12_Compose_Multicontenedor/readme.md`, `practica/docker-compose.yml`, `practica/app/` (app Flask que conecta a Postgres), `practica/app/Dockerfile`, `practica/app/requirements.txt`, `practica/.env.example`, `reto.md`.

**readme.md — secciones:** definir varios servicios (app + db); `depends_on`; redes implícitas de Compose y conexión por nombre de servicio; volúmenes para la db; variables vía `.env`; **el proyecto pasa a multi-contenedor: Flask hablando con Postgres**.

**practica/:** compose con servicios `app` (build) y `db` (postgres); app Flask que hace una query simple a Postgres; `.env.example`.

**reto.md:** añadir un endpoint que cuente filas de una tabla en Postgres. Solución incluida.

**Verification:** la app referencia `db` por nombre de servicio; YAML válido; (si hay Docker) `compose up` y `curl` responde con datos de la db.

