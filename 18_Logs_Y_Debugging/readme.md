# Día 18 — Logs y debugging

Llevas 17 días construyendo contenedores y stacks cada vez más complejos.
Hoy aprendes a **observar y depurar** lo que pasa dentro de ellos:
leer logs, inspeccionar configuración, ver el consumo de recursos en tiempo real y entrar al contenedor para diagnosticar problemas desde dentro.

Esto es lo que separa a alguien que "sabe Docker" de alguien que puede mantener un sistema Docker en producción.

---

## Índice

1. [docker logs — ver la salida de un contenedor](#1-docker-logs)
2. [docker compose logs — logs de todo el stack](#2-docker-compose-logs)
3. [Drivers de logging — dónde viven los logs y cómo rotarlos](#3-drivers-de-logging)
4. [docker inspect — radiografía de un contenedor](#4-docker-inspect)
5. [docker stats — consumo de recursos en tiempo real](#5-docker-stats)
6. [docker exec — entrar a depurar desde dentro](#6-docker-exec)
7. [Problemas comunes y cómo diagnosticarlos](#7-problemas-comunes)
8. [Resumen](#resumen)

---

## 1. `docker logs`

`docker logs` muestra la salida estándar (stdout) y de error (stderr) que el proceso del contenedor ha emitido desde que arrancó.

```bash
# Ver TODOS los logs de un contenedor (por nombre o ID)
docker logs mi-contenedor

# Seguir los logs en tiempo real (equivale a tail -f)
docker logs -f mi-contenedor
# Ctrl+C para salir sin parar el contenedor

# Ver solo las últimas N líneas
docker logs --tail 50 mi-contenedor

# Ver los logs desde una fecha/hora relativa
docker logs --since 10m mi-contenedor    # últimos 10 minutos
docker logs --since 1h mi-contenedor     # última hora
docker logs --since 2025-01-15T12:00:00 mi-contenedor  # desde timestamp ISO

# Combinar: últimas 20 líneas Y seguir
docker logs --tail 20 -f mi-contenedor

# Añadir timestamps a cada línea
docker logs -t mi-contenedor
```

> **Nota:** el contenedor no tiene que estar corriendo para leer sus logs.
> Si el contenedor se detuvo (o falló), `docker logs` sigue funcionando mientras no lo hayas eliminado con `docker rm`.

### Ejemplo práctico

```bash
# Arrancar un contenedor que falla intencionadamente
docker run --name test-crash alpine sh -c "echo 'Arrancando...'; exit 1"

# Ver qué imprimió antes de morir
docker logs test-crash

# Limpiar
docker rm test-crash
```

Salida real:
```text
Arrancando...
```

El contenedor terminó con código de salida 1 (fallo). Con `docker ps -a` verías `Exited (1)`.

---

## 2. `docker compose logs`

Cuando tienes un stack con varios servicios, `docker compose logs` centraliza todos los logs con etiquetas de color por servicio.

```bash
# Logs de todos los servicios (ejecutar dentro de la carpeta del compose)
docker compose logs

# Seguir en tiempo real
docker compose logs -f

# Solo los logs de un servicio concreto
docker compose logs -f app
docker compose logs -f db

# Últimas 30 líneas de cada servicio
docker compose logs --tail 30

# Combinar: seguir solo la app, últimas 10 líneas
docker compose logs --tail 10 -f app
```

La salida prefija cada línea con el nombre del servicio:

```text
app-1  | [2025-01-15 10:23:01] INFO  Flask corriendo en 0.0.0.0:5000
db-1   | 2025-01-15 10:23:00.123 UTC [1] LOG:  database system is ready
app-1  | [2025-01-15 10:23:05] INFO  GET /salud 200
```

---

## 3. Drivers de logging

Docker tiene un sistema de plugins llamado **logging drivers** que controla *dónde* y *cómo* se almacenan los logs.

### Driver por defecto: `json-file`

Por defecto Docker usa `json-file`: escribe los logs en ficheros JSON en el host.

**¿Dónde viven esos archivos?**

```text
/var/lib/docker/containers/<ID-del-contenedor>/<ID-del-contenedor>-json.log
```

En Mac/Windows (donde Docker corre en una VM interna), esta ruta está dentro de la VM, no en tu sistema de archivos normal. En Linux es directamente accesible.

### Drivers disponibles

| Driver       | Descripción                                              |
|--------------|----------------------------------------------------------|
| `json-file`  | Por defecto. Ficheros JSON en disco.                     |
| `local`      | Formato binario comprimido, más eficiente.               |
| `syslog`     | Envía a syslog del host.                                 |
| `journald`   | Integración con systemd-journald.                        |
| `gelf`       | Graylog Extended Log Format (para Graylog/ELK).          |
| `fluentd`    | Envía a Fluentd/Fluent Bit.                              |
| `awslogs`    | CloudWatch Logs de Amazon.                               |
| `splunk`     | Splunk HTTP Event Collector.                             |
| `none`       | Descarta todos los logs.                                 |

### Rotación de logs (importante en producción)

Sin límites, los logs pueden llenar el disco. Configura la rotación en el `docker-compose.yml`:

```yaml
services:
  app:
    image: mi-app
    logging:
      driver: json-file          # o "local"
      options:
        max-size: "10m"          # cada fichero crece máximo 10 MB
        max-file: "3"            # se guardan máximo 3 ficheros (rotación)
```

Con esta configuración, el stack nunca usará más de ~30 MB de disco para logs de `app`.

También puedes configurar el driver por defecto para *todos* los contenedores del host en `/etc/docker/daemon.json`:

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

---

## 4. `docker inspect`

`docker inspect` devuelve un JSON con **toda** la información de un contenedor: imagen, variables de entorno, red, montajes, estado, healthcheck, etc.

```bash
# Inspección completa (JSON largo)
docker inspect mi-contenedor

# Inspección de una imagen
docker inspect postgres:16
```

### Extraer campos concretos con `--format`

La opción `--format` usa la sintaxis de plantillas de Go. Para el día a día:

```bash
# Estado del contenedor
docker inspect --format '{{.State.Status}}' mi-contenedor
# running | exited | restarting | paused | dead

# Código de salida (útil cuando ha fallado)
docker inspect --format '{{.State.ExitCode}}' mi-contenedor

# IP del contenedor en la red por defecto
docker inspect --format '{{.NetworkSettings.IPAddress}}' mi-contenedor

# IP en una red concreta (bridge, la red de compose)
docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' mi-contenedor

# Variables de entorno del contenedor
docker inspect --format '{{range .Config.Env}}{{println .}}{{end}}' mi-contenedor

# Ver los montajes (volúmenes)
docker inspect --format '{{range .Mounts}}{{.Source}} → {{.Destination}}{{"\n"}}{{end}}' mi-contenedor

# Imagen base usada
docker inspect --format '{{.Config.Image}}' mi-contenedor

# Restart policy
docker inspect --format '{{.HostConfig.RestartPolicy.Name}}' mi-contenedor

# Ver los puertos expuestos y su mapeo al host
docker inspect --format '{{json .NetworkSettings.Ports}}' mi-contenedor
```

### Ejemplo de diagnóstico real

```bash
# ¿Por qué no arrancó mi contenedor?
docker inspect --format '{{.State.Status}} — ExitCode {{.State.ExitCode}} — Error: {{.State.Error}}' mi-contenedor
```

---

## 5. `docker stats`

`docker stats` muestra el consumo de CPU, memoria, red y disco de los contenedores **en tiempo real**, como un `htop` para Docker.

```bash
# Stats en vivo de todos los contenedores corriendo
docker stats

# Stats en vivo de un contenedor concreto
docker stats mi-contenedor

# Una sola captura (sin actualización continua, útil para scripts)
docker stats --no-stream

# Formatear la salida
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}"
```

Salida típica:

```text
NAME          CPU %    MEM USAGE / LIMIT     MEM %    NET I/O         BLOCK I/O
app-1         0.12%    45.2MiB / 7.77GiB     0.57%    12kB / 5.2kB    0B / 0B
db-1          0.05%    38.6MiB / 7.77GiB     0.49%    8.1kB / 3.4kB   0B / 0B
nginx-1       0.01%    3.1MiB / 7.77GiB      0.04%    0B / 0B         0B / 0B
```

> **En producción:** si un contenedor tiene CPU al 100% constantemente o la memoria crece sin parar (memory leak), `docker stats` es tu primer indicador. El siguiente paso es entrar con `docker exec`.

---

## 6. `docker exec` — depurar desde dentro

`docker exec` ejecuta un comando dentro de un contenedor **que ya está corriendo**.
Es como abrir una sesión SSH, pero sin configurar SSH.

```bash
# Abrir una shell interactiva en el contenedor
docker exec -it mi-contenedor bash    # si la imagen tiene bash
docker exec -it mi-contenedor sh      # siempre disponible (más básico)

# Ejecutar un comando puntual sin shell interactiva
docker exec mi-contenedor env                           # ver variables de entorno
docker exec mi-contenedor cat /etc/hosts                # ver hosts internos
docker exec mi-contenedor ls /app                       # listar archivos
docker exec mi-contenedor ps aux                        # procesos corriendo
```

> **`-i`** mantiene stdin abierto (interactivo).
> **`-t`** asigna una pseudo-terminal (formatea la salida con colores, prompt, etc.).
> Siempre juntos: **`-it`**.

### Recetas de diagnóstico dentro del contenedor

```bash
# ¿Qué variables de entorno tiene la app?
docker exec mi-app env | sort

# ¿Puede mi app resolver el nombre del servicio 'db'?
docker exec mi-app ping -c 2 db
docker exec mi-app nslookup db      # si nslookup está disponible

# ¿Puede conectar al puerto de postgres?
docker exec mi-app nc -zv db 5432
# (nc = netcat, disponible en alpine; en slim puede no estar)

# ¿Qué procesos corren dentro?
docker exec mi-app ps aux

# Ver logs de la app directamente dentro del contenedor
docker exec mi-app cat /var/log/app.log

# ¿Qué permisos tiene el directorio de datos?
docker exec mi-db ls -la /var/lib/postgresql/data
```

### Instalar herramientas de diagnóstico temporalmente

Si una imagen `slim` no tiene `curl`, `ping` o `nc`, puedes instalarlos temporalmente
(solo duran mientras el contenedor existe):

```bash
# En imágenes basadas en Debian/Ubuntu (python:3.12-slim, postgres, nginx...)
docker exec -it mi-app bash
apt-get update && apt-get install -y curl iputils-ping netcat-openbsd

# En imágenes Alpine
docker exec -it mi-app sh
apk add --no-cache curl

# ¡Recuerda! Esto no modifica la imagen, solo el contenedor en curso.
```

---

## 7. Problemas comunes

Esta sección recoge los fallos que encontrarás con más frecuencia y la **secuencia de diagnóstico** para cada uno.

---

### 7a. Puerto ya en uso

**Síntoma:**
```text
Error response from daemon: driver failed programming external connectivity
... Bind for 0.0.0.0:5432 failed: port is already allocated
```
o bien:
```text
address already in use
```

**Causa:** otro proceso del host (u otro contenedor) ya está escuchando en ese puerto.

**Diagnóstico:**
```bash
# ¿Qué contenedor usa ese puerto?
docker ps --format "table {{.Names}}\t{{.Ports}}" | grep 5432

# ¿Qué proceso del host ocupa ese puerto? (Mac/Linux)
lsof -i :5432
# En Linux también:
ss -tlnp | grep 5432
```

**Solución:**
```bash
# Opción A: detener el contenedor que ocupa el puerto
docker stop el-otro-contenedor

# Opción B: cambiar el puerto en el docker-compose.yml
ports:
  - "5433:5432"    # puerto del host diferente → mismo puerto interno
```

---

### 7b. Contenedor que se reinicia en bucle (Restarting)

**Síntoma:**
```bash
docker ps
# STATUS: Restarting (1) 5 seconds ago
```

**Causa:** el proceso principal del contenedor termina con error y la política `restart: always` / `unless-stopped` lo relanza, pero vuelve a fallar.

**Diagnóstico:**
```bash
# 1. Ver el estado actual
docker ps -a

# 2. Leer los logs ANTES de que se reinicie (puede que los logs se truncen)
docker logs --tail 50 mi-contenedor

# 3. Ver el código de salida
docker inspect --format '{{.State.ExitCode}}' mi-contenedor

# 4. Temporalmente: parar el reinicio para poder inspeccionar
docker update --restart=no mi-contenedor
docker stop mi-contenedor
docker logs mi-contenedor     # ahora puedes leerlos con calma
```

**Causas frecuentes y soluciones:**

| Código de salida | Significado típico          | Solución                            |
|------------------|-----------------------------|--------------------------------------|
| 1                | Error genérico de la app    | Leer logs, corregir config/código   |
| 137              | Killed por OOM (sin memoria)| Aumentar límite de memoria           |
| 126              | Permiso denegado al ejecutar | Revisar permisos del CMD/entrypoint |
| 127              | Comando no encontrado       | Revisar CMD en Dockerfile            |

---

### 7c. "could not resolve host" / "no such host"

**Síntoma:**
```text
requests.exceptions.ConnectionError: ... nodename nor servname provided, or not known
psycopg2.OperationalError: could not translate host name "db" to address
```

**Causa:** el contenedor de la app intenta conectar a `db` (nombre del servicio), pero no está en la misma red Docker o el nombre está mal escrito.

**Diagnóstico:**
```bash
# 1. ¿En qué red está cada contenedor?
docker inspect --format '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}{{end}}' mi-app
docker inspect --format '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}{{end}}' mi-db

# 2. ¿El nombre del host coincide exactamente con el nombre del servicio?
#    En compose, el nombre DNS es el nombre del servicio:
#    services:
#      db:           ← este es el hostname que debes usar en POSTGRES_HOST
#        image: postgres:16

# 3. Probar la resolución DNS desde dentro de la app
docker exec mi-app ping -c 2 db
docker exec mi-app nslookup db

# 4. Ver todos los contenedores en una red
docker network inspect nombre-de-la-red
```

**Solución:**
```yaml
# En docker-compose.yml: asegúrate de que ambos servicios están en la misma red
services:
  app:
    environment:
      POSTGRES_HOST: db      # ← debe coincidir EXACTAMENTE con el nombre del servicio
  db:
    image: postgres:16
# Compose crea automáticamente una red por defecto que conecta todos los servicios.
# Si usas redes personalizadas, ambos deben estar en la misma.
```

---

### 7d. Problemas de permisos en volúmenes

**Síntoma:**
```text
PermissionError: [Errno 13] Permission denied: '/data/uploads'
FATAL:  data directory "/var/lib/postgresql/data" has wrong ownership
```

**Causa:** el proceso dentro del contenedor corre como un usuario distinto al propietario del directorio montado desde el host.

**Diagnóstico:**
```bash
# 1. ¿Qué usuario usa el proceso dentro del contenedor?
docker exec mi-contenedor id
docker exec mi-contenedor whoami

# 2. ¿Qué permisos tiene el directorio montado?
docker exec mi-contenedor ls -la /ruta/del/volumen

# 3. En el host: ver quién es propietario
ls -la /ruta/del/volumen/en/host
```

**Soluciones:**

```bash
# Opción A: cambiar el propietario en el host al UID del contenedor
# (postgres usa UID 999 en su imagen oficial)
sudo chown -R 999:999 /ruta/del/volumen/en/host

# Opción B: en el Dockerfile, ajustar el usuario y permisos
USER root
RUN chown -R appuser:appuser /data
USER appuser

# Opción C: añadir un comando de fixup en el entrypoint
```

---

### 7e. La app no conecta a la base de datos

Este fallo combina varios de los anteriores. Es el más frecuente en el stack Flask+Postgres.

**Síntoma:**
```text
psycopg2.OperationalError: could not connect to server: Connection refused
sqlalchemy.exc.OperationalError: (psycopg2.OperationalError) connection refused
```

**Diagnóstico completo:**

```bash
# 1. ¿Está la BD corriendo?
docker ps | grep db
# Si no aparece, está detenida → docker start nombre-db

# 2. ¿Está healthy?
docker ps --format "table {{.Names}}\t{{.Status}}"
# Busca: "healthy", "unhealthy", "starting"

# 3. Ver logs de la BD
docker compose logs db

# 4. ¿Las variables de entorno de la app apuntan al host correcto?
docker exec mi-app env | grep -i postgres

# 5. ¿Puede la app conectar al puerto 5432 de la BD?
docker exec mi-app nc -zv db 5432
# → Connection succeeded

# 6. ¿Las credenciales coinciden?
#    POSTGRES_USER / POSTGRES_PASSWORD en .env == las que usa la app
```

**Causa más común en Compose:**
La app arranca *antes* de que Postgres esté lista.
Solución: `depends_on` con `condition: service_healthy` (como hace el Día 14).

```yaml
depends_on:
  db:
    condition: service_healthy   # espera al healthcheck de postgres
```

---

## Resumen

| Herramienta           | Para qué sirve                                              |
|-----------------------|-------------------------------------------------------------|
| `docker logs`         | Leer stdout/stderr del contenedor                           |
| `docker compose logs` | Logs centralizados de todo el stack                        |
| `docker inspect`      | Configuración completa: red, volúmenes, estado, env vars   |
| `docker stats`        | CPU y memoria en tiempo real                                |
| `docker exec -it`     | Entrar al contenedor para depurar                           |

El flujo de diagnóstico habitual cuando algo falla:

```text
1. docker ps -a          → ¿qué estado tiene el contenedor?
2. docker logs <c>       → ¿qué dice el proceso?
3. docker inspect <c>    → ¿está bien configurado?
4. docker exec -it <c>   → entrar y confirmar desde dentro
```

Hoy has aprendido a **ver** lo que pasa dentro de tus contenedores.
Mañana aprendes a **protegerlos**: [Día 19 — Seguridad de contenedores](../19_Seguridad/).
