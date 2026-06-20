## Task 14: Día 13 — `13_Compose_Avanzado`

**Files:** `13_Compose_Avanzado/readme.md`, `practica/docker-compose.yml`, `practica/docker-compose.override.yml`, `reto.md`.

**readme.md — secciones:** `healthcheck`; `restart` policies; `depends_on` con `condition: service_healthy`; perfiles (`profiles`); ficheros override (base + override para dev); escalado con `--scale`; `env_file`.

**practica/:** compose con healthcheck en db y `depends_on` condicional; override para desarrollo.

**reto.md:** añadir un healthcheck a la app Flask (endpoint `/salud`) y hacer que la db espere a estar healthy. Solución incluida.

**Verification:** sintaxis de healthcheck/condition correcta; YAML válido.

