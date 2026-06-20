# Día 29 · Reto — Monitoriza tus contenedores

> Parte del [Día 29 — Monitorización](readme.md)

## Enunciado

Vas a levantar el stack de monitorización, conectarlo y ver en Grafana las métricas de tus contenedores **en vivo**.

### Lo que tienes que hacer

1. Levanta el stack de [`practica/docker-compose.monitoring.yml`](practica/docker-compose.monitoring.yml).
2. Comprueba que Prometheus está sano y que sus *targets* aparecen como **UP** en `http://localhost:9090/targets`.
3. Abre Grafana en `http://localhost:3000` y añade Prometheus como *data source* (`http://prometheus:9090`).
4. Importa un dashboard de la comunidad (por ejemplo el **893** o el **1860**).
5. (Opcional) Levanta también la app del curso y observa su consumo de CPU/memoria en el dashboard de cAdvisor.
6. Limpia el stack.

### Pistas

- Espera ~20-30 s tras `up -d` antes de mirar los targets (Prometheus tarda un par de scrapes).
- En Grafana, la URL del data source es `http://prometheus:9090` (nombre del servicio, NO `localhost`).
- En Docker Desktop (Mac/Windows), cAdvisor/node-exporter reportan la VM de Docker, no tu host. En Linux/Pi verás el servidor real.

---

<details>
<summary>Solución</summary>

### 1. Levantar el stack

```bash
docker compose -f practica/docker-compose.monitoring.yml up -d
docker compose -f practica/docker-compose.monitoring.yml ps
```

### 2. Comprobar Prometheus y sus targets

```bash
# Prometheus sano
curl -s localhost:9090/-/healthy
# Prometheus Server is Healthy.

# Estado de los targets (UP/DOWN) vía API
curl -s 'localhost:9090/api/v1/targets' | python3 -c "import sys,json; d=json.load(sys.stdin); [print(t['labels']['job'], t['health']) for t in d['data']['activeTargets']]"
# prometheus     up
# cadvisor       up
# node-exporter  up
```

O en el navegador: `http://localhost:9090/targets`.

### 3. Grafana → data source

- Abre `http://localhost:3000` (admin / la contraseña del compose).
- *Connections → Data sources → Add data source → Prometheus*.
- URL: `http://prometheus:9090` → *Save & test* (debe decir "Successfully queried").

### 4. Importar dashboard

- *Dashboards → New → Import*.
- ID **1860** (Node Exporter Full) o **893** (Docker). *Load*.
- Selecciona el data source Prometheus → *Import*.

### 5. Ver métricas de la app (opcional)

Levanta la app del curso (Día 14) en paralelo y, en el dashboard de cAdvisor (ID **14282**) o el 893, filtra por el nombre del contenedor de la app para ver su CPU y memoria.

### 6. Limpieza

```bash
docker compose -f practica/docker-compose.monitoring.yml down -v
```

</details>

---

[Volver al readme del día](readme.md) | [Día 30 — Proyecto final](../30_Proyecto_Final/)
