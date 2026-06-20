# Día 09 · Práctica — Comandos de variables de entorno

> Parte del [Día 09 — Configuración y variables de entorno](../readme.md)

Aquí tienes los comandos del día listos para copiar y ejecutar. Asegúrate de tener la imagen de la app Flask construida antes de empezar (ver Día 06).

---

## Paso previo: construir la imagen (si no la tienes)

```bash
# Desde la carpeta 06_Dockerfile_A_Fondo/practica/
docker build -t mi_app_flask:v1 /ruta/a/06_Dockerfile_A_Fondo/practica/
```

---

## 1. Pasar variables de entorno con `-e`

```bash
# Arrancar el contenedor sobreescribiendo el puerto por defecto
docker run -d \
  -p 8080:8080 \
  -e PORT=8080 \
  --name flask_e \
  mi_app_flask:v1

# Comprobar que responde en el nuevo puerto
curl localhost:8080

# Limpieza
docker rm -f flask_e
```

Pasar varias variables a la vez:

```bash
docker run -d \
  -p 9000:9000 \
  -e PORT=9000 \
  -e FLASK_DEBUG=1 \
  --name flask_multi \
  mi_app_flask:v1

curl localhost:9000

docker rm -f flask_multi
```

---

## 2. Pasar variables con `--env-file`

Primero crea el archivo `.env` (cópialo de `.env.example` y edítalo):

```bash
# Desde la carpeta practica/
cp .env.example .env
# Edita .env con tus valores: PORT=8080, etc.
```

Luego arranca el contenedor apuntando al archivo:

```bash
docker run -d \
  -p 8080:8080 \
  --env-file .env \
  --name flask_envfile \
  mi_app_flask:v1

# Comprobar
curl localhost:8080
```

---

## 3. Inspeccionar las variables de entorno del contenedor

```bash
# Ver TODAS las variables que ve el proceso del contenedor
docker exec flask_envfile env
```

Salida esperada (ejemplo):

```text
PATH=/usr/local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
HOSTNAME=a1b2c3d4e5f6
PORT=8080
FLASK_DEBUG=1
POSTGRES_USER=
POSTGRES_PASSWORD=
...
```

Filtrar solo las que te interesan:

```bash
# Ver solo las variables relacionadas con Postgres
docker exec flask_envfile env | grep POSTGRES

# Ver solo el puerto
docker exec flask_envfile env | grep PORT
```

---

## 4. Advertencia: `docker inspect` revela las variables

Ten en cuenta que cualquier persona con acceso al socket de Docker puede ver las variables de entorno del contenedor:

```bash
# Inspeccionar el contenedor — muestra las variables en texto plano
docker inspect flask_envfile

# Filtrar directamente la sección "Env"
docker inspect flask_envfile --format '{{range .Config.Env}}{{println .}}{{end}}'
```

Salida (ejemplo con contraseña ficticia):

```text
PORT=8080
FLASK_DEBUG=1
POSTGRES_PASSWORD=mi_contraseña_secreta   ← visible en texto plano
...
```

> Para secretos de producción (contraseñas reales, tokens), usa Docker Secrets (Día 19).

---

## 5. Limpieza final

```bash
docker rm -f flask_envfile
# Borra el .env local (no lo subas al repo)
rm .env
```

---

## Referencia rápida

| Qué quieres hacer | Comando |
|-------------------|---------|
| Pasar una variable | `docker run -e NOMBRE=valor ...` |
| Pasar un fichero de variables | `docker run --env-file .env ...` |
| Ver variables del contenedor | `docker exec <contenedor> env` |
| Ver variables via inspect | `docker inspect <contenedor> --format '{{range .Config.Env}}{{println .}}{{end}}'` |
