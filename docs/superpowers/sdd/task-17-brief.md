## Task 17: Día 16 — `16_Optimizacion_Imagenes`

**Files:** `16_Optimizacion_Imagenes/readme.md`, `practica/Dockerfile.optimizado`, `practica/comparativa.md`, `reto.md`.

**readme.md — secciones:** elegir imagen base (`slim` vs `alpine` vs `distroless`, pros y contras); orden de instrucciones para aprovechar la caché (copiar `requirements.txt` antes que el código); combinar `RUN` y limpiar en la misma capa; `.dockerignore`; usuario no-root (adelanto a seguridad); medir con `docker images`/`history`; lista de buenas prácticas.

**practica/:** Dockerfile optimizado de la app + `comparativa.md` de tamaños.

**reto.md:** optimizar el Dockerfile de la app para minimizar tamaño y maximizar caché. Solución incluida.

**Verification:** orden de capas correcto; explicación de caché precisa.

