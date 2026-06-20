## Task 16: Día 15 — `15_Multistage_Builds`

**Files:** `15_Multistage_Builds/readme.md`, `practica/Dockerfile.singlestage`, `practica/Dockerfile.multistage`, `reto.md`.

**readme.md — secciones:** qué es un multi-stage build; separar etapa de build de la de runtime; ejemplo con dependencias de compilación de Python (`build-essential` solo en build); `COPY --from`; comparar tamaño final single vs multi-stage; cuándo merece la pena.

**practica/:** dos Dockerfiles equivalentes (single y multi-stage) de la app para comparar.

**reto.md:** convertir el Dockerfile de la app del Día 14 a multi-stage y comparar tamaños. Solución incluida.

**Verification:** `COPY --from` correcto; (si hay Docker) la imagen multi-stage es menor.

