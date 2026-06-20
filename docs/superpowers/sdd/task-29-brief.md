## Task 29: Día 28 — `28_Kubernetes`

**Files:** `28_Kubernetes/readme.md`, `practica/k8s/deployment.yaml`, `practica/k8s/service.yaml`, `practica/k8s/postgres.yaml`, `reto.md`.

**readme.md — secciones:** qué es Kubernetes y por qué (frente a Swarm); conceptos: pod, deployment, service, namespace, configmap/secret, persistent volume; cluster local: **k3s (ideal para Raspberry Pi)** o minikube; `kubectl` básico (`apply`, `get`, `describe`, `logs`); desplegar la app + Postgres con manifiestos; exponer con un Service; este es solo el primer contacto (fuera de alcance: Helm/operators).

**practica/k8s/:** manifiestos `deployment.yaml`, `service.yaml`, `postgres.yaml` de la app.

**reto.md:** desplegar la app en k3s/minikube y acceder a ella. Solución incluida.

**Verification:** YAML de Kubernetes válido (apiVersion/kind/spec correctos); referencias entre Service y Deployment coherentes.

