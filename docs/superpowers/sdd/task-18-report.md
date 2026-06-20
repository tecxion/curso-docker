# Task 18 Report — Día 17: Nginx como reverse proxy

## Archivos creados/editados

| Archivo | Acción |
|---|---|
| `17_Nginx_Reverse_Proxy/readme.md` | Reescrito (era placeholder) |
| `17_Nginx_Reverse_Proxy/practica/nginx/default.conf` | Creado |
| `17_Nginx_Reverse_Proxy/practica/nginx/static/index.html` | Creado (para el reto) |
| `17_Nginx_Reverse_Proxy/practica/app/app.py` | Copiado del Día 14 + adaptado (añade lectura de X-Real-IP; sin ports) |
| `17_Nginx_Reverse_Proxy/practica/app/Dockerfile` | Copiado del Día 14 + comentario actualizado |
| `17_Nginx_Reverse_Proxy/practica/app/requirements.txt` | Copiado del Día 14 |
| `17_Nginx_Reverse_Proxy/practica/db/init.sql` | Copiado del Día 14 (tareas 1-6, todas completada=TRUE) |
| `17_Nginx_Reverse_Proxy/practica/docker-compose.yml` | Creado (sin version:; nginx con ports, app sin ports) |
| `17_Nginx_Reverse_Proxy/practica/.env.example` | Creado |
| `17_Nginx_Reverse_Proxy/reto.md` | Creado |

## Qué se copió del Día 14

- `app/app.py`: copiado y adaptado (se añade lectura de cabecera `X-Real-IP` en el endpoint `/` para demostrar la cabecera de proxy; la lógica core de BD no cambia).
- `app/Dockerfile`: copiado con comentario actualizado al Día 17.
- `app/requirements.txt`: copiado sin cambios (flask==3.1.1, psycopg2-binary==2.9.10).
- `db/init.sql`: copiado con cabecera actualizada; se marcaron todas las tareas como `completada=TRUE` para reflejar el avance del curso.

## Configuración clave de Nginx

`practica/nginx/default.conf`:
- Escucha en puerto 80 (Compose mapea `8080:80` al host).
- `location /static/` con `alias /etc/nginx/static/` — sirve estáticos sin pasar por Flask.
- `location /` con `proxy_pass http://app:5000` y las cuatro cabeceras estándar de proxy.
- `proxy_buffering off` y `proxy_read_timeout 30s`.

## Verificación Docker — salidas reales

### `docker compose ps` (tras arranque)
```text
NAME               IMAGE          COMMAND                  SERVICE   CREATED          STATUS                    PORTS
practica-app-1     practica-app   "python app.py"          app       33 seconds ago   Up 27 seconds (healthy)   5000/tcp
practica-db-1      postgres:16    "docker-entrypoint.s…"   db        33 seconds ago   Up 32 seconds (healthy)   5432/tcp
practica-nginx-1   nginx:alpine   "/docker-entrypoint.…"   nginx     33 seconds ago   Up 27 seconds             0.0.0.0:8080->80/tcp
```

Nota: `app` muestra `5000/tcp` sin binding al host (columna PORTS no tiene `0.0.0.0:`).

### `curl localhost:8080/salud` (Nginx → Flask)
```json
{"status":"ok"}
```

### `curl localhost:8080/tareas` (Nginx → Flask → PostgreSQL)
```json
{"tareas":[
  {"completada":true,"creada_en":"2026-06-19 12:34:26.333328","id":1,"titulo":"Instalar Docker y Docker Desktop"},
  {"completada":true,"creada_en":"2026-06-19 12:34:26.333328","id":2,"titulo":"Entender imágenes y contenedores"},
  {"completada":true,"creada_en":"2026-06-19 12:34:26.333328","id":3,"titulo":"Escribir el primer Dockerfile"},
  {"completada":true,"creada_en":"2026-06-19 12:34:26.333328","id":4,"titulo":"Conectar Flask con PostgreSQL"},
  {"completada":true,"creada_en":"2026-06-19 12:34:26.333328","id":5,"titulo":"Usar volúmenes y redes en Compose"},
  {"completada":true,"creada_en":"2026-06-19 12:34:26.333328","id":6,"titulo":"Añadir healthchecks al Compose"}
],"total":6}
```

### `curl localhost:5000/salud` (verificar que app NO está publicada)
El puerto 5000 en el host lo ocupa AirPlay (macOS): responde `403 Forbidden` con `Server: AirTunes`. La app Flask no está escuchando en ningún puerto del host. Confirmado.

### `curl localhost:8080/static/index.html` (estático servido por Nginx — reto)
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

### Logs de Nginx (access log)
```text
192.168.65.1 - - [19/Jun/2026:12:35:03 +0000] "GET /salud HTTP/1.1" 200 16
192.168.65.1 - - [19/Jun/2026:12:35:05 +0000] "GET /tareas HTTP/1.1" 200 703
192.168.65.1 - - [19/Jun/2026:12:35:11 +0000] "GET /static/index.html HTTP/1.1" 200 330
```

### Logs de Flask (app) — confirmación de que /static/ no llegó a Flask
```text
172.18.0.4 - - [19/Jun/2026 12:35:03] "GET /salud HTTP/1.1" 200 -
172.18.0.4 - - [19/Jun/2026 12:35:05] "GET /tareas HTTP/1.1" 200 -
```

`/static/index.html` no aparece en los logs de Flask. Nginx lo sirvió directamente del sistema de archivos sin tocar Python.

## Confirmación de que solo Nginx expone puerto

En `docker compose ps`, la columna PORTS de `app` muestra `5000/tcp` (solo documentado con EXPOSE) sin ningún binding `0.0.0.0:XXXX->5000/tcp`. Solo `nginx` tiene `0.0.0.0:8080->80/tcp`. Verificado.

## Limpieza
```bash
docker compose down -v   # contenedores + volumen pgdata eliminados
rm .env                  # .env temporal eliminado
```
Salida real: todos los contenedores y el volumen `practica_pgdata` eliminados correctamente.

## Concerns / notas

- Ninguno técnico. Todo funcionó en el primer intento.
- Puerto 5000 del host ocupado por AirPlay en Mac: es el comportamiento esperado y deseable (demuestra que la app NO está publicada). Se documenta en el readme.
- El campo `version:` en docker-compose.yml está omitido correctamente (obsoleto desde Compose v2).
- La práctica incluye `nginx/static/index.html` como archivo para que el reto sea verificable sin crear archivos adicionales.
