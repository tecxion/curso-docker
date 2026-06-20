# Día 17 · Reto — Servir un archivo estático propio desde Nginx

> Parte del [Día 17 — Nginx como reverse proxy](readme.md)

---

## Enunciado

La práctica de hoy enseña cómo Nginx reenvía todas las peticiones a Flask.
En este reto vas a añadir una ruta que Nginx atiende **por sí mismo**, sin
tocar Python: servirás un archivo HTML estático (una página de bienvenida o
un logo) directamente desde el contenedor de Nginx.

### Objetivos

1. Crear un archivo `nginx/static/index.html` con contenido propio.
2. Montarlo en el contenedor de Nginx en `/etc/nginx/static/`.
3. Configurar Nginx para que `GET /static/index.html` (o `GET /static/`)
   devuelva ese HTML **sin pasar por Flask**.
4. Verificar con `curl` que:
   - `curl localhost:8080/static/index.html` devuelve tu HTML.
   - `curl localhost:8080/tareas` sigue funcionando (proxy a Flask intacto).
   - Los logs de Flask **no muestran ninguna petición** cuando accedes a `/static/`.

### Pistas

- La sección `location /static/` ya está preparada en `nginx/default.conf`.
- Necesitas un volumen en el servicio `nginx` del `docker-compose.yml`
  que monte `./nginx/static` en `/etc/nginx/static`.
- La directiva `alias` en Nginx sustituye el prefijo de la URL por la ruta real
  del sistema de archivos: `alias /etc/nginx/static/;`.

---

<details>
<summary><strong>Solución completa</strong></summary>

### Paso 1 — Crear el archivo estático

Crea el archivo `practica/nginx/static/index.html` con el contenido que quieras:

```html
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Día 17 — Curso de Docker</title>
</head>
<body>
  <h1>Hola desde Nginx</h1>
  <p>Este archivo HTML lo sirve <strong>Nginx directamente</strong>, sin pasar por Flask.</p>
  <p>Día 17 — Nginx como reverse proxy — Curso de Docker.</p>
</body>
</html>
```

### Paso 2 — Verificar la configuración de Nginx

El archivo `nginx/default.conf` ya incluye el bloque correcto (incluido en la práctica):

```nginx
location /static/ {
    alias /etc/nginx/static/;     # Nginx sustituye '/static/' por esta ruta
    expires 30d;
    add_header Cache-Control "public";
}
```

Si lo tuvieras que escribir desde cero, añade ese bloque **antes** del `location /`:

```nginx
server {
    listen 80;
    server_name _;

    # ── Estáticos: Nginx los sirve directamente ────────────────────────────
    location /static/ {
        alias /etc/nginx/static/;
        expires 30d;
        add_header Cache-Control "public";
    }

    # ── Todo lo demás: va a Flask ──────────────────────────────────────────
    location / {
        proxy_pass         http://app:5000;
        proxy_set_header   Host              $host;
        proxy_set_header   X-Real-IP         $remote_addr;
        proxy_set_header   X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto $scheme;
    }
}
```

### Paso 3 — Verificar el volumen en docker-compose.yml

El servicio `nginx` ya monta el directorio `./nginx/static`:

```yaml
nginx:
  image: nginx:alpine
  ports:
    - "8080:80"
  volumes:
    - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
    - ./nginx/static:/etc/nginx/static:ro    # ← este volumen es el clave
  depends_on:
    - app
```

### Paso 4 — Arrancar y verificar

```bash
cd practica/
cp .env.example .env

# Arranca (--build por si cambiaste la app)
docker compose up -d --build

# Espera a que los servicios estén healthy
docker compose ps
```

Verificaciones:

```bash
# 1. El archivo estático lo sirve Nginx (sin pasar por Flask)
curl localhost:8080/static/index.html
# Respuesta esperada: tu HTML completo

# 2. La app sigue funcionando a través del proxy
curl localhost:8080/tareas
# Respuesta esperada: {"tareas":[...], "total":6}

# 3. Flask NO registra la petición al estático
docker compose logs app
# Los logs de Flask no deben mostrar ningún acceso a /static/
# (Nginx lo sirvió directamente, nunca llegó a Python)
```

### Paso 5 — Verificar que Flask no interviene

Para confirmar que Nginx sirve el estático sin tocar Python, puedes
revisar los logs de cada servicio por separado:

```bash
# Logs de Nginx: mostrará ambas peticiones (estático + proxy)
docker compose logs nginx

# Logs de Flask: solo mostrará la petición a /tareas, NO la de /static/
docker compose logs app
```

Ejemplo de salida de `docker compose logs nginx` (access log de Nginx):

```text
172.21.0.1 - - [17/Jun/2025:10:00:01 +0000] "GET /static/index.html HTTP/1.1" 200 312 "-" "curl/8.7.1"
172.21.0.1 - - [17/Jun/2025:10:00:05 +0000] "GET /tareas HTTP/1.1" 200 351 "-" "curl/8.7.1"
```

Ejemplo de salida de `docker compose logs app` (solo ve las peticiones que le llegan):

```text
172.21.0.3 - - [17/Jun/2025 10:00:05] "GET /tareas HTTP/1.0" 200 -
```

`/static/index.html` no aparece en los logs de Flask. Eso es exactamente lo que queremos.

### Paso 6 — Limpieza

```bash
docker compose down -v   # para contenedores y elimina el volumen pgdata
```

</details>

---

[Volver al readme del día](readme.md) | [Día 18 — Logs y debugging](../18_Logs_Y_Debugging/)
