# Día 13 — Compose avanzado

El Día 12 dejó un stack funcional: Flask habla con PostgreSQL, los datos persisten en un volumen y las credenciales viven en un `.env`. Funcionaba — pero con un punto débil: `depends_on` solo garantiza el *orden de arranque* de los contenedores, no que Postgres esté listo para aceptar conexiones. La app compensaba con un bucle de reintento manual.

Hoy cerramos esa grieta con **healthchecks** y aprendemos las otras técnicas que diferencian un `docker-compose.yml` de producción de uno de prototipo: políticas de reinicio, `depends_on` condicional, perfiles y ficheros override.

---

## 1. Healthcheck — qué es y para qué sirve

Un *healthcheck* es una prueba que Docker ejecuta periódicamente dentro del contenedor para determinar si la aplicación que corre en él está realmente operativa. No basta con que el proceso esté arriba; la prueba comprueba que responde con normalidad.

Docker entiende tres estados para un contenedor con healthcheck configurado:

| Estado | Significado |
|---|---|
| `starting` | El contenedor acaba de arrancar; el healthcheck todavía no ha pasado (o está en `start_period`). |
| `healthy` | La última comprobación fue exitosa. |
| `unhealthy` | El healthcheck ha fallado el número de veces indicado en `retries`. |

### Sintaxis del bloque `healthcheck`

```yaml
healthcheck:
  test: ["CMD-SHELL", "<comando que devuelve 0 si ok, distinto de 0 si falla>"]
  interval:     30s   # cada cuánto se ejecuta la prueba
  timeout:      10s   # tiempo máximo que tiene el comando para responder
  retries:      3     # fallos consecutivos necesarios para pasar a 'unhealthy'
  start_period: 20s   # tiempo de gracia inicial (los fallos no cuentan)
```

- **`test`**: la prueba en sí. Existen tres formas:
  - `["NONE"]` — desactiva cualquier healthcheck heredado de la imagen base.
  - `["CMD", "comando", "arg1"]` — ejecuta el comando directamente (sin shell).
  - `["CMD-SHELL", "comando"]` — ejecuta el comando en un shell (`/bin/sh -c`); permite pipes y variables.
- **`interval`**: frecuencia de la comprobación. Empieza a contar tras `start_period`.
- **`timeout`**: si el comando no termina antes de este tiempo, se considera fallo.
- **`retries`**: solo después de este número de fallos *consecutivos* el contenedor pasa a `unhealthy`.
- **`start_period`**: ventana de gracia al arrancar. Los fallos durante este período no descuentan de `retries`. Muy útil para servicios que tardan en inicializarse (Postgres, Elasticsearch, etc.).

### Ejemplo: healthcheck en `db` (PostgreSQL)

La imagen oficial `postgres:16` incluye la utilidad `pg_isready`, que comprueba si el servidor Postgres está aceptando conexiones. Es la forma canónica de verificar la salud del contenedor:

```yaml
db:
  image: postgres:16
  healthcheck:
    test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
    interval:     10s
    timeout:       5s
    retries:       5
    start_period: 20s
```

`pg_isready` devuelve `0` si Postgres acepta conexiones y un código distinto en caso contrario. El `start_period` de 20 s da tiempo a que la base de datos inicialice el volumen (ejecución del `init.sql` la primera vez).

### Ejemplo: healthcheck en `app` (Flask / `python:3.12-slim`)

La imagen `python:3.12-slim` no incluye `curl` ni `wget`. Podríamos instalarlos en el Dockerfile, pero hay una solución más limpia que no añade dependencias: usar el módulo `urllib` de la biblioteca estándar de Python.

```yaml
app:
  build: ./app
  healthcheck:
    test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:5000/salud')\""]
    interval:     15s
    timeout:       5s
    retries:       3
    start_period: 15s
```

`urllib.request.urlopen` lanza una excepción si la petición falla (código de error HTTP o conexión rechazada), lo que hace que el proceso termine con código distinto de 0 → Docker lo registra como fallo.

### Ver el estado de salud

```bash
docker compose ps
```

La columna `STATUS` mostrará el estado entre paréntesis:

