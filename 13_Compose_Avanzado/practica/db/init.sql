-- Día 13 — Curso de Docker — Script de inicialización de PostgreSQL
-- Parte del readme: ../readme.md
--
-- Este fichero se monta en /docker-entrypoint-initdb.d/ del contenedor postgres:16.
-- Docker lo ejecuta automáticamente la PRIMERA VEZ que el volumen está vacío.
-- Si el volumen ya tiene datos (arranques sucesivos), este script NO se vuelve a ejecutar.
--
-- Esquema coherente con el hilo conductor del curso (Días 10, 12, 13…).

-- Tabla de tareas: el modelo de datos del hilo conductor del curso
CREATE TABLE IF NOT EXISTS tareas (
    id          SERIAL PRIMARY KEY,
    titulo      VARCHAR(200) NOT NULL,
    completada  BOOLEAN      NOT NULL DEFAULT FALSE,
    creada_en   TIMESTAMP    NOT NULL DEFAULT NOW()
);

-- Datos de ejemplo para poder probar el endpoint /tareas desde el primer arranque
INSERT INTO tareas (titulo, completada) VALUES
    ('Instalar Docker',                          TRUE),
    ('Entender las imágenes',                    TRUE),
    ('Crear el primer Dockerfile',               TRUE),
    ('Usar volúmenes',                           TRUE),
    ('Configurar redes',                         TRUE),
    ('Conectar Flask con Postgres',              TRUE),
    ('Añadir healthcheck al Compose',            FALSE),
    ('Configurar restart: unless-stopped',       FALSE),
    ('Usar docker-compose.override.yml',         FALSE);
