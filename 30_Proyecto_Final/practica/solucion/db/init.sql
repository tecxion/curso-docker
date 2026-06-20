-- Día 30 — Curso de Docker — Inicialización de PostgreSQL (solución de referencia)
--
-- Esquema oficial del hilo conductor desde el Día 14 (6 tareas).
-- Se monta en /docker-entrypoint-initdb.d/ y se ejecuta solo la PRIMERA vez,
-- cuando el volumen pgdata está vacío.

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
    ('Desplegar en producción con HTTPS',    TRUE);
