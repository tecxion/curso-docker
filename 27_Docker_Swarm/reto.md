# Día 27 · Reto — Despliega y escala en Swarm

> Parte del [Día 27 — Docker Swarm](readme.md)

## Enunciado

Vas a convertir tu máquina en un Swarm de un solo nodo, desplegar la app del curso como **stack con réplicas** y escalarla en caliente.

### Lo que tienes que hacer

1. Inicializa un Swarm de un solo nodo en tu máquina.
2. Despliega el stack de la app ([`practica/docker-stack.yml`](practica/docker-stack.yml)) con el nombre `miapp`, con **2 réplicas** de `app`.
3. Comprueba que las 2 réplicas están corriendo (`docker stack ps miapp`).
4. **Escala la app a 4 réplicas** y verifica que Swarm levanta las 2 nuevas.
5. Haz un *rolling update* del servicio `app` (puedes simularlo con `--force`).
6. Limpia: elimina el stack y abandona el Swarm.

> **Nota sobre la imagen.** El stack usa `${IMAGE:-usuario/cursodocker-app:1.0}`. Antes de desplegar, construye y etiqueta la imagen de la app del [Día 14](../14_App_Python_Completa/) o publícala en tu registry (Días 20-21). Para una prueba rápida en local, exporta `IMAGE` apuntando a una imagen que ya tengas construida.

### Pistas

- En Swarm escalas con `docker service scale <stack>_<servicio>=N`. El servicio se llama `miapp_app`.
- `docker stack ps miapp` te muestra cada réplica, su nodo y su estado.
- Recuerda **siempre** cerrar con `docker swarm leave --force` para devolver Docker a su estado normal.

---

<details>
<summary>Solución</summary>

### 1. Inicializar el Swarm

```bash
docker swarm init
```

```text
Swarm initialized: current node (xxxxx) is now a manager.
```

### 2. Construir/etiquetar la imagen y desplegar

```bash
# Construir la imagen de la app del Día 14 y etiquetarla
docker build -t cursodocker-app:1.0 ../14_App_Python_Completa/practica/proyecto/app

# Apuntar la variable IMAGE a esa imagen local y desplegar el stack
export IMAGE=cursodocker-app:1.0
docker stack deploy -c practica/docker-stack.yml miapp
```

```text
Creating network miapp_red-app
Creating service miapp_db
Creating service miapp_app
```

### 3. Comprobar las réplicas

```bash
docker stack services miapp
```

```text
ID         NAME         MODE         REPLICAS   IMAGE                  PORTS
abc123     miapp_app    replicated   2/2        cursodocker-app:1.0    *:8080->5000/tcp
def456     miapp_db     replicated   1/1        postgres:16
```

```bash
docker stack ps miapp
```

Muestra las 2 tareas de `app` (más la de `db`) con estado `Running`.

### 4. Escalar a 4 réplicas

```bash
docker service scale miapp_app=4
docker stack services miapp
```

```text
NAME         MODE         REPLICAS   IMAGE
miapp_app    replicated   4/4        cursodocker-app:1.0
```

Swarm levanta 2 réplicas más automáticamente. Comprueba con `curl localhost:8080/salud` que la routing mesh responde (cualquier réplica atiende).

### 5. Rolling update

```bash
# Si tienes una versión 2.0:
docker service update --image cursodocker-app:2.0 miapp_app

# O simular el rolling restart (re-crea las réplicas de una en una):
docker service update --force miapp_app
```

Con `update_config: parallelism: 1, order: start-first`, Swarm actualiza una réplica cada vez arrancando la nueva antes de matar la vieja → sin downtime.

### 6. Limpieza

```bash
docker stack rm miapp
docker swarm leave --force
docker info --format '{{.Swarm.LocalNodeState}}'   # debe decir: inactive
```

</details>

---

[Volver al readme del día](readme.md) | [Día 28 — Kubernetes](../28_Kubernetes/)
