# Día 05 — Tu primer Dockerfile

Hasta ahora has descargado imágenes de Docker Hub y has ejecutado contenedores a partir de ellas. Hoy das el siguiente paso: **crear tu propia imagen**. Para eso usamos un fichero llamado `Dockerfile`, que es básicamente una receta que le dice a Docker cómo construirla paso a paso.

---

## ¿Qué es un Dockerfile?

Un `Dockerfile` es un fichero de texto plano que contiene una serie de instrucciones. Cuando ejecutas `docker build`, Docker las lee en orden y va construyendo la imagen capa a capa. Puedes imaginarlo como una lista de ingredientes y pasos de cocina:

```text
Imagen base (ingredientes de partida)
   │
   ▼
Instrucción 1  →  nueva capa
   │
   ▼
Instrucción 2  →  nueva capa
   │
   ▼
...
   │
   ▼
Imagen final (tu imagen lista para usar)
```

Cada instrucción añade una capa. Docker cachea estas capas, así que si solo cambiaste la última instrucción, no tiene que reconstruirlo todo desde cero.

---

## Las instrucciones principales

### `FROM` — imagen base

```dockerfile
FROM python:3.12-slim
```

Todo Dockerfile empieza con `FROM`. Indica sobre qué imagen existente construyes la tuya. En nuestro caso usamos `python:3.12-slim`, que es la imagen oficial de Python 3.12 en su versión "slim" (ligera, sin paquetes innecesarios). Ya la tienes descargada del Día 04.

**Regla:** la primera instrucción (que no sea un comentario) siempre tiene que ser `FROM`.

---

### `WORKDIR` — directorio de trabajo

```dockerfile
WORKDIR /app
```

Le dice a Docker: "a partir de ahora, todos los comandos se ejecutan dentro de `/app`". Si la carpeta no existe, la crea. Es buena práctica no trabajar en la raíz del sistema de ficheros del contenedor.

---

### `COPY` — copiar ficheros al contenedor

```dockerfile
COPY app.py .
```

Copia ficheros desde tu máquina (el "contexto de build") hacia la imagen. En este caso copia `app.py` al directorio de trabajo (`.` significa "aquí mismo", es decir, `/app`).

La sintaxis es:

```dockerfile
COPY <origen_en_tu_máquina>  <destino_en_la_imagen>
```

---

### `RUN` — ejecutar comandos durante la construcción

```dockerfile
RUN pip install flask
```

Ejecuta un comando **en el momento de construir la imagen** (no cuando el contenedor arranca). Se usa para instalar dependencias, crear directorios, modificar permisos, etc. Cada `RUN` crea una nueva capa.

> En nuestro ejemplo de hoy no usamos `RUN` porque el script no tiene dependencias externas. Lo usaremos a partir del Día 06 cuando instalemos Flask.

---

### `CMD` — comando por defecto al arrancar

```dockerfile
CMD ["python", "app.py"]
```

Define qué se ejecuta cuando haces `docker run` sin especificar un comando. Es el "punto de entrada" de tu contenedor. Usamos la forma de lista (JSON array) porque es la forma recomendada; evita que el proceso pase por un shell intermedio.

**Diferencia rápida `RUN` vs `CMD`:**
- `RUN` se ejecuta al **construir** la imagen.
- `CMD` se ejecuta al **arrancar** el contenedor.

---

## El fichero completo de hoy

Puedes verlo en [`practica/Dockerfile`](practica/Dockerfile):

```dockerfile
# Día 05 — Curso de Docker — nuestra primera imagen

# Imagen base: Python 3.12 versión ligera
FROM python:3.12-slim

# Establecemos /app como directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos nuestro script al contenedor
COPY app.py .

# Comando que se ejecutará cuando arranque el contenedor
CMD ["python", "app.py"]
```

Y el script [`practica/app.py`](practica/app.py):

```python
# Día 05 — Curso de Docker — script de ejemplo para nuestra primera imagen

print("¡Hola desde dentro de un contenedor Docker!")
print("Imagen construida con python:3.12-slim")
print("Curso de Docker — Día 05")
```

---

## `docker build` — construir la imagen

Abre un terminal, sitúate dentro de la carpeta `practica/` y ejecuta:

```bash
docker build -t dia05-demo .
```

Desglose del comando:

| Parte | Qué hace |
|---|---|
| `docker build` | Orden para construir una imagen |
| `-t dia05-demo` | Nombre (tag) que le damos a la imagen |
| `.` | El "contexto de build" (ver abajo) |

### ¿Qué es el "contexto de build"?

El `.` al final le dice a Docker: "usa la carpeta actual como contexto". El contexto es el conjunto de ficheros que Docker puede ver durante la construcción. Cuando escribes `COPY app.py .`, Docker busca `app.py` dentro del contexto, no en cualquier parte de tu disco.

Puedes pensar en él como el "sobre" que le envías a Docker con todos los ficheros que necesita para construir la imagen.

> Consejo: no pongas ficheros sensibles (contraseñas, tokens) en la carpeta del contexto. Si crece mucho y quieres excluir ficheros, usa `.dockerignore` (lo veremos en días posteriores).

---

## Ejecutar la imagen creada

```bash
docker run --rm dia05-demo
```

- `--rm` hace que Docker elimine el contenedor automáticamente cuando termine (para no acumular contenedores parados).
- `dia05-demo` es el nombre de la imagen que acabas de construir.

Salida esperada:

```text
¡Hola desde dentro de un contenedor Docker!
Imagen construida con python:3.12-slim
Curso de Docker — Día 05
```

También puedes ver tu nueva imagen en Docker Desktop → pestaña **Images**.

---

## Iterar: cambiar el código → reconstruir → volver a ejecutar

Este es el ciclo de trabajo habitual con Docker:

```text
1. Editas app.py  (o el Dockerfile)
2. docker build -t dia05-demo .
3. docker run --rm dia05-demo
4. Ves el resultado → vuelve al paso 1
```

Gracias a la caché de capas, si solo cambias `app.py` y no el `Dockerfile`, Docker reutiliza las capas anteriores (`FROM`, `WORKDIR`) y solo rehace `COPY` y `CMD`. La reconstrucción es rápida.

Pruébalo: cambia el mensaje de `app.py`, vuelve a hacer `docker build` y observa cómo dice `CACHED` en las primeras capas.

---

## Resumen

| Concepto | Para recordarlo |
|---|---|
| `Dockerfile` | Receta para construir una imagen |
| `FROM` | Imagen base de partida |
| `WORKDIR` | Carpeta de trabajo dentro del contenedor |
| `COPY` | Lleva ficheros de tu máquina a la imagen |
| `RUN` | Ejecuta comandos al construir (instalar deps, etc.) |
| `CMD` | Qué ejecuta el contenedor al arrancar |
| `docker build -t nombre .` | Construye la imagen usando el contexto `.` |
| `docker run --rm nombre` | Ejecuta la imagen y limpia el contenedor al terminar |

Hoy has creado tu primera imagen propia. En el siguiente día profundizaremos en el Dockerfile y haremos nacer la aplicación Flask que acompañará el resto del curso.

---

➡️ [Día 06 — Dockerfile a fondo](../06_Dockerfile_A_Fondo/)
