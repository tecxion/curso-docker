# Día 06 · Reto — Añadir un endpoint de salud

## Enunciado

La app Flask del Día 06 tiene un único endpoint (`GET /`). Tu reto es añadir un segundo endpoint de "salud":

**`GET /salud`** debe devolver exactamente este JSON:

```json
{"status": "ok"}
```

Después de modificar el código:

1. Reconstruye la imagen con el mismo nombre:
   ```bash
   docker build -t dia06-app .
   ```

2. Arranca el contenedor:
   ```bash
   docker run --rm -d --name dia06 -p 5000:5000 dia06-app
   ```
   *(Si el puerto 5000 está ocupado en Mac por AirPlay, usa `-p 5001:5000` y ajusta el curl.)*

3. Verifica los dos endpoints:
   ```bash
   curl localhost:5000
   curl localhost:5000/salud
   ```

4. Limpia:
   ```bash
   docker rm -f dia06
   ```

---

Los endpoints de "salud" (`/health`, `/salud`, `/ping`) son un patrón habitual en producción: los orquestadores como Docker Swarm o Kubernetes los usan para comprobar que el servicio está vivo antes de enrutar tráfico hacia él. Nuestra app los irá incorporando a medida que avance el curso.

---

<details>
<summary>Solución</summary>

### Cambio en `practica/app.py`

Añade el import de `jsonify` si aún no lo tienes (ya está en la versión del día) y el nuevo endpoint:

```python
@app.route("/salud")
def salud():
    """Endpoint de salud — indica que el servicio está activo."""
    return jsonify({"status": "ok"})
```

El fichero completo quedaría así:

```python
# Día 06 — Curso de Docker — App Flask con endpoint de salud
import os
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def saludo():
    return jsonify({"mensaje": "¡Hola desde Docker! App Flask — Día 06"})

@app.route("/salud")
def salud():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
```

### Build y prueba

```bash
docker build -t dia06-app .
docker run --rm -d --name dia06 -p 5000:5000 dia06-app
curl localhost:5000
# {"mensaje":"¡Hola desde Docker! App Flask — Día 06"}
curl localhost:5000/salud
# {"status":"ok"}
docker rm -f dia06
```

**¿Por qué no hay que reconstruir la imagen entera desde cero?**

Porque `requirements.txt` no cambió. Docker reutiliza la capa de `pip install` gracias al truco de caché explicado en el readme. Solo rehace la capa `COPY . .` y las siguientes.

</details>

---

[Volver al readme del día](readme.md) | [Día 07 — Volúmenes y persistencia](../07_Volumenes_Y_Persistencia/)
