# Task 5 Report — Día 04: Imágenes

## Estado

Completada.

## Archivos creados / editados

| Archivo | Acción |
|---|---|
| `04_Imagenes/readme.md` | Reescrito (sustituye placeholder) |
| `04_Imagenes/practica/comandos.md` | Creado (carpeta practica/ también creada) |
| `04_Imagenes/reto.md` | Creado |

## Comandos ejecutados y tamaños reales observados

```bash
docker pull python:3.12-slim
# → Status: Downloaded newer image for python:3.12-slim
# → digest: sha256:d764629ce0ddd8c71fd371e9901efb324a95789d2315a47db7e4d27e78f1b0e9

docker pull python:3.12-alpine
# → Status: Downloaded newer image for python:3.12-alpine
# → digest: sha256:6d43704baacd1bfbe7c295d7f13079d5d8104ed33568873133f8fc69980419df

docker images | grep python
# python   3.12-alpine   6d43704baacd   3 days ago    79.5MB
# python   3.12-slim     d764629ce0dd   8 days ago    205MB

docker history python:3.12-slim
# Capa base Debian Trixie: 109 MB
# RUN compilación Python: 44.6 MB
# RUN symlinks idle3/pip3: 16.4 kB
# RUN apt-get install deps: 4.99 MB
# Total capas RootFS: 4

docker history python:3.12-alpine
# Capa base Alpine 3.24: 9.31 MB
# RUN apk add deps: 2.9 MB
# RUN compilación Python: 48.1 MB
# RUN symlinks: 16.4 kB

docker image inspect --format '{{.Os}}/{{.Architecture}}' python:3.12-slim
# linux/arm64

docker image inspect --format '{{len .RootFS.Layers}} capas' python:3.12-slim
# 4 capas
```

Tamaños usados en readme y reto: `python:3.12-slim` = **205 MB**, `python:3.12-alpine` = **79.5 MB**. Todos los valores son los datos reales de la ejecución anterior.

## Plataforma

Mac ARM64 (arquitectura arm64), Docker 29.5.3.

## Estado de limpieza

`python:3.12-alpine` se describe en `practica/comandos.md` como imagen a limpiar al finalizar la práctica, pero se deja descargada en el momento del reporte (el alumno la borrará al hacer el reto). `python:3.12-slim` se conserva intencionalmente para reutilización en Día 05 y siguientes.

## Concerns

- Ninguno. Los tamaños y capas son consistentes con las versiones actuales de las imágenes oficiales.
- El inspect muestra 4 capas en `RootFS.Layers` aunque `docker history` muestra 10 instrucciones; es lo esperado porque las instrucciones `ENV` y `CMD` no generan capa de datos.
