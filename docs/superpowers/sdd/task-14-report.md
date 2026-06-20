# Task 14 Report — Día 13: Compose avanzado

## Qué se creó / editó

| Archivo | Acción |
|---|---|
| `13_Compose_Avanzado/readme.md` | Reescrito (era placeholder) |
| `13_Compose_Avanzado/reto.md` | Creado |
| `13_Compose_Avanzado/practica/docker-compose.yml` | Creado |
| `13_Compose_Avanzado/practica/docker-compose.override.yml` | Creado |
| `13_Compose_Avanzado/practica/.env.example` | Creado |
| `13_Compose_Avanzado/practica/app/app.py` | Copiado y adaptado del Día 12 |
| `13_Compose_Avanzado/practica/app/Dockerfile` | Copiado y adaptado del Día 12 |
| `13_Compose_Avanzado/practica/app/requirements.txt` | Copiado del Día 12 |
| `13_Compose_Avanzado/practica/db/init.sql` | Copiado y ampliado del Día 12 (9 tareas) |

## Qué se reutilizó

El stack app+db del Día 12 se copió íntegramente a `practica/` para que el día sea autocontenido. Cambios sobre el original:

- `app.py`: endpoint `/` actualizado para mencionar el Día 13; comentario `esperar_bd()` actualizado para reflejar que ahora es cinturón de seguridad, no imprescindible.
- `db/init.sql`: añadidas dos tareas más ("Configurar restart: unless-stopped", "Usar docker-compose.override.yml") para coherencia narrativa.
- `docker-compose.yml`: añadidos `healthcheck` en ambos servicios, `restart: unless-stopped`, y `depends_on` condicional.

## Healthcheck de la app en python:3.12-slim

`python:3.12-slim` no incluye `curl` ni `wget`. Se usa `urllib.request` de la biblioteca estándar:

```
test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:5000/salud')\""]
```

`urlopen` lanza excepción si el servidor no responde con 200 → proceso termina con código ≠ 0 → Docker registra fallo. Verificado en producción: el healthcheck pasó a `(healthy)` en el primer intento después de `start_period`.

## Comandos y salida real de verificación

```bash
# Desde practica/ (con .env temporal generado desde .env.example):
docker compose config    # YAML válido, fusión base+override correcta

docker compose up -d --build
# Salida clave:
#  Container practica-db-1 Waiting    ← app esperando a que db esté healthy
#  Container practica-db-1 Healthy    ← db pasó su healthcheck (pg_isready)
#  Container practica-app-1 Starting  ← app arranca SOLO tras db healthy

docker compose ps
```

```text
NAME             IMAGE          COMMAND                  SERVICE   CREATED          STATUS                    PORTS
practica-app-1   practica-app   "python app.py"          app       17 seconds ago   Up 11 seconds (healthy)   0.0.0.0:5001->5000/tcp, [::]:5001->5000/tcp
practica-db-1    postgres:16    "docker-entrypoint.s…"   db        17 seconds ago   Up 17 seconds (healthy)   5432/tcp
```

Ambos servicios muestran `(healthy)`.

```bash
curl localhost:5001/salud
# {"status":"ok"}

curl localhost:5001/tareas
# {"tareas":[...9 filas...],"total":9}
```

### Logs de la app (prueban que esperó a db)

```text
app-1  | [app] Conexión a la BD establecida (intento 1)
app-1  |  * Serving Flask app 'app'
app-1  |  * Debug mode: on
```

La conexión se estableció en el **primer intento** — db ya estaba healthy cuando app arrancó.

### Fusión base + override (docker compose config)

La fusión incluyó correctamente:
- `FLASK_DEBUG: "1"` (del override)
- `volumes: bind mount ./app → /app` (del override)
- Healthchecks y `depends_on: condition: service_healthy` (del base)

## Limpieza

```bash
docker compose down -v   # eliminó contenedores + volumen practica_pgdata
rm .env                  # eliminado el .env temporal
```

## Concerns / notas

- Ninguno. Todo funcionó en el primer intento.
- El `FLASK_DEBUG: "1"` del override activa el reloader de Werkzeug, por eso los logs muestran dos líneas de `[app] Conexión a la BD establecida` (el reloader reinicia el proceso una vez).
- El `start_period: 20s` de db es conservador pero correcto: la primera vez ejecuta `init.sql`, lo que puede tardar en función del hardware.
