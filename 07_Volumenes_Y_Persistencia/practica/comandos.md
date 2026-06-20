# Día 07 · Práctica — Volúmenes y persistencia

> Parte del [Día 07 — Volúmenes y persistencia](../readme.md)

Aquí practicamos los dos casos de uso principales: **named volumes** para comprobar que los datos sobreviven al ciclo de vida del contenedor, y **bind mounts** para montar una carpeta local del host.

---

## Parte A — Named volume: datos que sobreviven al contenedor

### Paso 1: crear el volumen

```bash
docker volume create mis_notas
```

Verifica que existe:

```bash
docker volume ls
```

```text
DRIVER    VOLUME NAME
local     mis_notas
```

### Paso 2: arrancar un contenedor, escribir datos y destruirlo

```bash
# Arrancamos un contenedor con busybox (imagen mínima con shell)
# --rm lo borra automáticamente al salir
# -v mis_notas:/notas monta el volumen en /notas dentro del contenedor
docker run --rm -v mis_notas:/notas busybox sh -c 'echo "Nota del contenedor 1 — $(date)" > /notas/registro.txt && cat /notas/registro.txt'
```

Verás algo así:

```text
Nota del contenedor 1 — Thu Jun 19 10:00:00 UTC 2026
```

El contenedor se ha destruido (`--rm`), pero el volumen sigue vivo. Compruébalo:

```bash
docker volume ls
```

```text
DRIVER    VOLUME NAME
local     mis_notas
```

### Paso 3: recrear un contenedor diferente y leer los mismos datos

```bash
# Este es un contenedor completamente nuevo, no tiene nada en común con el anterior
# excepto que monta el mismo volumen mis_notas
docker run --rm -v mis_notas:/notas busybox cat /notas/registro.txt
```

Salida — los mismos datos que escribimos antes:

```text
Nota del contenedor 1 — Thu Jun 19 10:00:00 UTC 2026
```

Los datos persisten porque viven en el volumen, no en el contenedor.

### Paso 4: añadir más datos desde un tercer contenedor

```bash
docker run --rm -v mis_notas:/notas busybox sh -c 'echo "Nota del contenedor 3 — $(date)" >> /notas/registro.txt'

# Ahora leemos todo el fichero
docker run --rm -v mis_notas:/notas busybox cat /notas/registro.txt
```

```text
Nota del contenedor 1 — Thu Jun 19 10:00:00 UTC 2026
Nota del contenedor 3 — Thu Jun 19 10:01:00 UTC 2026
```

Tres contenedores distintos han escrito y leído el mismo fichero. Eso es la persistencia con named volumes.

### Inspeccionar el volumen

```bash
docker volume inspect mis_notas
```

```text
[
    {
        "CreatedAt": "2026-06-19T10:00:00Z",
        "Driver": "local",
        "Labels": {},
        "Mountpoint": "/var/lib/docker/volumes/mis_notas/_data",
        "Name": "mis_notas",
        "Options": {},
        "Scope": "local"
    }
]
```

### Limpieza de la Parte A

```bash
docker volume rm mis_notas
```

---

## Parte B — Bind mount: montar una carpeta local del host

En este ejemplo creamos un fichero HTML en nuestro sistema local y lo servimos con nginx sin copiar nada dentro de la imagen.

### Paso 1: crear la carpeta y el fichero en el host

```bash
mkdir -p /tmp/dia07_web
echo "<h1>Hola desde bind mount — Día 07</h1>" > /tmp/dia07_web/index.html
```

### Paso 2: arrancar nginx montando la carpeta

```bash
# type=bind → bind mount
# source → ruta absoluta en el host
# target → ruta dentro del contenedor donde nginx espera el HTML
# readonly → el contenedor solo puede leer, no modificar tus ficheros
docker run --rm -d \
  --name nginx_dia07 \
  --mount type=bind,source=/tmp/dia07_web,target=/usr/share/nginx/html,readonly \
  -p 8080:80 \
  nginx:alpine
```

### Paso 3: verificar que nginx sirve tu HTML

```bash
curl http://localhost:8080
```

```text
<h1>Hola desde bind mount — Día 07</h1>
```

### Paso 4: modificar el fichero en el host y comprobar el cambio en vivo

```bash
echo "<h1>Actualizado en vivo — sin rebuild</h1>" > /tmp/dia07_web/index.html

curl http://localhost:8080
```

```text
<h1>Actualizado en vivo — sin rebuild</h1>
```

El cambio es inmediato. Esto es exactamente lo que hace un desarrollador cuando monta el código fuente con bind mount: edita en su editor favorito y el servidor lo recoge sin reconstruir la imagen.

### Limpieza de la Parte B

```bash
docker rm -f nginx_dia07
rm -rf /tmp/dia07_web
```

---

## Resumen de diferencias que acabas de ver

| | Named volume | Bind mount |
|---|---|---|
| Crear | `docker volume create` | Carpeta en tu disco |
| Ruta en host | Gestionada por Docker | Tú la eliges |
| Sobrevive al contenedor | Sí | Sí (es tu disco) |
| Portabilidad | Alta | Baja (depende de la ruta del host) |
| Caso de uso típico | Base de datos, uploads | Código en desarrollo, configs |

---

[Volver al readme del día](../readme.md) | [Día 08 — Redes](../../08_Redes/)
