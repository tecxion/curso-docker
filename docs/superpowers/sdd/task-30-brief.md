## Task 30: Día 29 — `29_Monitorizacion`

**Files:** `29_Monitorizacion/readme.md`, `practica/docker-compose.monitoring.yml`, `practica/prometheus/prometheus.yml`, `reto.md`.

**readme.md — secciones:** por qué monitorizar; **Prometheus** (recogida de métricas) + **Grafana** (dashboards) + **cAdvisor** (métricas de contenedores) + **node-exporter** (métricas del host); cómo se conectan; configurar `prometheus.yml` con los targets; importar un dashboard en Grafana; alertas (visión general); añadir la monitorización al servidor.

**practica/:** compose con Prometheus + Grafana + cAdvisor + node-exporter; `prometheus.yml` con scrape configs.

**reto.md:** levantar el stack de monitorización y ver las métricas de los contenedores de la app en Grafana. Solución incluida.

**Verification:** YAML válido; `prometheus.yml` con targets correctos; puertos coherentes.

