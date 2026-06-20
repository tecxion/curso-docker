# Día 13 · Reto — Healthcheck en la app Flask

> Parte del [Día 13 — Compose avanzado](readme.md)

## Enunciado

> **Cómo trabajar este reto.** El `docker-compose.yml` de la práctica ya viene con los healthchecks de `db` **y** de `app` resueltos: es tu **solución de referencia**. La idea no es copiarlo, sino que **lo escribas tú** partiendo del stack del [Día 12](../12_Compose_Multicontenedor/) (que aún no tenía healthcheck en `app`) y luego lo compares. El paso 5 es un experimento que **no** está hecho en la práctica: ahí está el verdadero reto.

Partiendo del `docker-compose.yml` del Día 12 (solo `depends_on: db` simple, sin healthcheck en `app`):

### Lo que tienes que hacer

1. Añade tú un bloque `healthcheck` al servicio `app`.
   - El healthcheck debe consultar el endpoint `/salud` de la app Flask.
   - Recuerda que la imagen base es `python:3.12-slim`, que **no incluye `curl` ni `wget`**.
   - Usa la biblioteca estándar de Python para hacer la petición HTTP.

2. Configura el `depends_on` del servicio `app` para que use `condition: service_healthy` en lugar del `depends_on` simple:
   ```yaml
   depends_on:
     db:
       condition: service_healthy
   ```

3. Arranca el stack:
   ```bash
   docker compose up -d --build
   ```

4. Comprueba con `docker compose ps` que **ambos servicios muestran `(healthy)`** en la columna `STATUS`.

5. ¿Qué ocurre si quitas el `healthcheck` de `db` pero dejas el `condition: service_healthy` en `app`? Pruébalo y explica el comportamiento.

### Pistas

- El módulo de Python que necesitas es `urllib.request`. La función `urlopen` lanza una excepción si la petición falla.
- El comando del healthcheck debe ejecutarse dentro del contenedor — usa `CMD-SHELL` para ejecutarlo en un shell.
- El `start_period` es tu aliado: dale tiempo suficiente a Flask para arrancar antes de que empiecen a contar los reintentos.

---

<details>
<summary>Solución</summary>

### Bloque `healthcheck` para el servicio `app`

```yaml
app:
  build: ./app
  restart: unless-stopped
  ports:
    - "5001:5000"
  env_file:
    - .env
  environment:
    POSTGRES_HOST: db
  depends_on:
    db:
      condition: service_healthy   # espera a que db pase su healthcheck
  healthcheck:
    # python:3.12-slim no incluye curl ni wget.
    # urllib es la biblioteca estándar de Python — no requiere dependencias extra.
    # urlopen lanza excepción (código de salida ≠ 0) si /salud no responde con 200.
    test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:5000/salud')\""]
    interval:     15s
    timeout:       5s
    retries:       3
    start_period: 15s
```

### Verificación

Arrancar el stack y esperar a que los healthchecks pasen:

```bash
docker compose up -d --build
# Espera ~30 segundos para que ambos healthchecks se ejecuten y pasen
docker compose ps
```

Salida esperada (ambos servicios con `(healthy)`):

```text
NAME              IMAGE             COMMAND                  SERVICE   CREATED          STATUS                    PORTS
practica-app-1    practica-app      "python app.py"          app       2 minutes ago    Up 2 minutes (healthy)    0.0.0.0:5001->5000/tcp
practica-db-1     postgres:16       "docker-entrypoint.s…"   db        2 minutes ago    Up 2 minutes (healthy)    5432/tcp
```

Verificar que la app responde:

```bash
curl localhost:5001/salud
# {"status":"ok"}

curl localhost:5001/tareas
# {"tareas":[...],"total":9}
```

### Explicación del `start_period`

Durante los primeros `start_period` segundos, los fallos del healthcheck **no cuentan** para el conteo de `retries`. Esto es importante porque:

- `db` puede tardar hasta ~15 s en ejecutar `init.sql` y empezar a aceptar conexiones.
- `app` tarda unos segundos en arrancar Flask y ejecutar `esperar_bd()`.

Sin `start_period`, los primeros healthchecks fallarían y el contenedor pasaría a `unhealthy` antes de tener oportunidad de arrancar.

### ¿Qué pasa si quitas el `healthcheck` de `db` pero mantienes `condition: service_healthy`?

Compose lanza el error al intentar arrancar la app:

```text
service "app" depends on condition: service_healthy on service "db",
which has no healthcheck defined
```

Un servicio sin healthcheck nunca puede pasar a estado `healthy` — por lo tanto, `condition: service_healthy` bloquea para siempre (o falla inmediatamente). Asegúrate de que todo servicio con `condition: service_healthy` tenga su `healthcheck` configurado.

### Limpieza

```bash
docker compose down -v   # para y elimina contenedores + volumen pgdata
```

</details>

---

[Volver al readme del día](readme.md) | [Día 14 — La app Python completa](../14_App_Python_Completa/)
