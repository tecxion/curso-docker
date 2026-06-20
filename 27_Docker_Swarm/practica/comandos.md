# Día 27 · Práctica — Comandos de Swarm

> Parte del [Día 27 — Docker Swarm](../readme.md)

Referencia rápida de comandos de Docker Swarm, listos para copiar y pegar.

---

## Inicializar y unir nodos

```bash
# Inicializar el Swarm en el primer manager
docker swarm init

# Si la máquina tiene varias IPs, anunciar una concreta
docker swarm init --advertise-addr 192.168.1.50

# Ver el comando/token para añadir un worker
docker swarm join-token worker

# Ver el comando/token para añadir otro manager
docker swarm join-token manager

# (en otra máquina) unirse como worker
docker swarm join --token SWMTKN-1-xxxx... 192.168.1.50:2377

# Salir del Swarm (en un worker)
docker swarm leave

# Disolver el Swarm (en el último manager) — fuerza la salida
docker swarm leave --force
```

---

## Gestión de nodos

```bash
# Listar nodos del clúster (solo desde un manager)
docker node ls

# Detalle de un nodo
docker node inspect nombre-nodo --pretty

# Promover un worker a manager / degradar un manager
docker node promote nombre-nodo
docker node demote nombre-nodo

# Drenar un nodo (sacar sus tareas para mantenimiento)
docker node update --availability drain nombre-nodo
docker node update --availability active nombre-nodo
```

---

## Servicios

```bash
# Crear un servicio con réplicas
docker service create --name web --replicas 3 -p 8080:80 nginx

# Listar servicios
docker service ls

# Ver las tareas (réplicas) y en qué nodo corren
docker service ps web

# Escalar
docker service scale web=5

# Ver logs del servicio (agrega los de todas las réplicas)
docker service logs -f web

# Eliminar
docker service rm web
```

---

## Stacks

```bash
# Desplegar un stack desde un compose con claves deploy:
docker stack deploy -c docker-stack.yml miapp

# Listar servicios del stack
docker stack services miapp

# Ver todas las tareas del stack
docker stack ps miapp

# Eliminar el stack completo
docker stack rm miapp
```

---

## Rolling update y rollback

```bash
# Actualizar la imagen de un servicio (rolling update gradual)
docker service update --image usuario/cursodocker-app:2.0 miapp_app

# Deshacer la última actualización
docker service rollback miapp_app

# Forzar reinicio de todas las réplicas (re-balanceo)
docker service update --force miapp_app
```

---

## Redes overlay

```bash
# Crear una red overlay (multi-host)
docker network create -d overlay mi-red

# Listar redes (las overlay aparecen como "swarm")
docker network ls
```
