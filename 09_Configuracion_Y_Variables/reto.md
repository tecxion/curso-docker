# Día 09 — Reto: cambia el puerto de la app Flask con un archivo `.env`

## Enunciado

La app Flask del curso ya sabe leer el puerto desde la variable de entorno `PORT`. Tu misión es demostrarlo sin tocar el código ni reconstruir la imagen: solo usando un archivo `.env`.

### Lo que tienes que hacer

1. Crea un archivo `.env` (en cualquier carpeta de trabajo) con este contenido:

   ```ini
   PORT=8000
   ```

2. Arranca un contenedor de la app Flask pasando ese archivo con `--env-file` y publicando el puerto 8000:

   ```bash
   docker run -d \
     -p 8000:8000 \
     --env-file .env \
     --name flask_reto \
     mi_app_flask:v1
   ```

3. Comprueba que la app responde en el puerto 8000:

   ```bash
   curl localhost:8000
   ```

4. Verifica que el contenedor realmente tiene `PORT=8000`:

   ```bash
   docker exec flask_reto env | grep PORT
   ```

5. Limpia el contenedor y el archivo `.env` temporal:

   ```bash
   docker rm -f flask_reto
   rm .env
   ```

### Criterios de éxito

- `curl localhost:8000` devuelve el JSON de la app (no un error de conexión).
- `docker exec flask_reto env | grep PORT` muestra `PORT=8000`.
- No has modificado `app.py` ni el `Dockerfile`.
- No hay ningún `.env` con valores reales en el repositorio (solo `.env.example`).

---

<details>
<summary>Solución</summary>

### Contenido del `.env`

```ini
PORT=8000
```

### Comandos completos

```bash
# 1. Asegurarse de que la imagen existe
#    (construirla desde la carpeta del Día 06 si hace falta)
docker build -t mi_app_flask:v1 \
  /ruta/a/06_Dockerfile_A_Fondo/practica/

# 2. Crear el archivo .env temporal
cat > .env << 'EOF'
PORT=8000
EOF

# 3. Arrancar el contenedor con --env-file
docker run -d \
  -p 8000:8000 \
  --env-file .env \
  --name flask_reto \
  mi_app_flask:v1

# 4. Verificar que la app responde en el puerto 8000
curl localhost:8000
# Salida esperada:
# {"mensaje":"¡Hola desde Docker! App Flask — Día 06"}

# 5. Verificar que el contenedor tiene PORT=8000
docker exec flask_reto env | grep PORT
# Salida esperada:
# PORT=8000

# 6. Limpieza
docker rm -f flask_reto
rm .env
```

### Por qué funciona

El `Dockerfile` de la app tiene `ENV PORT=5000`, que hornea el puerto 5000 como valor por defecto en la imagen. Cuando arrancas con `--env-file .env` y ese archivo contiene `PORT=8000`, Docker inyecta esa variable en el contenedor **sobreescribiendo** el valor del Dockerfile. El proceso Python lee `os.environ.get("PORT", 5000)` y obtiene `8000`, así que escucha en ese puerto.

```text
Dockerfile:        ENV PORT=5000   (valor por defecto en la imagen)
         ↓
docker run --env-file .env   →   PORT=8000 en el contenedor   ← gana
         ↓
app.py:  port = int(os.environ.get("PORT", 5000))  →  port = 8000
```

</details>

---

[Volver al readme del día](readme.md) | [Día 10 — Bases de datos en contenedores](../10_Bases_De_Datos/)