```text
NAME          IMAGE         COMMAND                  SERVICE   CREATED         STATUS                   PORTS
practica-app  practica-app  "python app.py"          app       2 minutes ago   Up 2 minutes (healthy)   0.0.0.0:5001->5000/tcp
practica-db   postgres:16   "docker-entrypoint.s…"   db        2 minutes ago   Up 2 minutes (healthy)   5432/tcp
```

Para ver el historial de comprobaciones de un contenedor específico:

```bash
docker inspect --format='{{json .State.Health}}' practica-db-1 | python -m json.tool
```

---

## 2. Políticas de reinicio (`restart`)

La clave `restart` controla qué hace Docker cuando el proceso principal de un contenedor termina (por error o de forma deliberada):

| Política | Comportamiento |
|---|---|
| `no` | No reinicia nunca (comportamiento por defecto). |
| `on-failure` | Reinicia solo si el código de salida es distinto de 0 (error). Opcionalmente `on-failure:3` limita los reintentos. |
| `always` | Reinicia siempre, incluso si el contenedor fue detenido manualmente. Se activa también al reiniciar el demonio Docker. |
| `unless-stopped` | Igual que `always`, excepto si el contenedor fue detenido *explícitamente* con `docker stop`/`docker compose stop`. Es la opción más equilibrada para producción. |

```yaml
services:
  app:
    restart: unless-stopped   # recomendado para servicios de producción

  worker:
    restart: on-failure:5     # reintenta hasta 5 veces si el proceso falla

  migrador:
    restart: no               # tarea de un solo uso: no queremos que se repita
```

**Cuándo usar cada una:**

- Desarrollo local → `no` (quieres ver el fallo, no que desaparezca).
- Producción → `unless-stopped` para servicios de larga duración.
- Jobs de un solo uso (migraciones, seeds) → `no` o `on-failure:1`.

---

## 3. `depends_on` con `condition: service_healthy`

El `depends_on` del Día 12 solo garantizaba *orden de arranque*, no disponibilidad real. Con la condición `service_healthy` Docker espera a que el contenedor dependencia haya pasado su healthcheck antes de arrancar el siguiente:

```yaml
app:
  depends_on:
    db:
      condition: service_healthy   # espera a que db esté healthy, no solo "running"
```

Comparación:

```yaml
# Día 12: orden de arranque, sin garantía de disponibilidad
depends_on:
  - db

# Día 13: espera a que db pase su healthcheck
depends_on:
  db:
    condition: service_healthy
```

Gracias a esto, cuando `app` arranca, Postgres ya acepta conexiones. El bucle `esperar_bd()` que escribimos en el Día 12 puede quedarse como **cinturón de seguridad** (ante reinicios inesperados de `db` en producción), pero ya no es imprescindible para el arranque inicial.

Otras condiciones disponibles:

| Condición | Cuándo usar |
|---|---|
| `service_started` | El contenedor ha arrancado (equivale al `depends_on` simple). |
| `service_healthy` | El contenedor ha pasado su healthcheck. |
| `service_completed_successfully` | El contenedor terminó con código 0 (para jobs/migraciones). |

---

## 4. Perfiles (`profiles`)

Los perfiles permiten definir servicios *opcionales* que no arrancan por defecto pero que se pueden activar con `--profile`. Son perfectos para herramientas de administración, servicios de monitorización o entornos de prueba que no deben ejecutarse en producción.

```yaml
services:
  app:
    build: ./app
    # sin 'profiles' → siempre arranca

  db:
    image: postgres:16
    # sin 'profiles' → siempre arranca

  adminer:                     # herramienta web para explorar la BD
    image: adminer
    ports:
      - "8080:8080"
    profiles:
      - tools                  # solo arranca si se pasa --profile tools
    depends_on:
      db:
        condition: service_healthy
```

Uso:

```bash
# Arranque normal: solo app + db
docker compose up -d

# Arranque con Adminer incluido
docker compose --profile tools up -d

# Ver todos los servicios (incluyendo los de perfil)
docker compose --profile tools ps
```

Un servicio puede pertenecer a varios perfiles: `profiles: [tools, debug]`.

