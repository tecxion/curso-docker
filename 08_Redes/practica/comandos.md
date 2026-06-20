# Día 08 · Práctica — Redes

> Parte del [Día 08 — Redes](../readme.md)

En esta práctica vas a crear una red personalizada, levantar dos contenedores en ella y demostrar que se comunican por nombre de servicio gracias al DNS interno de Docker.

---

## Parte A — Explorar las redes que ya existen

Antes de crear nada, mira qué redes crea Docker por defecto:

```bash
docker network ls
```

```text
NETWORK ID     NAME      DRIVER    SCOPE
a1b2c3d4e5f6   bridge    bridge    local
b2c3d4e5f6a1   host      host      local
c3d4e5f6a1b2   none      null      local
```

Estas tres redes (`bridge`, `host`, `none`) las crea Docker al instalarse y nunca desaparecen. Son las redes base de los tres drivers.

Inspecciona la red bridge por defecto para ver qué contenedores tiene conectados (probablemente ninguno ahora mismo):

```bash
docker network inspect bridge
```

La sección `Containers` estará vacía si no tienes contenedores corriendo.

---

## Parte B — Crear una red personalizada

```bash
# Crear la red del día (driver bridge, con DNS interno activado)
docker network create dia08net
```

Comprueba que aparece en el listado:

```bash
docker network ls
```

```text
NETWORK ID     NAME       DRIVER    SCOPE
a1b2c3d4e5f6   bridge     bridge    local
d4e5f6a1b2c3   dia08net   bridge    local   ← tu nueva red
b2c3d4e5f6a1   host       host      local
c3d4e5f6a1b2   none       null      local
```

---

## Parte C — Levantar dos contenedores en la red personalizada

Arranca un servidor nginx. No publicamos ningún puerto al host (`-p`): este contenedor solo será accesible desde dentro de la red `dia08net`.

```bash
# -d: modo detached (en segundo plano)
# --name web: le damos un nombre — este nombre será el hostname DNS
# --network dia08net: lo conectamos a nuestra red
docker run -d --name web --network dia08net nginx
```

Arranca un segundo contenedor que actuará como cliente. Usamos `nginx:alpine` (tiene `sh`) para poder ejecutar comandos interactivos:

```bash
# --name cliente: nombre del contenedor cliente
# --network dia08net: misma red que "web" → pueden verse por nombre
docker run -d --name cliente --network dia08net nginx:alpine
```

Verifica que ambos están corriendo:

```bash
docker ps
```

```text
CONTAINER ID   IMAGE          COMMAND                  CREATED        STATUS        NAMES
aabbccdd1122   nginx:alpine   "/docker-entrypoint.…"   5 seconds ago  Up 4 seconds  cliente
eeff00112233   nginx          "/docker-entrypoint.…"   15 seconds ago Up 14 seconds web
```

---

## Parte D — Demostrar la resolución por nombre (DNS interno)

Desde el contenedor `cliente`, haz una petición HTTP al contenedor `web` usando solo su nombre:

```bash
# docker exec: ejecutar un comando dentro de un contenedor ya arrancado
# -it cliente: el contenedor destino
# curl -s http://web: curl al contenedor "web" por nombre (sin IP)
docker exec -it cliente curl -s http://web
```

Deberías ver el HTML de bienvenida de nginx:

```text
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
</head>
<body>
<h1>Welcome to nginx!</h1>
<p>If you see this page, the nginx web server is successfully installed and
working. Further configuration is required.</p>
...
</html>
```

Docker resolvió `web` a la IP interna del contenedor automáticamente. No necesitaste saber qué IP tenía.

### Ver la IP real (opcional)

Si tienes curiosidad por ver la IP que Docker asignó:

```bash
docker network inspect dia08net
```

Busca la sección `Containers`. Verás algo así:

```text
"Containers": {
    "aabbccdd...": {
        "Name": "cliente",
        "IPv4Address": "172.18.0.3/16",
        ...
    },
    "eeff0011...": {
        "Name": "web",
        "IPv4Address": "172.18.0.2/16",
        ...
    }
}
```

El DNS interno mapea `web` → `172.18.0.2` (o la IP que le haya tocado). Tú solo usas el nombre.

---

## Parte E — Contraste: la red bridge por defecto NO resuelve por nombre

Arranca un contenedor en la red por defecto (sin `--network`):

```bash
docker run -d --name web_default nginx
```

Desde otro contenedor también en la red por defecto, intenta resolver por nombre:

```bash
docker run --rm curlimages/curl curl -s http://web_default
```

```text
curl: (6) Could not resolve host: web_default
```

El nombre no resuelve. Esta es la diferencia crítica entre la red bridge por defecto y una red personalizada.

Limpia este contenedor:

```bash
docker rm -f web_default
```

---

## Parte F — Conectar un contenedor existente a una red adicional

Un contenedor puede estar en varias redes a la vez. Esto es útil cuando tienes una red de "frontend" y una de "backend":

```bash
# Crear una segunda red
docker network create dia08net_extra

# Conectar el contenedor "web" a la red extra (sin pararlo)
docker network connect dia08net_extra web

# Desconectarlo (también en caliente)
docker network disconnect dia08net_extra web

# Borrar la red extra
docker network rm dia08net_extra
```

---

## Limpieza final

```bash
# Borrar los contenedores del día
docker rm -f web cliente

# Borrar la red
docker network rm dia08net
```

Verifica que no queda nada:

```bash
docker network ls
docker ps -a
```

---

[Volver al readme del día](../readme.md) | [Día 09 — Configuración y variables de entorno](../../09_Configuracion_Y_Variables/)
