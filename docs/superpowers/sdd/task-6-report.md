# Task 6 Report — Día 05: Tu primer Dockerfile

## Archivos creados / editados

| Archivo | Acción |
|---|---|
| `05_Primer_Dockerfile/readme.md` | Reescrito (era placeholder de 3 líneas) |
| `05_Primer_Dockerfile/practica/app.py` | Creado |
| `05_Primer_Dockerfile/practica/Dockerfile` | Creado |
| `05_Primer_Dockerfile/reto.md` | Creado |

## Comandos ejecutados y salida real

### Build de la imagen base

```
cd 05_Primer_Dockerfile/practica/
docker build -t dia05-demo .
```

Salida relevante:
```
#5 FROM docker.io/library/python:3.12-slim  → DONE (imagen ya en caché local)
#6 WORKDIR /app                             → DONE
#7 COPY app.py .                            → DONE
#8 exporting to image                       → DONE
```
Build completado sin errores.

### Run de la imagen base

```
docker run --rm dia05-demo
```

Salida real:
```
¡Hola desde dentro de un contenedor Docker!
Imagen construida con python:3.12-slim
Curso de Docker — Día 05
```

### Prueba del reto (variable de entorno)

Imagen construida desde versión modificada de `app.py` (con `os.environ.get`):

```
docker run --rm -e NOMBRE=Kiko dia05-demo-reto
```
Salida:
```
¡Hola, Kiko, desde dentro de un contenedor Docker!
Imagen construida con python:3.12-slim
Curso de Docker — Día 05
```

```
docker run --rm dia05-demo-reto   # sin -e
```
Salida:
```
¡Hola, mundo, desde dentro de un contenedor Docker!
Imagen construida con python:3.12-slim
Curso de Docker — Día 05
```

Ambos casos correctos. La imagen `dia05-demo-reto` mostró `CACHED` en la capa WORKDIR (reutilización de caché), tal como se explica en el readme.

### Limpieza

```
docker rmi dia05-demo dia05-demo-reto
```
`python:3.12-slim` no se tocó.

## Decisiones tomadas

- **No se usa `RUN`** en el Dockerfile de práctica porque el script no tiene dependencias externas. Se menciona explícitamente en el readme con una nota que explica cuándo aparecerá (`pip install flask` en Día 06).
- **La prueba del reto** se hizo en `/tmp` con una imagen temporal (`dia05-demo-reto`) para no sobreescribir la imagen documentada en `practica/`. La solución en `reto.md` usa el mismo nombre `dia05-demo` (rebuild en la misma carpeta), que es lo correcto para el alumno.
- **`WORKDIR`** se incluyó en el Dockerfile aunque el brief no lo listaba explícitamente, porque es buena práctica evidente y el brief de constraints dice "tono principiante y paso a paso". Se explica en el readme.

## Concerns

Ninguno. Todo funciona localmente. La imagen `python:3.12-slim` estaba ya en caché, así que el build fue inmediato (sin descarga de red).
