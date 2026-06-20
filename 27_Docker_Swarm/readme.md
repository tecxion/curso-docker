# Día 27 — Docker Swarm

Hasta ahora has desplegado la app en **un solo servidor** con `docker compose`. Pero ¿qué pasa si ese servidor se cae? ¿O si necesitas repartir la carga entre varias Raspberry Pi? Aquí entra la **orquestación**: gestionar contenedores a través de varias máquinas, con auto-recuperación, escalado y actualizaciones sin cortes.

Docker Swarm es el orquestador **integrado en Docker** — no hay que instalar nada extra. Es el escalón natural después de Compose y antes de Kubernetes (Día 28).

---

## Índice

1. [¿Qué es la orquestación y por qué?](#1-orquestacion)
2. [Swarm vs Compose](#2-swarm-vs-compose)
3. [Inicializar un Swarm](#3-init)
4. [Nodos manager y worker](#4-nodos)
5. [Servicios y réplicas](#5-servicios)
6. [Desplegar un stack](#6-stack)
7. [Rolling updates](#7-rolling)
8. [Redes overlay](#8-overlay)
9. [¿Swarm o Kubernetes?](#9-swarm-o-k8s)
10. [Resumen](#resumen)

---

## 1. ¿Qué es la orquestación y por qué? <a name="1-orquestacion"></a>

Un **orquestador** gestiona contenedores repartidos en una o varias máquinas y se encarga de:

- **Auto-recuperación**: si un contenedor (o una máquina entera) muere, el orquestador lo vuelve a levantar en otro sitio.
- **Escalado**: ejecutar N copias (réplicas) de un servicio para repartir la carga.
- **Rolling updates**: actualizar la app sin tirarla abajo, contenedor a contenedor.
- **Balanceo de carga**: repartir las peticiones entre las réplicas automáticamente.

Cuando un único `docker compose` en un solo host se te queda corto —porque necesitas alta disponibilidad o más capacidad— pasas a un orquestador.

---

## 2. Swarm vs Compose <a name="2-swarm-vs-compose"></a>

| Aspecto | `docker compose` | Docker Swarm |
|---|---|---|
| Máquinas | Una sola (un host) | Varias (un clúster) o una |
| Instalación | Plugin de Compose | **Integrado en Docker** (nada que instalar) |
| Réplicas | No (1 contenedor por servicio) | Sí (`deploy: replicas: N`) |
| Auto-recuperación | Solo `restart:` en el mismo host | Reprograma en otro nodo si uno cae |
| Rolling updates | No | Sí (`update_config`) |
| Red multi-host | No | Sí (redes **overlay**) |
| Caso típico | Desarrollo, prod sencilla en 1 server | Homelab con varias Pis, prod pequeña/media |

La buena noticia: un stack de Swarm usa **el mismo formato de fichero** que Compose, con una clave extra: `deploy:`.

---

## 3. Inicializar un Swarm <a name="3-init"></a>

En la máquina que será el **manager** (por ejemplo tu Raspberry Pi principal):

```bash
# Inicializa el Swarm en esta máquina (será el primer manager)
docker swarm init

# Si la máquina tiene varias IPs, indica cuál anunciar a los demás nodos
docker swarm init --advertise-addr 192.168.1.50
```

La salida te da el comando exacto para que **los workers se unan**:

```text
Swarm initialized: current node (abc123...) is now a manager.

To add a worker to this swarm, run the following command:

    docker swarm join --token SWMTKN-1-xxxx... 192.168.1.50:2377
```

En cada máquina adicional (worker), pega ese `docker swarm join ...`. Para volver a ver el token cuando lo necesites:

```bash
# Token para añadir workers
docker swarm join-token worker

# Token para añadir más managers
docker swarm join-token manager
```

---

## 4. Nodos manager y worker <a name="4-nodos"></a>

```bash
# Ver todos los nodos del clúster (solo desde un manager)
docker node ls
```

```text
ID                  HOSTNAME    STATUS    AVAILABILITY   MANAGER STATUS
abc123 *            pi-manager  Ready     Active         Leader
def456              pi-worker1  Ready     Active
ghi789              pi-worker2  Ready     Active
```

- **Manager**: ejecuta el *control plane* (el estado del clúster se replica con el algoritmo Raft). Decide dónde corre cada contenedor.
- **Worker**: solo ejecuta las tareas que el manager le asigna.

> **Número de managers:** usa un número **impar** (1 o 3) para que Raft pueda alcanzar quórum. Con 3 managers el clúster sobrevive a la caída de 1. Un manager también puede ejecutar tareas (es lo normal en un homelab pequeño).

Varias Raspberry Pi conectadas a tu red doméstica forman un Swarm perfecto para aprender.

---

## 5. Servicios y réplicas <a name="5-servicios"></a>

En Swarm no lanzas contenedores sueltos (`docker run`), sino **servicios**. Un servicio describe el estado deseado (qué imagen, cuántas réplicas) y Swarm se encarga de mantenerlo.

```bash
# Crear un servicio con 3 réplicas
docker service create --name web --replicas 3 -p 8080:80 nginx

# Listar servicios
docker service ls

# Ver las tareas (réplicas) de un servicio y en qué nodo corren
docker service ps web

# Escalar a 5 réplicas
docker service scale web=5

# Eliminar el servicio
docker service rm web
```

Si una réplica muere, Swarm levanta otra automáticamente para volver al número deseado. Eso es la auto-recuperación.

---

## 6. Desplegar un stack <a name="6-stack"></a>

Igual que Compose levanta varios servicios con un YAML, Swarm despliega un **stack** (varios servicios) con `docker stack deploy`:

```bash
# Desplegar el stack definido en docker-stack.yml con el nombre "miapp"
docker stack deploy -c docker-stack.yml miapp

# Ver los servicios del stack
docker stack services miapp

# Ver todas las tareas del stack y su estado
docker stack ps miapp

# Eliminar el stack completo
docker stack rm miapp
```

La diferencia clave frente a Compose es la clave **`deploy:`**, que **solo** la interpreta `docker stack deploy` (Compose la ignora):

```yaml
services:
  app:
    image: usuario/cursodocker-app:1.0
    deploy:
      replicas: 3                 # 3 copias de la app
      restart_policy:
        condition: on-failure
      update_config:
        parallelism: 1           # actualiza de 1 en 1
        delay: 10s
        order: start-first       # arranca la nueva antes de matar la vieja
```

> **Importante:** en un stack de Swarm, `depends_on` con `condition: service_healthy` **se ignora**. Swarm arranca todos los servicios a la vez y confía en los reintentos de la app (`esperar_bd()`) y en los `restart_policy`. Por eso nuestra app trae su bucle de reconexión desde el Día 12.

---

## 7. Rolling updates <a name="7-rolling"></a>

Un *rolling update* actualiza las réplicas **de forma gradual**, sin tirar el servicio entero. Mientras una réplica se actualiza, las demás siguen sirviendo peticiones → **cero downtime**.

```bash
# Actualizar la imagen de un servicio (rolling update)
docker service update --image usuario/cursodocker-app:2.0 miapp_app

# Volver a la versión anterior si algo falla
docker service rollback miapp_app
```

El comportamiento se controla con `update_config` en el stack:

```yaml
deploy:
  replicas: 4
  update_config:
    parallelism: 1      # ¿cuántas réplicas a la vez? (1 = una a una)
    delay: 10s          # espera entre tandas
    order: start-first  # arranca la nueva ANTES de parar la vieja
    failure_action: rollback   # si una actualización falla, deshaz
```

---

## 8. Redes overlay <a name="8-overlay"></a>

En un solo host, los contenedores se comunican por la red `bridge`. En un clúster de **varias** máquinas necesitas una red que atraviese los nodos: la red **overlay**.

```bash
# Crear una red overlay (multi-host)
docker network create -d overlay mi-red
```

Los servicios conectados a la misma red overlay se encuentran **por nombre de servicio** (DNS interno), aunque corran en máquinas físicas distintas. Es la misma comodidad que ya conoces de Compose, pero a través del clúster.

Cuando despliegas un stack, Swarm crea automáticamente una red overlay para sus servicios.

---

## 9. ¿Swarm o Kubernetes? <a name="9-swarm-o-k8s"></a>

| | Docker Swarm | Kubernetes |
|---|---|---|
| Curva de aprendizaje | Suave (sabes Compose → sabes Swarm) | Empinada |
| Instalación | Integrado en Docker | k3s/minikube/gestionado |
| Ecosistema | Modesto | Enorme (Helm, operators, …) |
| Ideal para | Homelab, pocas Pis, prod pequeña | Empresa, escala grande, estándar de industria |

Para unas pocas Raspberry Pi en casa, **Swarm suele ser más que suficiente** y muchísimo más sencillo. Kubernetes (Día 28) es lo que te encontrarás en entornos profesionales: más potente, pero también mucho más complejo.

---

## Resumen <a name="resumen"></a>

| Concepto | Comando / clave |
|---|---|
| Crear clúster | `docker swarm init` |
| Añadir nodo | `docker swarm join --token …` |
| Ver nodos | `docker node ls` |
| Crear servicio | `docker service create --replicas N …` |
| Escalar | `docker service scale servicio=N` |
| Desplegar stack | `docker stack deploy -c docker-stack.yml nombre` |
| Rolling update | `docker service update --image …` / `update_config` |
| Red multi-host | `docker network create -d overlay` |

Hoy has dado el salto de "un servidor" a "un clúster". La práctica de hoy despliega la app del curso como stack con réplicas.

---

**Siguiente:** [Día 28 — Kubernetes (primer contacto)](../28_Kubernetes/)
