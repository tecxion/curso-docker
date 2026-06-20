# Día 17 — Nginx como reverse proxy

Hasta ahora el alumno publicaba el puerto de Flask directamente al host: `5001:5000`. Hoy damos un paso importante hacia producción: colocamos **Nginx delante** de la aplicación. El navegador (o cualquier cliente) habla con Nginx; Nginx reenvía la petición a Flask; Flask consulta PostgreSQL. La app ya no es accesible directamente desde fuera del clúster Docker.

---

## ¿Qué es un reverse proxy?

Un **reverse proxy** es un servidor que se sitúa entre los clientes y uno o varios servidores de aplicaciones. Desde fuera solo ven el proxy; los servidores internos quedan ocultos.

```text
Internet / navegador
        │
        ▼
  ┌───────────┐   puerto 80/443
  │   Nginx   │  ←── único punto de entrada
  └─────┬─────┘
        │  proxy_pass http://app:5000
        ▼
  ┌───────────┐   puerto 5000 (interno)
  │   Flask   │  ←── nunca expuesto al host
  └─────┬─────┘
        │  psycopg2 → host:db, puerto 5432
        ▼
  ┌───────────┐
  │ PostgreSQL│  ←── solo visible en la red de Compose
  └───────────┘
```

---

## ¿Por qué poner Nginx delante?

| Motivo | Detalle |
|---|---|
| **Punto único de entrada** | Toda la tráfico entra por el puerto 80 (o 443). Puedes publicar decenas de apps sin abrir decenas de puertos. |
| **Servir estáticos eficientemente** | Nginx sirve CSS, JS e imágenes a velocidad nativa sin pasar por Python. Flask puede limitarse a la lógica de negocio. |
| **Terminación TLS futura** | En el Día 25 añadiremos Let's Encrypt. Solo Nginx gestiona los certificados; la app interna sigue hablando HTTP. |
| **Balanceo de carga** | Nginx puede repartir peticiones entre varios contenedores `app` con `upstream`. Preparamos el terreno para el escalado. |
| **Ocultar el backend** | Los clientes no saben que existe Flask, en qué puerto escucha, ni qué tecnología usa. |
| **Cabeceras y seguridad** | Nginx puede añadir cabeceras CORS, rate-limiting y filtros de seguridad antes de que la petición llegue a la app. |

---

## La directiva `proxy_pass`

```nginx
location / {
    proxy_pass http://app:5000;
}
```

`app` es el **nombre del servicio** definido en `docker-compose.yml`. Docker incluye un servidor DNS interno que resuelve ese nombre a la IP del contenedor, exactamente igual que hacíamos en el Día 08 con las redes de Compose. No hay que conocer la IP real: Docker la gestiona automáticamente.

> Recuerda el Día 08: todos los servicios del mismo `docker-compose.yml` comparten automáticamente una red interna. Los nombres de servicio actúan como hostnames.

---

## Cabeceras de proxy

Cuando Nginx reenvía una petición, el servidor de aplicaciones recibe como `REMOTE_ADDR` la IP de Nginx, no la del cliente real. Estas cabeceras corrigen eso:

```nginx
proxy_set_header Host              $host;
proxy_set_header X-Real-IP         $remote_addr;
proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
proxy_set_header X-Forwarded-Proto $scheme;
```

| Cabecera | Para qué sirve |
|---|---|
| `Host` | Informa a Flask del dominio original que pidió el cliente. |
| `X-Real-IP` | IP real del cliente (Nginx la conoce, Flask no). |
| `X-Forwarded-For` | Cadena completa de proxies por los que pasó la petición. Estándar de facto. |
| `X-Forwarded-Proto` | `http` o `https`. Útil cuando Flask necesita saber si la conexión original era segura. |

---

## Servir archivos estáticos desde Nginx

Flask puede servir estáticos, pero Nginx lo hace mucho mejor: los lee del disco y los envía sin tocar Python. La configuración habitual es separar las rutas:

```nginx
# Nginx sirve directamente los archivos que estén en /etc/nginx/static/
location /static/ {
    alias /etc/nginx/static/;
    expires 30d;          # caché del navegador durante 30 días
    add_header Cache-Control "public";
}

# Todo lo demás va a Flask
location / {
    proxy_pass http://app:5000;
    ...
}
```

