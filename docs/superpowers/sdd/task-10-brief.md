## Task 10: Día 09 — `09_Configuracion_Y_Variables`

**Files:** `09_Configuracion_Y_Variables/readme.md`, `practica/.env.example`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** configurar contenedores con `-e` y `--env-file`; archivos `.env` y por qué NO se suben a git; diferencia entre `ENV` (build) y variables de runtime; nociones de secretos (adelanto a Día 19); buenas prácticas (12-factor light).

**practica/:** `.env.example` con variables de la app (DB host, user, password); `comandos.md` mostrando `--env-file`.

**reto.md:** parametrizar la app Flask para leer el puerto desde una variable de entorno vía `.env`. Solución incluida.

**Verification:** `.env` en `.gitignore`; ejemplo de `--env-file` correcto.

