-- Día 27 — Curso de Docker — Script de inicialización de PostgreSQL para el stack de Swarm
-- Parte del readme: ../../readme.md
--
-- En Swarm este fichero NO se monta como bind mount (sería local a un solo nodo),
-- sino que se inyecta con la clave `configs:` del stack (ver docker-stack.yml).
-- Docker lo copia al contenedor en /docker-entrypoint-initdb.d/ y postgres lo
-- ejecuta la PRIMERA vez que el volumen está vacío. Es el mismo esquema oficial
-- del curso desde el Día 14 (6 tareas).

CREATE TABLE IF NOT EXISTS tareas (
    id          SERIAL      PRIMARY KEY,
    titulo      VARCHAR(200) NOT NULL,
    completada  BOOLEAN      NOT NULL DEFAULT FALSE,
    creada_en   TIMESTAMP    NOT NULL DEFAULT NOW()
);

INSERT INTO tareas (titulo, completada) VALUES
    ('Instalar Docker y Docker Desktop',     TRUE),
    ('Entender imágenes y contenedores',     TRUE),
    ('Escribir el primer Dockerfile',        TRUE),
    ('Conectar Flask con PostgreSQL',        TRUE),
    ('Usar volúmenes y redes en Compose',    TRUE),
    ('Añadir healthchecks al Compose',       FALSE);
