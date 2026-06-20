# Task 7 Report — Día 06: Dockerfile a Fondo

## Archivos creados / editados

| Archivo | Acción |
|---|---|
| `06_Dockerfile_A_Fondo/readme.md` | Reescrito (era placeholder de 3 líneas) |
| `06_Dockerfile_A_Fondo/practica/app.py` | Creado |
| `06_Dockerfile_A_Fondo/practica/requirements.txt` | Creado |
| `06_Dockerfile_A_Fondo/practica/Dockerfile` | Creado |
| `06_Dockerfile_A_Fondo/practica/.dockerignore` | Creado |
| `06_Dockerfile_A_Fondo/reto.md` | Creado |

## Versión de Flask usada

`flask==3.1.1` (última versión estable disponible a fecha de build). Dependencias instaladas automáticamente: blinker 1.9.0, click 8.4.1, itsdangerous 2.2.0, jinja2 3.1.6, markupsafe 3.0.3, werkzeug 3.1.8.

## Comandos ejecutados y salida real

### Build de la imagen

```
cd 06_Dockerfile_A_Fondo/practica/
docker build -t dia06-app .
```

Salida relevante (capas):
```
#5 FROM docker.io/library/python:3.12-slim  → CACHED (imagen ya local)
#6 WORKDIR /app                              → CACHED
#7 COPY requirements.txt .                  → DONE
#8 RUN pip install --no-cache-dir ...       → DONE 3.4s
   Successfully installed flask-3.1.1 + deps
#9 COPY . .                                 → DONE
#10 exporting to image                      → DONE
```

Build completado sin errores.

### Run y curl del endpoint principal

```
docker run --rm -d --name dia06 -p 5001:5000 dia06-app
curl -s localhost:5001
```

Salida real:
```json
{"mensaje":"¡Hola desde Docker! App Flask — Día 06"}
```

### Prueba del reto (endpoint /salud)

Se construyó una imagen temporal `dia06-reto` en `/tmp/dia06reto/` con `app.py` modificado (añadido `@app.route("/salud")`):

```
docker build -t dia06-reto .
docker run --rm -d --name dia06reto -p 5001:5000 dia06-reto
curl -s localhost:5001
curl -s localhost:5001/salud
```

Salidas:
```json
{"mensaje":"¡Hola desde Docker! App Flask — Día 06"}
{"status":"ok"}
```

Ambos endpoints correctos.

### Limpieza

```
docker rm -f dia06reto
docker rmi dia06-reto
docker rm -f dia06      (ya se había eliminado con --rm)
docker rmi dia06-app
```

`python:3.12-slim` no se tocó (imagen: d764629ce0dd, 205 MB).

## Colisión de puerto AirPlay (Mac)

El puerto 5000 está ocupado en este Mac por AirPlay Receiver (Control Center). `curl localhost:5000` no conecta con el contenedor Flask. Se verificó publicando en el puerto 5001 del host (`-p 5001:5000`). El readme y el reto documentan este comportamiento con una nota explícita y los pasos para desactivar AirPlay en Ajustes del Sistema.

## Decisiones tomadas

- **`jsonify` en lugar de texto plano**: devuelve JSON desde el primer día, coherente con la arquitectura API que usará la app cuando se conecte a PostgreSQL en el Día 12.
- **`PORT` como `ENV`**: permite sobreescribir el puerto en tiempo de ejecución con `-e PORT=8080` sin reconstruir la imagen. La app lo lee con `os.environ.get("PORT", 5000)`.
- **`requirements.txt` con versión fijada**: `flask==3.1.1` asegura reproducibilidad. Las versiones de las dependencias transitivas las resuelve pip en el build pero no se fijan (no se genera `requirements.lock`; ese patrón se introduce en días posteriores cuando la app sea más compleja).
- **Truco de caché explicado con diagrama**: es uno de los conceptos más prácticos del día y tiene impacto real en el workflow diario.
- **Imagen temporal para el reto**: la prueba del reto se hizo en `/tmp` con una imagen diferente (`dia06-reto`) para no modificar los ficheros de `practica/`, que están documentados en el readme tal como los entregará el alumno.

## Concerns

Ninguno. Todo funciona localmente. La imagen `python:3.12-slim` estaba ya en caché (no hubo descarga de red). Flask 3.1.1 instala correctamente con pip en el entorno ARM64 (M-series Mac) sin ninguna advertencia sobre la arquitectura.