Para que funcione, hay que montar el directorio de estáticos como volumen en el contenedor de Nginx:

```yaml
nginx:
  volumes:
    - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
    - ./nginx/static:/etc/nginx/static:ro   # archivos estáticos propios
```

---

## Añadir Nginx al Compose y exponer solo ese servicio

El cambio clave respecto al Día 14 es **quitar `ports` del servicio `app`** y añadirlo solo a `nginx`:

```yaml
services:

  nginx:
    image: nginx:alpine          # imagen oficial, muy ligera (~7 MB)
    ports:
      - "8080:80"                # 8080 en el host → 80 en el contenedor
                                 # (en producción sería "80:80" o "443:443")
    volumes:
      - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
      - ./nginx/static:/etc/nginx/static:ro   # archivos estáticos servidos por Nginx
    depends_on:
      - app                      # arranca después de app (no espera healthy,
                                 # Nginx reintentará la conexión solo)
    restart: unless-stopped

  app:
    build: ./app
    # ¡Sin ports! La app solo es accesible desde la red interna de Compose.
    # Nginx la alcanza por nombre de servicio. Desde el host no hay acceso directo.
    env_file: .env
    environment:
      POSTGRES_HOST: db
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:5000/salud')\""]
      interval: 15s
      timeout:   5s
      retries:   3
      start_period: 15s

  db:
    image: postgres:16
    env_file: .env
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 10s
      timeout:   5s
      retries:   5
      start_period: 20s

volumes:
  pgdata:
```

> **Puerto en el Mac:** el 80 suele estar libre, pero en macOS puede necesitar `sudo`. Durante el curso usamos `8080:80` para evitar privilegios. En un VPS o Raspberry Pi en producción usarías `80:80`.

---

## Diagrama completo del flujo

```text
┌─────────────────────────────────────────────────────────┐
│                 HOST (tu Mac / VPS)                     │
│                                                         │
│  curl localhost:8080/tareas                             │
│         │                                               │
│         │ puerto 8080                                   │
│  ┌──────▼──────────────────────────────────────────┐   │
│  │           RED INTERNA DE COMPOSE                │   │
│  │                                                 │   │
│  │  ┌──────────┐  proxy_pass   ┌──────────┐        │   │
│  │  │  nginx   │ ────────────► │  app     │        │   │
│  │  │  :80     │  :5000        │ (Flask)  │        │   │
│  │  └──────────┘               └────┬─────┘        │   │
│  │                                  │ psycopg2      │   │
│  │                             ┌────▼─────┐        │   │
│  │                             │    db    │        │   │
│  │                             │(Postgres)│        │   │
│  │                             └──────────┘        │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

---

## Práctica del día

Ve a la carpeta `practica/` y sigue los pasos:

```bash
cd practica/
cp .env.example .env          # crea el .env con las credenciales
docker compose up -d --build  # construye y arranca los tres servicios
docker compose ps             # espera a que app y db estén "healthy"
```

Verificaciones:

```bash
# El health-check pasa por Nginx → Flask
curl localhost:8080/salud
# → {"status":"ok"}

# La cadena completa: Nginx → Flask → PostgreSQL
curl localhost:8080/tareas
# → {"tareas":[...], "total":6}

# La app NO responde directamente (no tiene puerto al host)
curl localhost:5000/salud
# → Connection refused  ✓ correcto
```

Limpieza:

```bash
docker compose down -v
```

---

## Resumen

Hoy has aprendido a poner Nginx como **reverse proxy** frente a tu app Flask:

- Solo Nginx publica un puerto al host; `app` y `db` quedan completamente internos.
- `proxy_pass http://app:5000` usa el nombre del servicio Docker como hostname.
- Las cabeceras de proxy preservan la IP real del cliente.
- Nginx puede servir archivos estáticos mucho más eficientemente que Flask.
- Esta arquitectura es la base de lo que desplegaremos en producción a partir del Día 23.

---

[Día 18 — Logs y debugging](../18_Logs_Y_Debugging/)
