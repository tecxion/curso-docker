-- Día 10 — Curso de Docker — Script de inicialización de la base de datos
-- Este archivo se ejecuta automáticamente la primera vez que el contenedor
-- arranca con el volumen vacío (directorio /docker-entrypoint-initdb.d/).
-- Crea la tabla 'tareas' que usará la app Flask a partir del Día 12.

-- Tabla de tareas: modelo de datos simple para la app Flask
CREATE TABLE IF NOT EXISTS tareas (
    id        SERIAL PRIMARY KEY,               -- identificador autoincremental
    titulo    VARCHAR(200) NOT NULL,            -- título breve de la tarea
    completada BOOLEAN NOT NULL DEFAULT FALSE,  -- estado de la tarea
    creada_en TIMESTAMP NOT NULL DEFAULT NOW()  -- fecha/hora de creación
);

-- Datos de ejemplo para verificar que el script se ejecutó correctamente
INSERT INTO tareas (titulo, completada) VALUES
    ('Aprender Docker', TRUE),
    ('Levantar PostgreSQL en un contenedor', TRUE),
    ('Conectar Flask con PostgreSQL', FALSE),
    ('Desplegar en un VPS', FALSE);
