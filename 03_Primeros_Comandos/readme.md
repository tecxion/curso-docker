# Día 03 — Primeros comandos

Hoy vas a tomar el volante. Ya tienes Docker instalado y viste cómo ejecutar `hello-world`. Ahora aprenderás el ciclo de vida completo de un contenedor y los comandos que usarás todos los días: `run`, `ps`, `stop`, `start`, `logs`, `exec` y `rm`.

---

## 1. Ciclo de vida de un contenedor

Un contenedor no existe en un único estado. Nace, corre, se detiene y se puede borrar. Este es el flujo:

```text
 docker run
     │
     ▼
┌─────────┐   docker stop    ┌─────────┐   docker rm    ┌─────────────┐
│ running │ ───────────────► │ stopped │ ─────────────► │  (borrado)  │
└─────────┘                  └─────────┘                └─────────────┘
     ▲                            │
     │       docker start         │
     └────────────────────────────┘

Estados internos:
  created  → el contenedor existe pero nunca ha arrancado
  running  → está en ejecución
  stopped  → se detuvo (el proceso principal terminó o lo paramos nosotros)
  removed  → ya no existe, solo quedó la imagen
```

> **Clave:** parar un contenedor NO lo borra. Sigue existiendo y puedes volver a arrancarlo. Para liberarlo del disco hay que borrarlo con `docker rm`.

---

## 2. `docker run` — crear y arrancar un contenedor

`docker run` es el comando más importante. Descarga la imagen si no la tienes, crea el contenedor y lo arranca.

```bash
docker run nginx
```

Eso arranca nginx en primer plano (tu terminal queda bloqueada). Para algo útil necesitas conocer los flags:

### Flags esenciales

| Flag | Qué hace |
|------|----------|
| `-d` | Modo **detached** (segundo plano). Tu terminal queda libre. |
| `-it` | Modo **interactivo** con terminal TTY. Para entrar a un contenedor shell. |
| `-p HOST:CONTENEDOR` | **Publica un puerto** del contenedor en tu máquina. |
| `--name` | Asigna un **nombre** al contenedor (si no, Docker inventa uno aleatorio). |
| `-e VARIABLE=valor` | Pasa una **variable de entorno** al contenedor. |
| `--rm` | **Borra automáticamente** el contenedor cuando se detiene. Útil para pruebas rápidas. |

```bash
# Arrancar nginx en segundo plano, con nombre, y publicar el puerto 80 del
# contenedor en el puerto 8080 de tu máquina
docker run -d --name mi_nginx -p 8080:80 nginx

# Arrancar una shell interactiva en Ubuntu (--rm lo borra al salir)
docker run -it --rm ubuntu bash

# Pasar una variable de entorno (ejemplo con PostgreSQL)
docker run -d --name mi_postgres -e POSTGRES_PASSWORD=secreto postgres
```

> **Lectura del flag `-p`:** `HOST:CONTENEDOR`. Es decir, `-p 8080:80` significa "el puerto 8080 de mi Mac apunta al puerto 80 del contenedor".

---

## 3. `docker ps` — ver los contenedores en ejecución

```bash
# Solo los contenedores que están corriendo AHORA
docker ps

# TODOS los contenedores: corriendo, parados, recién creados
docker ps -a
```

Ejemplo de salida de `docker ps`:

```text
CONTAINER ID   IMAGE   COMMAND                  CREATED         STATUS        PORTS                  NAMES
fc476aa6d509   nginx   "/docker-entrypoint.…"   5 seconds ago   Up 4 seconds  0.0.0.0:8080->80/tcp   mi_nginx
```

Columnas importantes:
- **CONTAINER ID** — identificador único (puedes usar los primeros 4 caracteres en lugar del nombre)
- **STATUS** — `Up` = corriendo, `Exited` = parado
- **PORTS** — mapeo de puertos `HOST->CONTENEDOR`
- **NAMES** — el nombre del contenedor

> **Nota:** en tu terminal la columna PORTS puede mostrar también la versión IPv6, así: `0.0.0.0:8080->80/tcp, [::]:8080->80/tcp`. Es lo normal: Docker publica el puerto tanto en IPv4 (`0.0.0.0`) como en IPv6 (`[::]`). Aquí lo abreviamos a la línea IPv4 para que se lea mejor.

---

## 4. `stop`, `start`, `restart` — controlar el ciclo de vida

```bash
# Detener un contenedor (envía SIGTERM y espera 10 s; luego SIGKILL)
docker stop mi_nginx

# Volver a arrancar un contenedor parado
docker start mi_nginx

# Parar y arrancar de nuevo (útil si el proceso se colgó)
docker restart mi_nginx
```

> Después de `docker stop`, el contenedor sigue existiendo. `docker ps -a` lo mostrará con estado `Exited`.

---

## 5. `docker rm` — borrar contenedores

```bash
# Borrar un contenedor PARADO
docker rm mi_nginx

# Forzar el borrado aunque esté corriendo: lo mata con SIGKILL (sin apagado limpio) y lo borra.
# Úsalo solo si el contenedor no responde a "docker stop".
docker rm -f mi_nginx

# Borrar TODOS los contenedores parados de golpe
docker container prune
```

> No puedes borrar un contenedor que está corriendo sin el flag `-f`. Primero para, luego borra (o usa `-f` para hacer las dos cosas).

---

