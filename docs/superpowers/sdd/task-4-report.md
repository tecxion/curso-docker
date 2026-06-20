# Task 4 Report — Día 03 Primeros Comandos

## Archivos creados / editados

| Archivo | Acción |
|---------|--------|
| `03_Primeros_Comandos/readme.md` | Reescrito (placeholder sustituido) |
| `03_Primeros_Comandos/practica/comandos.md` | Creado |
| `03_Primeros_Comandos/reto.md` | Creado |

## Secciones incluidas en readme.md

1. Ciclo de vida de un contenedor (diagrama ASCII en fence `text`: created → running → stopped → removed)
2. `docker run` con tabla de flags: `-d`, `-it`, `-p`, `--name`, `-e`, `--rm` y ejemplos comentados
3. `docker ps` y `docker ps -a` con salida real anotada
4. `stop` / `start` / `restart` con explicación de señales
5. `docker rm` con variante `-f` y `container prune`
6. `docker logs` con `-f` y `--tail`
7. `docker exec -it` para shell interactiva y comandos puntuales
8. Ejemplo guiado completo: nginx en http://localhost:8080 (6 pasos con salida esperada)
9. Paralelismo con Docker Desktop: tabla CLI ↔ GUI para ps, logs, exec, stop y rm

## Comandos ejecutados y resultado real

```
docker run -d --name nginx_dia03 -p 8080:80 nginx
```
→ Descargó nginx:latest (primera vez), devolvió ID `fc476aa6d5097d747f...`. Estado: Up.

```
docker ps
```
→ Mostró nginx_dia03 corriendo, puerto 0.0.0.0:8080->80/tcp. Correcto.

```
docker logs nginx_dia03
```
→ Trazas de arranque de nginx 1.31.2, 12 worker processes. Correcto.

```
docker exec nginx_dia03 ls /usr/share/nginx/html
```
→ `50x.html` y `index.html`. Correcto.

```
curl -s localhost:8080 | head -20
```
→ HTML de bienvenida de nginx ("Welcome to nginx!"). Puerto publicado funciona.

```
docker stop nginx_dia03 && docker rm nginx_dia03
```
→ Contenedor parado y borrado. `docker ps -a | grep nginx_dia03` devolvió vacío. Limpieza confirmada.

## Confirmación de limpieza

Tras la verificación no quedó ningún contenedor `nginx_dia03` en el sistema.  
Comando de comprobación: `docker ps -a | grep nginx_dia03 || echo "Limpieza completa"` → devolvió "Limpieza completa".

## Enlace al Día 04

El readme cierra con `[Día 04 — Imágenes](../04_Imagenes/)`. La carpeta `04_Imagenes/` no existe todavía (es la siguiente tarea), por lo que el enlace no resuelve a un archivo existente en este momento — esto es esperado y se resolverá cuando se implemente el Día 04.

## Concerns / notas

- Ningún concern bloqueante.
- La versión de nginx descargada es 1.31.2 (imagen `nginx:latest` al 2026-06-19). Los comandos y salidas del readme son correctos para esta versión.
- El enlace `../04_Imagenes/` devolverá 404 en GitHub hasta que exista esa carpeta; es el comportamiento correcto en esta fase del curso.
