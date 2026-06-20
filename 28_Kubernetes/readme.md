# Día 28 — Kubernetes (primer contacto)

Ayer viste **Docker Swarm**. Hoy te asomas a **Kubernetes** (a menudo abreviado **k8s**), el orquestador estándar de la industria. Es mucho más potente que Swarm… y también mucho más complejo.

Sé honesto contigo mismo: para unas pocas Raspberry Pi en casa, **Swarm probablemente te sobra**. Pero Kubernetes es lo que vas a encontrar en casi cualquier empresa, así que merece la pena un **primer contacto**. Hoy no nos haremos expertos: montaremos un clúster local, entenderemos los conceptos clave y desplegaremos la app del curso. Helm, operators y demás quedan fuera de alcance.

---

## Índice

1. [¿Qué es Kubernetes y por qué?](#1-que-es)
2. [Conceptos clave](#2-conceptos)
3. [Un clúster local](#3-cluster)
4. [kubectl básico](#4-kubectl)
5. [Desplegar la app con manifiestos](#5-manifiestos)
6. [Exponer la app](#6-exponer)
7. [Esto es solo el principio](#7-mas-alla)
8. [Resumen](#resumen)

---

## 1. ¿Qué es Kubernetes y por qué? <a name="1-que-es"></a>

Kubernetes es un sistema para **automatizar el despliegue, escalado y gestión** de aplicaciones en contenedores a través de un clúster de máquinas. Nació en Google y hoy es un proyecto de la CNCF y un estándar de facto.

| | Docker Swarm | Kubernetes |
|---|---|---|
| Potencia | Suficiente para lo común | Enorme (autoscaling, rollouts, etc.) |
| Complejidad | Baja | Alta |
| Configuración | `deploy:` en un compose | Manifiestos YAML por cada objeto |
| Ecosistema | Modesto | Gigante (Helm, operators, CRDs…) |
| Dónde se usa | Homelab, prod pequeña | Empresa, escala grande |

> Este día es un **primer contacto**. El objetivo es que entiendas el vocabulario y veas la app del curso corriendo en k8s, no dominar Kubernetes.

---

## 2. Conceptos clave <a name="2-conceptos"></a>

- **Pod**: la unidad más pequeña. Envuelve uno o más contenedores que comparten red y almacenamiento. Normalmente, un contenedor por pod.
- **Deployment**: gestiona un conjunto de pods idénticos. Mantiene N réplicas, las recrea si mueren (auto-recuperación) y orquesta actualizaciones graduales.
- **ReplicaSet**: lo crea el Deployment por debajo; garantiza el número de réplicas. No sueles tocarlo a mano.
- **Service**: un punto de red **estable** delante de un grupo de pods (los pods van y vienen, sus IPs cambian; el Service no). Tipos: `ClusterIP` (solo dentro del clúster), `NodePort` (expone un puerto en cada nodo), `LoadBalancer` (balanceador externo, en la nube).
- **Namespace**: separa recursos en grupos lógicos (p. ej. `dev` vs `prod`).
- **ConfigMap** y **Secret**: configuración y credenciales separadas del código. El Secret es para datos sensibles (contraseñas).
- **PersistentVolume (PV)** y **PersistentVolumeClaim (PVC)**: almacenamiento que sobrevive a los pods. El pod "reclama" espacio con un PVC y Kubernetes lo asocia a un PV real.

```text
        ┌──────────────────────────────────────────┐
        │              Deployment (app)             │
        │   mantiene 2 réplicas, auto-recuperación  │
        │                    │                       │
        │                    ▼                       │
        │              ReplicaSet                    │
        │            ┌───────┴───────┐               │
        │            ▼               ▼               │
        │         Pod (app)       Pod (app)          │
        └────────────┬───────────────┬──────────────┘
                     │               │
                     ▼               ▼
              ┌──────────────────────────────┐
              │     Service (NodePort)        │  ← IP/puerto estable
              │  reparte tráfico entre pods   │
              └──────────────────────────────┘
                            ▲
                            │  acceso desde fuera: IP-del-nodo:30080
```

---

## 3. Un clúster local <a name="3-cluster"></a>

Para practicar necesitas un clúster. Opciones:

- **k3s** — Kubernetes ligero, ideal para **Raspberry Pi** y servidores pequeños. Una sola línea:
  ```bash
  curl -sfL https://get.k3s.io | sh -
  # kubectl ya queda configurado; comprueba con: sudo k3s kubectl get nodes
  ```
- **minikube** — un clúster de un nodo dentro de una VM/contenedor, perfecto para aprender en tu portátil:
  ```bash
  minikube start
  ```
- **Kubernetes de Docker Desktop** — actívalo en *Settings → Kubernetes → Enable Kubernetes*. Cómodo si ya usas Docker Desktop.
- **kind** — Kubernetes dentro de contenedores Docker (muy usado en CI).

> **Recomendación del curso:** **k3s** en la Raspberry Pi (es lo que usarías de verdad en self-hosting), y minikube o Docker Desktop para trastear en el portátil.

---

## 4. kubectl básico <a name="4-kubectl"></a>

`kubectl` es la herramienta de línea de comandos para hablar con el clúster. Lee su configuración de `~/.kube/config`.

```bash
# Aplicar (crear/actualizar) los objetos de un manifiesto
kubectl apply -f deployment.yaml
kubectl apply -f k8s/            # aplica todos los YAML de una carpeta

# Listar objetos
kubectl get pods
kubectl get deployments
kubectl get services
kubectl get all                  # un vistazo general

# Detalle de un objeto (eventos, estado, por qué falla…)
kubectl describe pod nombre-pod

# Logs de un pod
kubectl logs nombre-pod
kubectl logs -f deployment/app   # seguir en tiempo real

# Entrar a un pod
kubectl exec -it nombre-pod -- sh

# Borrar
kubectl delete -f deployment.yaml
```

> **Validar sin clúster:** `kubectl apply --dry-run=client -f fichero.yaml` comprueba que el manifiesto es correcto **sin** aplicarlo. Muy útil para revisar antes de desplegar.

---

## 5. Desplegar la app con manifiestos <a name="5-manifiestos"></a>

La app del curso se traduce a tres ficheros en [`practica/k8s/`](practica/k8s/):

- **`postgres.yaml`** — un `Secret` (la contraseña), un `PersistentVolumeClaim` (datos), un `Deployment` de `postgres:16` y un `Service` llamado `postgres`.
- **`deployment.yaml`** — el `Deployment` de la app Flask (2 réplicas), que lee la contraseña del Secret y encuentra la BD por el nombre de Service `postgres`.
- **`service.yaml`** — un `Service` de tipo `NodePort` que expone la app fuera del clúster.

La pieza clave: igual que en Compose la app encontraba a la BD por el nombre de servicio `db`, en Kubernetes la encuentra por el **nombre del Service** (`postgres`). Kubernetes provee DNS interno:

```yaml
env:
  - name: POSTGRES_HOST
    value: postgres          # ← el nombre del Service de la BD
```

Aplícalos en orden (primero la BD):

```bash
kubectl apply -f practica/k8s/postgres.yaml
kubectl apply -f practica/k8s/deployment.yaml
kubectl apply -f practica/k8s/service.yaml

kubectl get pods    # espera a que estén "Running"
```

---

## 6. Exponer la app <a name="6-exponer"></a>

El `Service` de la app es de tipo **NodePort**: abre el puerto `30080` en cada nodo del clúster y enruta al puerto `5000` de los pods.

```bash
# Ver el NodePort asignado
kubectl get service app

# Acceder (sustituye por la IP del nodo; en minikube usa "minikube ip")
curl http://IP-DEL-NODO:30080/salud
```

En **k3s** también puedes usar su **Ingress** integrado (Traefik) para servir con dominio y rutas, igual que hiciste en el Día 25 — pero eso ya es un paso más allá del primer contacto.

---

## 7. Esto es solo el principio <a name="7-mas-alla"></a>

Lo que queda por descubrir (fuera del alcance de hoy):

- **Helm** — el "gestor de paquetes" de Kubernetes: instala stacks complejos con un comando.
- **Ingress controllers** — enrutado HTTP/HTTPS avanzado con dominios y TLS.
- **StatefulSets** — para bases de datos y aplicaciones con estado (mejor que un Deployment para Postgres en serio).
- **Autoscaling (HPA)** — añadir/quitar pods según la carga.
- **Operators / CRDs** — extender Kubernetes con lógica propia.

Con lo de hoy ya entiendes el vocabulario y has visto la app corriendo. Es una base sólida para seguir.

---

## Resumen <a name="resumen"></a>

| Concepto de Kubernetes | Equivalente aproximado en Compose/Swarm |
|---|---|
| Pod | Un contenedor en ejecución |
| Deployment | `deploy: replicas` de un servicio |
| Service (ClusterIP) | DNS interno por nombre de servicio |
| Service (NodePort) | `ports:` publicado al host |
| ConfigMap / Secret | `environment:` / `.env` / secrets |
| PersistentVolumeClaim | Un volumen con nombre |
| `kubectl apply -f` | `docker stack deploy` / `docker compose up` |

Hoy has dado tu primer paso en Kubernetes con la app del curso. La práctica monta los tres manifiestos en un clúster local.

---

**Siguiente:** [Día 29 — Monitorización](../29_Monitorizacion/)
