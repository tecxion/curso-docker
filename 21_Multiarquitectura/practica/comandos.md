# Día 21 · Práctica — Comandos de multiarquitectura

> Parte del [Día 21 — Imágenes multiarquitectura](../readme.md)

---

## Comprobar la arquitectura actual

```bash
# Docker te dice la arquitectura del daemon
docker info --format '{{.Architecture}}'

# El sistema operativo también
uname -m
```

---

## Verificar que tienes buildx

```bash
docker buildx version
```

---

## Listar builders disponibles

```bash
docker buildx ls
```

El builder `default` usa el driver `docker` (solo plataforma local). Para multi-arch necesitas un builder con driver `docker-container`.

---

## Crear un builder nuevo

```bash
# Crear y activar como predeterminado
docker buildx create --name mibuilder --use

# Arrancar y verificar plataformas soportadas
docker buildx inspect --bootstrap
```

---

## Inspeccionar un builder existente

```bash
docker buildx inspect mibuilder
```

---

## Eliminar un builder

```bash
docker buildx rm mibuilder
```

---

## Construir para múltiples plataformas (push al registry)

```bash
# Requiere un registry (Docker Hub o privado)
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t usuario/mi-app:1.0 \
  --push \
  .
```

Con un registry privado local (del [Día 20](../../20_Registries/readme.md)):

```bash
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t localhost:5050/mi-app:1.0 \
  --push \
  .
```

---

## Construir para una sola plataforma (load local)

```bash
# Construir para amd64 y cargar en el daemon local
docker buildx build \
  --platform linux/amd64 \
  -t mi-app:1.0 \
  --load \
  .
```

`--load` solo funciona cuando especificas una única plataforma.

---

## Inspeccionar el manifest de una imagen

```bash
# Imágenes públicas en Docker Hub
docker manifest inspect python:3.12-slim | grep architecture

# Con buildx imagetools (funciona con cualquier registry)
docker buildx imagetools inspect python:3.12-slim
```

Para una imagen propia ya subida al registry:

```bash
docker buildx imagetools inspect usuario/mi-app:1.0
```

---

## Instalar QEMU en Linux (sin Docker Desktop)

En servidores Linux sin Docker Desktop, QEMU no está instalado por defecto. Ejecuta esto una vez:

```bash
docker run --privileged --rm tonistiigi/binfmt --install all
```

Después de reiniciar el servidor, hay que volver a ejecutarlo.

En Mac con Docker Desktop no necesitas este paso: QEMU ya viene incluido.
