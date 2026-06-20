# Día 06 — Dockerfile a fondo

En el Día 05 escribiste tu primer `Dockerfile` con cuatro instrucciones básicas. Hoy profundizamos en el resto de instrucciones que usarás a diario, y damos un paso importante: **nace la aplicación web Flask** que será el hilo conductor del curso desde ahora hasta el Día 30. Al terminar tendrás un servidor web corriendo dentro de un contenedor, accesible desde tu navegador.

---

## Instrucciones que añadimos hoy

### `WORKDIR` — directorio de trabajo

```dockerfile
WORKDIR /app
```

Ya lo viste en el Día 05. Lo repetimos porque es la base: todas las instrucciones siguientes (`COPY`, `RUN`, `CMD`) se ejecutan dentro de ese directorio. Si la carpeta no existe, Docker la crea.

---

### `ENV` — variables de entorno

```dockerfile
ENV PORT=5000
```

`ENV` define variables de entorno que estarán disponibles **tanto durante la construcción** como **cuando el contenedor está en marcha**. Puedes leerlas desde tu código:

```python
import os
port = int(os.environ.get("PORT", 5000))
```

También puedes sobreescribirlas en tiempo de ejecución sin reconstruir la imagen:

```bash
docker run -e PORT=8080 dia06-app
```

---

### `ARG` — argumentos de construcción

```dockerfile
ARG VERSION=1.0
```

`ARG` es parecido a `ENV`, pero solo existe **durante el `docker build`**; desaparece cuando el contenedor arranca. Se usa para parametrizar el build:

```bash
docker build --build-arg VERSION=2.0 -t dia06-app .
```

| | `ENV` | `ARG` |
|---|---|---|
| Disponible al construir | Sí | Sí |
| Disponible al ejecutar | **Sí** | No |
| Sobreescribible con `docker run -e` | Sí | No |
| Uso típico | Configuración de la app | Parametrizar el build |

---

### `EXPOSE` — documentar el puerto

```dockerfile
EXPOSE 5000
```

`EXPOSE` **no abre ningún puerto**. Es puramente documental: le indica a quien lee el Dockerfile (o usa `docker inspect`) que el contenedor espera tráfico en ese puerto. El puerto real se publica al hacer `docker run` con la opción `-p`.

```text
EXPOSE 5000    ← "este contenedor escucha en 5000"
               pero el host no ve nada todavía

docker run -p 5000:5000 ...   ← AHORA sí está publicado
```

---

## `ENTRYPOINT` vs `CMD` — la comparativa definitiva

Ambas instrucciones definen qué se ejecuta al arrancar el contenedor, pero se comportan de forma diferente.

```dockerfile
# Solo CMD
CMD ["python", "app.py"]

# Solo ENTRYPOINT
ENTRYPOINT ["python", "app.py"]

# Combinadas (el patrón más flexible)
ENTRYPOINT ["python"]
CMD ["app.py"]
```

| | `CMD` | `ENTRYPOINT` |
|---|---|---|
| Se puede sobreescribir con `docker run imagen <comando>` | **Sí, fácilmente** | No (requiere `--entrypoint`) |
| Uso típico | Comando por defecto, reemplazable | Comando fijo, el contenedor "es" ese programa |
| Con los dos combinados | Actúa como argumentos por defecto | Actúa como ejecutable fijo |
| Ejemplo práctico | `docker run imagen bash` → entra al shell | `docker run imagen bash` → pasa "bash" como argumento a ENTRYPOINT |

**Regla práctica para empezar:** usa solo `CMD` mientras aprendes. Cuando quieras que tu contenedor se comporte como un ejecutable (por ejemplo, `docker run mi-herramienta --help`), entonces combina `ENTRYPOINT` + `CMD`.

> Siempre usa la forma de lista (JSON array): `CMD ["python", "app.py"]`. La forma de cadena (`CMD python app.py`) pasa por un shell intermedio y puede causar problemas con señales de proceso.

---

## `.dockerignore` — no mandes basura al build

Cuando ejecutas `docker build .`, Docker envía al daemon **todo el contenido de la carpeta** como "contexto de build". Si tienes carpetas grandes como `node_modules/`, `.git/` o ficheros con secretos (`.env`), el build se ralentiza y, en el peor caso, metes información sensible en la imagen.

`.dockerignore` funciona exactamente igual que `.gitignore`: una línea por patrón, los ficheros que coincidan se excluyen del contexto.

```text
__pycache__/
*.pyc
.git/
.env
.venv/
```

Beneficios:
- El contexto que Docker envía es más pequeño → build más rápido.
- La caché no se invalida por cambios en ficheros que no afectan a la imagen.
- Tus secretos no acaban dentro de la imagen.

Puedes ver el `.dockerignore` de hoy en [`practica/.dockerignore`](practica/.dockerignore).

---

## Instalar dependencias con `pip install -r requirements.txt`

En el Día 05 no teníamos dependencias externas. Hoy usamos Flask, así que necesitamos instalarla. La forma correcta es usar un fichero `requirements.txt`:

```text
flask==3.1.1
```

Y en el Dockerfile:

```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```

- `--no-cache-dir` evita que pip guarde su caché dentro de la imagen (ahorramos espacio).
- Fijamos la versión (`==3.1.1`) para que el build sea reproducible: la misma imagen hoy y dentro de seis meses.

