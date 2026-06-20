# Día 18 · Práctica — Recetas de diagnóstico

> Parte del [Día 18 — Logs y debugging](../readme.md)

Referencia rápida con comandos listos para copiar y pegar.
Cada sección cubre un escenario de diagnóstico distinto.

---

## Flujo general de diagnóstico

Cuando algo falla, sigue siempre estos cuatro pasos en orden:

```bash
# 1. Ver qué estado tiene el contenedor
docker ps -a

# 2. Leer qué dice el proceso
docker logs <contenedor>

# 3. Revisar la configuración interna
docker inspect <contenedor>

# 4. Entrar y confirmar desde dentro
docker exec -it <contenedor> sh
```

```text
Paso    Comando              Pregunta que responde
----    -------              ---------------------
1       docker ps -a         ¿Está corriendo? ¿Se reinicia? ¿Código de salida?
2       docker logs <c>      ¿Qué imprimió antes de caer?
3       docker inspect <c>   ¿Variables de entorno, red, volúmenes, restart policy?
4       docker exec -it <c>  ¿Puedo reproducir el problema desde dentro?
```

---

## Logs

### docker logs (contenedor individual)

```bash
# Todos los logs
docker logs mi-contenedor

# Seguir en tiempo real (Ctrl+C para salir)
docker logs -f mi-contenedor

# Últimas N líneas
docker logs --tail 50 mi-contenedor

# Últimas N líneas + seguir
docker logs --tail 20 -f mi-contenedor

# Desde hace X minutos/horas (relativo)
docker logs --since 10m mi-contenedor
docker logs --since 1h mi-contenedor

# Con timestamps
docker logs -t mi-contenedor

# Solo stderr (errores)
docker logs mi-contenedor 2>&1 1>/dev/null
```

### docker compose logs (todo el stack)

```bash
# Logs de todos los servicios
docker compose logs

# Seguir en tiempo real
docker compose logs -f

# Solo un servicio concreto
docker compose logs -f app
docker compose logs -f db

# Ultimas 30 lineas de cada servicio
docker compose logs --tail 30

# Combinar: seguir solo la app, ultimas 10 lineas
docker compose logs --tail 10 -f app
```

---

## Inspección

### Estado del contenedor

```bash
# Estado actual (running, exited, restarting…)
docker inspect --format '{{.State.Status}}' mi-contenedor

# Código de salida (útil cuando ha fallado)
docker inspect --format '{{.State.ExitCode}}' mi-contenedor

# Estado completo en una línea
docker inspect --format '{{.State.Status}} -- ExitCode {{.State.ExitCode}} -- Error: {{.State.Error}}' mi-contenedor
```

### Red

```bash
# IP del contenedor en la red por defecto
docker inspect --format '{{.NetworkSettings.IPAddress}}' mi-contenedor

# IP en cualquier red (bridge, red de Compose…)
docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' mi-contenedor

# Puertos expuestos y su mapeo al host
docker inspect --format '{{json .NetworkSettings.Ports}}' mi-contenedor
```

### Variables de entorno

```bash
docker inspect --format '{{range .Config.Env}}{{println .}}{{end}}' mi-contenedor
```

### Volumenes y montajes

```bash
docker inspect --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{"\n"}}{{end}}' mi-contenedor
```

### Restart policy

```bash
docker inspect --format '{{.HostConfig.RestartPolicy.Name}}' mi-contenedor
```

### Imagen base

```bash
docker inspect --format '{{.Config.Image}}' mi-contenedor
```

---

## Recursos

```bash
# Consumo en tiempo real de todos los contenedores corriendo (Ctrl+C para salir)
docker stats

# Consumo de un contenedor concreto
docker stats mi-contenedor

# Una sola captura (sin actualización continua, útil para scripts)
docker stats --no-stream

# Formato personalizado
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}"
```

---

## Depuración dentro del contenedor

### Entrar al contenedor

```bash
# Shell interactiva (bash si existe, sh siempre disponible)
docker exec -it mi-contenedor bash
docker exec -it mi-contenedor sh
```

### Recetas de diagnóstico rápido

```bash
# Ver variables de entorno (ordenadas)
docker exec mi-contenedor env | sort

# Probar resolución DNS del servicio 'db'
docker exec mi-contenedor ping -c 2 db
docker exec mi-contenedor nslookup db

# Probar conectividad al puerto de Postgres
docker exec mi-contenedor nc -zv db 5432

# Listar archivos de la app
docker exec mi-contenedor ls -la /app

# Ver procesos corriendo dentro
docker exec mi-contenedor ps aux

# Ver /etc/hosts (resolución interna de Docker)
docker exec mi-contenedor cat /etc/hosts
```

### Instalar herramientas temporalmente

Las imágenes `slim` no incluyen curl, ping ni netcat.
Puedes instalarlos para la sesión de diagnóstico (no modifica la imagen):

```bash
# En imágenes Debian/Ubuntu (python:3.12-slim, postgres, nginx…)
docker exec -it mi-contenedor bash
apt-get update && apt-get install -y curl iputils-ping netcat-openbsd dnsutils
# dnsutils incluye nslookup y dig

# En imágenes Alpine
docker exec -it mi-contenedor sh
apk add --no-cache curl bind-tools
```

---

## Problemas frecuentes — diagnóstico rápido

| Síntoma | Comandos de diagnóstico | Causa probable |
|---------|------------------------|----------------|
| `Exited (1)` inmediato | `docker logs <c>` | Error en el código o configuración |
| `Exited (137)` | `docker stats --no-stream` antes de la caída | OOM: el contenedor superó el límite de memoria |
| `Exited (127)` | `docker inspect --format '{{.Config.Cmd}}' <c>` | Comando no encontrado en la imagen (CMD incorrecto) |
| `Restarting` en bucle | `docker logs --tail 50 <c>` y `docker inspect --format '{{.State.ExitCode}}' <c>` | El proceso falla y `restart: always` lo relanza |
| Puerto ya en uso | `lsof -i :<puerto>` o `docker ps --format "table {{.Names}}\t{{.Ports}}"` | Otro proceso o contenedor ocupa el puerto |
| `could not resolve host` | `docker exec <c> ping -c 2 db` y comprobar redes con `docker inspect` | Nombre de host mal escrito o contenedores en redes distintas |
| App no conecta a BD | `docker exec <app> env \| grep POSTGRES` y `docker exec <app> nc -zv db 5432` | Credenciales incorrectas, host mal configurado o BD no lista |
| Permisos en volumen | `docker exec <c> ls -la /ruta` y `docker exec <c> id` | UID del proceso ≠ propietario del directorio |
| Healthcheck `unhealthy` | `docker inspect --format '{{json .State.Health}}' <c>` | El comando del healthcheck falla (revisar logs del check) |
