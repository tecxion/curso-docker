## Task 25: Día 24 — `24_Desplegar_App`

**Files:** `24_Desplegar_App/readme.md`, `practica/docker-compose.prod.yml`, `practica/.env.prod.example`, `reto.md`.

**readme.md — secciones:** llevar el proyecto al servidor (git clone vs pull de imagen del registry); diferencias dev vs prod (sin bind mounts de código, `restart: always`, variables seguras); `docker compose -f docker-compose.prod.yml up -d`; usar la imagen multi-arch del registry en la Pi; logs y comprobación post-despliegue.

**practica/:** `docker-compose.prod.yml` (usa imagen del registry, restart always, sin override de dev) y `.env.prod.example`.

**reto.md:** desplegar la app en el servidor usando la imagen publicada y comprobar que responde. Solución incluida.

**Verification:** compose de prod coherente (imagen del registry, restart, env); diferencias dev/prod claras.