### El truco de la caché: copia `requirements.txt` antes que el código

Este es uno de los patrones más importantes de Docker:

```dockerfile
# CORRECTO: requirements.txt primero
COPY requirements.txt .          # ← capa A
RUN pip install --no-cache-dir -r requirements.txt   # ← capa B (cara)
COPY . .                         # ← capa C

# INCORRECTO: todo junto
COPY . .                         # ← invalida la caché de pip cada vez que cambias app.py
RUN pip install ...
```

La lógica es: Docker solo rehace una capa si ella o alguna capa anterior cambió. Si copias todo el código junto antes de `pip install`, **cualquier cambio en `app.py`** obliga a reinstalar todas las dependencias. Copiando `requirements.txt` primero, la capa de `pip install` solo se rehace cuando cambia ese fichero.

```text
Cambias app.py:
  COPY requirements.txt  →  CACHED ✓
  RUN pip install        →  CACHED ✓  (ahorra 5-30 segundos)
  COPY . .               →  recalcula (solo este paso)

Cambias requirements.txt:
  COPY requirements.txt  →  recalcula
  RUN pip install        →  recalcula (obligatorio)
  COPY . .               →  recalcula
```

---

## Nace el proyecto: la app Flask

A partir de hoy el curso tiene un hilo conductor: una aplicación web real que iremos ampliando día a día. Hoy es su versión más mínima: un servidor Flask con un único endpoint.

> El código Python está comentado para que lo entiendas sin necesidad de saber Flask de antemano. Si quieres profundizar en Python, consulta el [Curso de Python](https://github.com/tecxion/Curso-Python).

```python
import os
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def saludo():
    return jsonify({"mensaje": "¡Hola desde Docker! App Flask — Día 06"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    # host="0.0.0.0" es obligatorio para que el contenedor sea accesible
    # desde el exterior. Con "127.0.0.1" solo escucharía dentro del contenedor.
    app.run(host="0.0.0.0", port=port)
```

Puedes ver el código completo en [`practica/app.py`](practica/app.py).

---

## El Dockerfile completo de hoy

```dockerfile
# Imagen base: Python 3.12 ligero
FROM python:3.12-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos requirements.txt primero (truco de caché)
COPY requirements.txt .

# Instalamos dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el resto del código
COPY . .

# Variable de entorno para el puerto
ENV PORT=5000

# Documentamos el puerto (no lo abre, solo lo indica)
EXPOSE 5000

# Comando de arranque
CMD ["python", "app.py"]
```

El Dockerfile con todos los comentarios está en [`practica/Dockerfile`](practica/Dockerfile).

---

## Construir y ejecutar la app

Desde la carpeta `practica/`:

```bash
# 1. Construir la imagen
docker build -t dia06-app .

# 2. Arrancar el contenedor en segundo plano
docker run --rm -d --name dia06 -p 5000:5000 dia06-app

# 3. Probar el endpoint
curl localhost:5000
```

Salida esperada:

```text
{"mensaje":"¡Hola desde Docker! App Flask — Día 06"}
```

También puedes abrir `http://localhost:5000` en tu navegador.

> **Nota para usuarios de Mac:** el puerto 5000 puede estar ocupado por el servicio AirPlay Receiver (Control Center → AirPlay). Si `curl localhost:5000` falla o devuelve una respuesta inesperada, prueba a publicar en otro puerto del host:
>
> ```bash
> docker run --rm -d --name dia06 -p 5001:5000 dia06-app
> curl localhost:5001
> ```
>
> El contenedor siempre escucha en 5000 internamente; solo cambia el puerto externo. Para desactivar AirPlay: **Ajustes del Sistema → General → AirDrop y Handoff → desactivar "AirPlay Receiver"**.

### Ver el contenedor en Docker Desktop

Mientras el contenedor está en marcha, abre Docker Desktop → pestaña **Containers**. Verás `dia06` corriendo con el puerto `5000` publicado. Puedes hacer clic en el puerto para abrir el navegador directamente.

### Limpiar al terminar

```bash
docker rm -f dia06
# Opcional: eliminar la imagen
docker rmi dia06-app
# No borres python:3.12-slim, la reutilizaremos en todos los días siguientes
```

---

## Resumen

| Instrucción | Para qué sirve |
|---|---|
| `WORKDIR /app` | Establece el directorio de trabajo |
| `ENV CLAVE=valor` | Variable de entorno disponible en build y en ejecución |
| `ARG CLAVE=valor` | Variable solo disponible durante el build |
| `EXPOSE puerto` | Documenta el puerto que usa el contenedor |
| `CMD [...]` | Comando por defecto al arrancar (sobreescribible) |
| `ENTRYPOINT [...]` | Ejecutable fijo del contenedor |
| `.dockerignore` | Excluye ficheros del contexto de build |
| `COPY requirements.txt .` primero | Aprovecha la caché para no reinstalar dependencias |

La aplicación Flask ya está en marcha. En los próximos días la iremos ampliando: en el Día 12 se conectará a una base de datos PostgreSQL, y en el Día 14 quedará completamente integrada con Docker Compose.

---

➡️ [Día 07 — Volúmenes y persistencia](../07_Volumenes_Y_Persistencia/)
