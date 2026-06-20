## Task 23: Día 22 — `22_CICD`

**Files:** `22_CICD/readme.md`, `practica/.github/workflows/docker.yml`, `reto.md`.

**readme.md — secciones:** qué es CI/CD; GitHub Actions básico (triggers, jobs, steps); secretos del repo (`DOCKERHUB_TOKEN`); workflow que hace login, build (multi-arch con buildx) y push al hacer push a `main`; añadir un paso de test; etiquetar imágenes por commit/tag; cómo encaja con el despliegue.

**practica/.github/workflows/docker.yml:** workflow completo build+push (usando `docker/build-push-action`).

**reto.md:** añadir al workflow un job que ejecute los tests de la app antes del push. Solución incluida.

**Verification:** YAML del workflow válido; usa acciones reales y secretos correctamente.