---

## 5. Ficheros override (`docker-compose.override.yml`)

Compose carga automáticamente `docker-compose.override.yml` si existe en el mismo directorio, fusionándolo con `docker-compose.yml` antes de ejecutar cualquier comando. No hay que hacer nada especial: la fusión es implícita.

```text
practica/
├── docker-compose.yml          ← base (común a todos los entornos)
└── docker-compose.override.yml ← ajustes de desarrollo (fusionado automáticamente)
```

**La idea:** el fichero base contiene la configuración definitiva (igual en desarrollo y en producción). El override añade o sobrescribe solo lo que es específico de desarrollo: montar el código con un bind mount para recarga automática, activar el modo debug de Flask, exponer puertos extra para un debugger, etc.

```yaml
# docker-compose.override.yml
services:
  app:
    volumes:
      - ./app:/app          # bind mount: los cambios en el código se ven al instante
    environment:
      FLASK_DEBUG: "1"      # activa el reloader automático de Flask
```

Las claves que aparecen en el override *sustituyen* las del base (strings, números); las listas se *concatenan* (volumes, ports, environment como lista). Para entornos distintos (staging, producción) se usan ficheros explícitos:

```bash
# En producción: solo el base
docker compose -f docker-compose.yml up -d

# En staging: base + override de staging
docker compose -f docker-compose.yml -f docker-compose.staging.yml up -d
```

Cuando se ejecuta `docker compose config` (sin `-f`), Compose muestra la configuración fusionada resultante — muy útil para depurar.

---

## 6. Escalado con `--scale`

Compose puede arrancar varias réplicas del mismo servicio:

```bash
docker compose up -d --scale app=3
```

Esto arranca tres contenedores del servicio `app`. Cada uno recibe un número al final del nombre: `practica-app-1`, `practica-app-2`, `practica-app-3`.

**Restricción importante:** si el servicio tiene un puerto del host fijo (`"5001:5000"`), escalar a más de una réplica fallará porque el mismo puerto del host no puede estar asignado a dos contenedores a la vez:

```text
Error: address already in use
```

Para poder escalar, el servicio no debe tener puerto del host fijo, o debe usar la notación `"5000"` (solo puerto del contenedor, el host asigna uno aleatorio):

```yaml
# Permite escalado (el host asigna un puerto libre a cada réplica)
ports:
  - "5000"

# NO permite escalar a más de 1
ports:
  - "5001:5000"
```

En producción, el escalado real se gestiona con un balanceador de carga (Nginx, Traefik) delante de las réplicas. Esto lo veremos en días posteriores.

---

## 7. `env_file` (repaso y buenas prácticas)

Ya lo usamos en el Día 12, pero vale la pena consolidarlo:

```yaml
services:
  app:
    env_file:
      - .env         # carga todas las variables del fichero
    environment:
      POSTGRES_HOST: db    # variable que NO va en .env (específica del entorno Compose)
```

- **`.env`** → credenciales y valores que cambian entre entornos. Nunca se sube al repositorio.
- **`.env.example`** → plantilla con nombres y valores de ejemplo. Sí se sube al repositorio.
- **`environment:`** → valores fijos o derivados de la topología de Compose (como el nombre del servicio `db`).

---

## Resumen

| Técnica | Qué aporta |
|---|---|
| `healthcheck` | Docker sabe si la aplicación responde correctamente, no solo si el proceso está arriba. |
| `restart: unless-stopped` | El servicio se recupera solo de caídas inesperadas. |
| `depends_on: condition: service_healthy` | La app no arranca hasta que la BD está realmente lista. |
| `profiles` | Servicios opcionales (herramientas, debug) que no se activan en producción por accidente. |
| Override `docker-compose.override.yml` | Separación limpia entre configuración base y ajustes de desarrollo. |
| `--scale` | Varias réplicas de un servicio (sin puerto host fijo). |

El stack de hoy es el primero que se comporta de forma **predecible en producción**: sabe si está sano, se reinicia solo si cae y la app espera a que la BD esté lista de verdad.

---

[Día 14 — La app Python completa](../14_App_Python_Completa/)