## 6. `docker logs` — ver la salida del contenedor

Los contenedores no tienen ventana. Sus `stdout` y `stderr` los captura Docker y los expone con este comando.

```bash
# Ver todos los logs hasta ahora
docker logs mi_nginx

# Seguir los logs en tiempo real (como tail -f)
docker logs -f mi_nginx

# Ver solo las últimas 20 líneas
docker logs --tail 20 mi_nginx

# Combinar: últimas 20 y seguir desde ahí
docker logs --tail 20 -f mi_nginx
```

---

## 7. `docker exec -it` — entrar a un contenedor en ejecución

`exec` ejecuta un comando dentro de un contenedor que ya está corriendo. Con `-it` obtienes una shell interactiva.

```bash
# Abrir una shell bash dentro del contenedor
docker exec -it mi_nginx bash

# Ejecutar un comando puntual sin abrir shell interactiva
docker exec mi_nginx ls /usr/share/nginx/html

# Ver una variable de entorno dentro del contenedor
docker exec mi_nginx env
```

> Para salir de la shell interactiva, escribe `exit` o pulsa `Ctrl + D`.

---

## 8. Ejemplo guiado — nginx en el navegador

Vamos a levantar un servidor web nginx, verlo en el navegador y limpiarlo. Sigue los pasos uno a uno.

### Paso 1 — Arrancar nginx

```bash
docker run -d --name servidor_web -p 8080:80 nginx
```

Docker descargará la imagen `nginx` si no la tienes (solo la primera vez). Verás un ID largo como respuesta.

### Paso 2 — Comprobar que está corriendo

```bash
docker ps
```

Salida esperada:

```text
CONTAINER ID   IMAGE   COMMAND                  CREATED         STATUS        PORTS                  NAMES
abc123def456   nginx   "/docker-entrypoint.…"   3 seconds ago   Up 2 seconds  0.0.0.0:8080->80/tcp   servidor_web
```

### Paso 3 — Abrirlo en el navegador

Abre tu navegador y ve a: **http://localhost:8080**

Deberías ver la página de bienvenida de nginx:

```text
Welcome to nginx!
If you see this page, the nginx web server is successfully installed...
```

También puedes comprobarlo desde la terminal:

```bash
curl localhost:8080
```

### Paso 4 — Ver los logs

```bash
docker logs servidor_web
```

Verás las trazas de arranque de nginx. Si refrescas el navegador y ejecutas los logs otra vez, aparecerán las peticiones GET.

### Paso 5 — Entrar al contenedor

```bash
docker exec -it servidor_web bash
```

Ahora estás dentro. Puedes explorar:

```bash
# Ver los archivos que sirve nginx
ls /usr/share/nginx/html

# Ver la configuración
cat /etc/nginx/nginx.conf

# Salir
exit
```

### Paso 6 — Parar y borrar

```bash
docker stop servidor_web
docker rm servidor_web
```

Comprueba que no queda nada:

```bash
docker ps -a
```

---

## 9. Paralelismo con Docker Desktop

Cada comando de la CLI tiene su equivalente en la interfaz gráfica de Docker Desktop. Aprende los dos en paralelo para reforzar lo que acabas de ver.

### Ver contenedores en ejecución

| CLI | Docker Desktop |
|-----|----------------|
| `docker ps` | Pestaña **Containers** en la barra lateral izquierda |

En la pestaña **Containers** verás una fila por cada contenedor con su nombre, imagen, estado y puertos publicados. Si el estado es verde y pone "Running", equivale a `Up` en la CLI.

### Ver los logs

| CLI | Docker Desktop |
|-----|----------------|
| `docker logs mi_nginx` | Haz clic en el nombre del contenedor → pestaña **Logs** |

Los logs se muestran en tiempo real. Hay un botón de búsqueda y puedes descargarlos como archivo de texto.

### Abrir una terminal dentro del contenedor

| CLI | Docker Desktop |
|-----|----------------|
| `docker exec -it mi_nginx bash` | Haz clic en el nombre del contenedor → pestaña **Terminal** |

La pestaña **Terminal** abre una shell directamente en el contenedor. Exactamente lo mismo que `exec -it`, pero con interfaz gráfica.

### Parar y borrar un contenedor

| CLI | Docker Desktop |
|-----|----------------|
| `docker stop mi_nginx` | Botón cuadrado ■ (Stop) en la fila del contenedor |
| `docker rm mi_nginx` | Botón de papelera 🗑 en la fila del contenedor (primero páralo) |

> **Consejo para principiantes:** usa Docker Desktop para explorar y entender visualmente. Usa la CLI cuando quieras velocidad o cuando trabajes en un servidor remoto (sin interfaz gráfica). Las dos habilidades son complementarias.

---

## Resumen

Hoy has aprendido:

- El ciclo de vida de un contenedor: `created` → `running` → `stopped` → borrado
- Cómo arrancar contenedores con `docker run` y sus flags principales (`-d`, `-it`, `-p`, `--name`, `-e`, `--rm`)
- Cómo ver, controlar y borrar contenedores (`ps`, `stop`, `start`, `restart`, `rm`)
- Cómo ver los logs con `docker logs` y entrar a un contenedor con `docker exec -it`
- El equivalente visual de cada comando en Docker Desktop

---

**Siguiente paso:** [Día 04 — Imágenes](../04_Imagenes/)
