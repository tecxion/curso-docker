-- Día 17 — Curso de Docker — Script de inicialización de PostgreSQL
-- Parte del readme: ../../readme.md
--
-- Este fichero se monta en /docker-entrypoint-initdb.d/ del contenedor postgres:16.
-- Docker lo ejecuta automáticamente la PRIMERA VEZ que el volumen está vacío.
-- Si el volumen ya tiene datos (arranques sucesivos), este script NO se vuelve a ejecutar.
--
-- Datos oficiales del hilo conductor del curso (copiados del Día 14).

-- ──────────────────────────────────────────────────────────────────────────────
-- Tabla de tareas
-- ──────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tareas (
    id          SERIAL       PRIMARY KEY,
    titulo      VARCHAR(200) NOT NULL,
    completada  BOOLEAN      NOT NULL DEFAULT FALSE,
    creada_en   TIMESTAMP    NOT NULL DEFAULT NOW()
);

-- ──────────────────────────────────────────────────────────────────────────────
-- Datos del curso (6 tareas)
-- completada = TRUE  → tema ya cubierto
-- completada = FALSE → tema por venir
-- ──────────────────────────────────────────────────────────────────────────────
INSERT INTO tareas (titulo, completada) VALUES
    ('Instalar Docker y Docker Desktop',     TRUE),
    ('Entender imágenes y contenedores',     TRUE),
    ('Escribir el primer Dockerfile',        TRUE),
    ('Conectar Flask con PostgreSQL',        TRUE),
    ('Usar volúmenes y redes en Compose',    TRUE),
    ('Añadir healthchecks al Compose',       TRUE);
