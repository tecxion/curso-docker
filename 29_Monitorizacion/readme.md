# Día 29 — Monitorización

Tu app está desplegada, con HTTPS y backups. Pero… ¿cómo sabes si va bien? ¿Cuánta CPU consume? ¿Se está llenando el disco de la Raspberry Pi? ¿Hay un contenedor con una fuga de memoria?

En el [Día 18](../18_Logs_Y_Debugging/) viste `docker stats` para mirar el consumo **en un instante**. Hoy montas la versión profesional: un sistema que **recoge, guarda y grafica** métricas a lo largo del tiempo, para que veas tendencias y detectes problemas antes que tus usuarios.

> **"No puedes arreglar lo que no puedes ver."**

---

## Índice

1. [¿Por qué monitorizar?](#1-por-que)
2. [El stack: Prometheus + Grafana + cAdvisor + node-exporter](#2-stack)
3. [Cómo se conectan](#3-conexion)
4. [Configurar prometheus.yml](#4-prometheus-yml)
5. [El docker-compose de monitorización](#5-compose)
6. [Importar un dashboard en Grafana](#6-grafana)
7. [Alertas (visión general)](#7-alertas)
8. [Añadir la monitorización al servidor](#8-servidor)
9. [Resumen](#resumen)

---

## 1. ¿Por qué monitorizar? <a name="1-por-que"></a>

- **Salud del sistema**: saber si el servidor y los contenedores están sanos.
- **Detección temprana**: ver que la memoria sube sin parar *antes* de que el servicio caiga.
- **Capacidad**: ¿necesitas más RAM? ¿el disco aguanta? Los datos lo dicen.
- **Diagnóstico**: cuando algo va lento, las gráficas te señalan el cuello de botella.

---

## 2. El stack: Prometheus + Grafana + cAdvisor + node-exporter <a name="2-stack"></a>

Es la combinación clásica de monitorización con contenedores. Cada pieza tiene un trabajo:

| Componente | Qué hace |
|---|---|
| **Prometheus** | Base de datos de series temporales. Va "raspando" (*scrape*) métricas de sus *targets* cada X segundos y las guarda. |
| **Grafana** | Paneles y gráficas. Consulta a Prometheus y lo pinta bonito. |
| **cAdvisor** | Expone métricas **por contenedor** (CPU, memoria, red). Es de Google. |
| **node-exporter** | Expone métricas **del host** (CPU, disco, RAM, carga del sistema). |

- **Prometheus** = el que recoge y almacena.
- **Grafana** = el que visualiza.
- **cAdvisor** y **node-exporter** = los que *exponen* las métricas para que Prometheus las raspe.

---

## 3. Cómo se conectan <a name="3-conexion"></a>

```text
   ┌──────────────┐     ┌────────────────┐
   │  cAdvisor    │     │  node-exporter │
   │ (contenedores)│    │     (host)     │
   └──────┬───────┘     └────────┬───────┘
          │  expone /metrics      │  expone /metrics
          └───────────┬───────────┘
                      ▼  (scrape cada 15s)
              ┌────────────────┐
              │   Prometheus   │  guarda las series temporales
              └────────┬───────┘
                       ▲  (consultas PromQL)
                       │
              ┌────────┴───────┐
              │    Grafana     │  dashboards y gráficas
              └────────────────┘
```

- Prometheus **raspa** a cAdvisor, a node-exporter (y a sí mismo).
- Grafana **consulta** a Prometheus como *data source*.
- Todo corre en la misma red de Docker, así que se encuentran por nombre de servicio.

---

## 4. Configurar prometheus.yml <a name="4-prometheus-yml"></a>

Prometheus necesita saber **a quién** raspar y **cada cuánto**. Eso va en `prometheus.yml`:

```yaml
global:
  scrape_interval: 15s        # con qué frecuencia recoge métricas

scrape_configs:
  - job_name: 'prometheus'    # Prometheus se monitoriza a sí mismo
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'cadvisor'      # métricas de contenedores
    static_configs:
      - targets: ['cadvisor:8080']

  - job_name: 'node-exporter' # métricas del host
    static_configs:
      - targets: ['node-exporter:9100']
```

Los *targets* se indican por **nombre de servicio:puerto** (DNS interno de Docker), igual que la app encontraba a `db`.

---

## 5. El docker-compose de monitorización <a name="5-compose"></a>

El fichero [`practica/docker-compose.monitoring.yml`](practica/docker-compose.monitoring.yml) levanta las cuatro piezas:

| Servicio | Puerto | Para qué |
|---|---|---|
| `prometheus` | 9090 | UI de Prometheus y API de consultas |
| `grafana` | 3000 | UI de dashboards |
| `cadvisor` | 8080 | métricas de contenedores |
| `node-exporter` | 9100 | métricas del host |

```bash
# Levantar el stack de monitorización
docker compose -f practica/docker-compose.monitoring.yml up -d

# Comprobar
docker compose -f practica/docker-compose.monitoring.yml ps
```

- Prometheus monta su `prometheus.yml` y guarda datos en un volumen.
- Grafana guarda sus dashboards y configuración en otro volumen, y arranca con una contraseña de admin que defines por variable de entorno.

> **Nota sobre Docker Desktop (Mac/Windows):** `cadvisor` y `node-exporter` están pensados para un host **Linux** (leen `/proc`, `/sys`, `/var/lib/docker`). En Docker Desktop verás métricas de la **VM interna** de Docker, no de tu macOS. En tu Raspberry Pi o VPS (Linux nativo) funcionan al 100 %.

---

## 6. Importar un dashboard en Grafana <a name="6-grafana"></a>

1. Abre Grafana en `http://localhost:3000` (usuario `admin`, la contraseña que pusiste).
2. **Añade Prometheus como data source**: *Connections → Data sources → Add data source → Prometheus*. URL: `http://prometheus:9090` (nombre del servicio en la red de Docker). *Save & test*.
3. **Importa un dashboard de la comunidad** por su ID: *Dashboards → New → Import*. IDs útiles:
   - **893** — Docker and system monitoring
   - **1860** — Node Exporter Full (métricas del host)
   - **14282** — cAdvisor (métricas de contenedores)
4. Selecciona el data source Prometheus y… ya tienes gráficas en vivo de CPU, memoria, red por contenedor.

---

## 7. Alertas (visión general) <a name="7-alertas"></a>

Monitorizar es útil; que te **avise** cuando algo se rompe lo es más. Dos caminos:

- **Alertmanager** (de Prometheus): defines reglas (p. ej. "CPU > 90 % durante 5 min" o "disco > 85 %") y manda notificaciones por email, Telegram, Slack…
- **Alertas de Grafana**: defines umbrales directamente sobre los paneles, con una UI más visual.

Es un mundo en sí mismo; aquí basta con que sepas que existe y que el patrón es: *métrica → umbral → notificación*.

---

## 8. Añadir la monitorización al servidor <a name="8-servidor"></a>

En tu Raspberry Pi o VPS, este stack corre **junto a** la app. Dos avisos prácticos:

- **Recursos**: en una Pi pequeña, Prometheus + Grafana consumen RAM y disco. Vigila que te quede margen; ajusta la retención de datos de Prometheus si hace falta.
- **Seguridad**: **no expongas** Prometheus (9090) ni node-exporter a internet. Grafana sí puede publicarse, pero ponlo **detrás de Traefik con HTTPS** (como hiciste en el [Día 25](../25_Dominio_Y_HTTPS/)) y con una contraseña fuerte.

---

## Resumen <a name="resumen"></a>

| Pieza | Rol | Puerto |
|---|---|---|
| Prometheus | recoge y almacena métricas | 9090 |
| Grafana | dashboards y visualización | 3000 |
| cAdvisor | métricas de contenedores | 8080 |
| node-exporter | métricas del host | 9100 |

Flujo: *cAdvisor/node-exporter exponen → Prometheus raspa → Grafana grafica*. Es la evolución natural del `docker stats` del [Día 18](../18_Logs_Y_Debugging/).

---

**Siguiente:** [Día 30 — Proyecto final](../30_Proyecto_Final/)
