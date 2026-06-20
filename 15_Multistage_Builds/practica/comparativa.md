# Día 15 · Práctica — Comparativa de tamaños

> Parte del [Día 15 — Multi-stage builds](../readme.md)

Tamaños medidos en este Mac (arquitectura ARM64, Docker 29.5.3) tras construir las dos
imágenes de la práctica.

## Comando para obtener los datos

```bash
# Construir las dos imágenes (desde la carpeta practica/)
docker build -f Dockerfile.singlestage -t dia15-single .
docker build -f Dockerfile.multistage  -t dia15-multi  .

# Ver los tamaños comparados
docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}" | grep dia15
```

## Resultados

| Imagen           | Estrategia         | Tamaño  | Contiene `gcc` |
|------------------|--------------------|---------|----------------|
| `dia15-single`   | Una sola etapa     | 663 MB  | Sí             |
| `dia15-multi`    | Multi-stage build  | 235 MB  | No             |

**Ahorro: ~428 MB (~65 % menos)** con el mismo código y las mismas dependencias Python.

## Verificar que gcc no está en la imagen final

```bash
# Debe devolver "sh: 1: gcc: not found" (código de salida 127)
docker run --rm dia15-multi sh -c 'gcc --version'
```

## Inspeccionar las capas de cada imagen

```bash
# Ver qué capas añadió cada instrucción del Dockerfile
docker history dia15-single
docker history dia15-multi
```

## Limpiar las imágenes después de practicar

```bash
docker rmi dia15-single dia15-multi
docker image prune -f   # elimina capas intermedias huérfanas
```
