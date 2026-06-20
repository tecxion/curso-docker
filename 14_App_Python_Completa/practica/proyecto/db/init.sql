-- Día 14 — Curso de Docker — Script de inicialización de PostgreSQL (versión oficial)
-- Parte del readme: ../../readme.md
--
-- Este fichero se monta en /docker-entrypoint-initdb.d/ del contenedor postgres:16.
-- Docker lo ejecuta automáticamente la PRIMERA VEZ que el volumen está vacío.
-- Si el volumen ya tiene datos (arranques sucesivos), este script NO se vuelve a ejecutar.
--
-- A partir del Día 14 estos son los datos OFICIALES del hilo conductor del curso.
-- Los días siguientes reutilizarán exactamente este mismo init.sql sin modificarlo.

-- ──────────────────────────────────────────────────────────────────────────────
-- Tabla de tareas: el modelo de datos del curso desde el Día 10
-- ──────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tareas (
    id          SERIAL      PRIMARY KEY,
    titulo      VARCHAR(200) NOT NULL,
    completada  BOOLEAN      NOT NULL DEFAULT FALSE,
    creada_en   TIMESTAMP    NOT NULL DEFAULT NOW()
);

-- ──────────────────────────────────────────────────────────────────────────────
-- Datos oficiales del curso (6 tareas que reflejan el temario real)
-- completada = TRUE  → tema ya cubierto en el curso
-- completada = FALSE → tema por venir
-- ──────────────────────────────────────────────────────────────────────────────
INSERT INTO tareas (titulo, completada) VALUES
    ('Instalar Docker y Docker Desktop',     TRUE),
    ('Entender imágenes y contenedores',     TRUE),
    ('Escribir el primer Dockerfile',        TRUE),
    ('Conectar Flask con PostgreSQL',        TRUE),
    ('Usar volúmenes y redes en Compose',    TRUE),
    ('Añadir healthchecks al Compose',       FALSE);
