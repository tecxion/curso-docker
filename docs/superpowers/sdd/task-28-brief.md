## Task 28: Día 27 — `27_Docker_Swarm`

**Files:** `27_Docker_Swarm/readme.md`, `practica/docker-stack.yml`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** qué es la orquestación y por qué; Swarm vs Compose; `docker swarm init`/`join`; nodos manager/worker (varias Pis o nodos); servicios y réplicas (`docker service`); `docker stack deploy` con un compose; rolling updates; redes overlay; cuándo Swarm es suficiente frente a Kubernetes.

**practica/:** `docker-stack.yml` (el stack de la app con `deploy: replicas`); `comandos.md` con init/deploy/scale.

**reto.md:** desplegar la app como stack en Swarm con 2 réplicas y escalarla. Solución incluida.

**Verification:** sintaxis `deploy`/stack correcta; flujo swarm coherente.

