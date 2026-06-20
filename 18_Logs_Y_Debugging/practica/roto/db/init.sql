-- Dia 18 -- Curso de Docker -- Datos iniciales (stack roto)

CREATE TABLE IF NOT EXISTS tareas (
    id          SERIAL       PRIMARY KEY,
    titulo      VARCHAR(200) NOT NULL,
    completada  BOOLEAN      NOT NULL DEFAULT FALSE,
    creada_en   TIMESTAMP    NOT NULL DEFAULT NOW()
);

INSERT INTO tareas (titulo, completada) VALUES
    ('Instalar Docker y Docker Desktop',     TRUE),
    ('Entender imagenes y contenedores',     TRUE),
    ('Escribir el primer Dockerfile',        TRUE),
    ('Conectar Flask con PostgreSQL',        TRUE),
    ('Usar volumenes y redes en Compose',    TRUE),
    ('Diagnosticar contenedores con logs',   FALSE);
