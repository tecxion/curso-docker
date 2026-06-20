# Día 07 — Volúmenes y persistencia

Ayer construiste una imagen Docker y levantaste tu primera app Flask. Hoy respondemos una pregunta fundamental: **¿qué pasa con los datos cuando borras un contenedor?** La respuesta corta es que se pierden. La respuesta larga, y el remedio, es lo que aprenderás hoy.

---

## Por qué los datos desaparecen

Cuando arrancas un contenedor, Docker apila varias capas de solo lectura (las de la imagen) y añade encima una **capa de escritura efímera** que solo existe mientras el contenedor vive.

```text
┌──────────────────────────────────────┐
│  Capa de escritura (efímera)         │  ← aquí van tus cambios en tiempo de ejecución
├──────────────────────────────────────┤
│  Capa 3: COPY . .  (solo lectura)    │
├──────────────────────────────────────┤
│  Capa 2: RUN pip install ...         │
├──────────────────────────────────────┤
│  Capa 1: FROM python:3.12-slim       │
└──────────────────────────────────────┘
```

En cuanto ejecutas `docker rm`, esa capa de escritura desaparece con el contenedor. Todo lo que escribiste dentro (logs, subidas de ficheros, datos de una base de datos) se va con él.

**Solución:** sacar el almacenamiento fuera del contenedor, a un punto de montaje que sobreviva a su ciclo de vida. Docker ofrece tres mecanismos para esto.

---

## Los tres tipos de almacenamiento persistente

| Tipo | Dónde vive el dato | Cuándo usarlo |
|---|---|---|
| **Named volume** | Gestionado por Docker (`/var/lib/docker/volumes/`) | Datos de producción: bases de datos, uploads, cachés |
| **Bind mount** | Cualquier ruta del sistema host que elijas | Desarrollo: montar el código fuente para ver cambios en vivo |
| **tmpfs** | Solo en memoria RAM del host (nunca en disco) | Secretos temporales, datos sensibles que no deben persistir ni en disco |

### Named volumes

- Docker los crea y gestiona. Tú solo les das un nombre.
- El dato vive aunque borres el contenedor, la imagen, e incluso Docker Desktop.
- Son portables entre sistemas (puedes hacer backup con `docker run --volumes-from`).
- **Ideal para bases de datos** (PostgreSQL llega en el Día 10; ya sabrás montarlo).

### Bind mounts

- Tú eliges la ruta del host. Docker la monta dentro del contenedor.
- Cambios en el host se ven inmediatamente dentro del contenedor, y viceversa.
- Dependen de la estructura de directorios de tu máquina: menos portables.
- **Ideal para desarrollo**: montas tu carpeta de código y el servidor recarga sin reconstruir la imagen.

### tmpfs

- Existe solo en RAM. Si el contenedor se para o el host se reinicia, el dato se pierde.
- No deja rastro en disco: útil para tokens, contraseñas en vuelo, caches que no deben persistir.

```text
  HOST                          CONTENEDOR
  ──────────────────────────────────────────────────────
  /var/lib/docker/volumes/      ←── named volume ──→  /data
  /home/usuario/mi-proyecto     ←── bind mount   ──→  /app
  (RAM)                         ←── tmpfs         ──→  /tmp/secrets
```

---

## Sintaxis: `-v` vs `--mount`

Docker admite dos formas de declarar un montaje. Ambas hacen lo mismo; `--mount` es más verbosa pero también más legible y menos propensa a errores.

### Named volume con `-v`

```bash
# Formato: -v nombre_volumen:ruta_dentro_del_contenedor
docker run -v mis_datos:/data ubuntu
```

### Named volume con `--mount` (recomendado)

```bash
# Cada clave se declara explícitamente: type, source, target
docker run --mount type=volume,source=mis_datos,target=/data ubuntu
```

### Bind mount con `-v`

```bash
# Formato: -v ruta_host:ruta_contenedor[:opciones]
docker run -v /home/usuario/proyecto:/app ubuntu

# Con la ruta actual del shell (muy útil en desarrollo):
docker run -v $(pwd):/app ubuntu
```

### Bind mount con `--mount`

```bash
# type=bind; source debe ser ruta absoluta
docker run --mount type=bind,source="$(pwd)",target=/app ubuntu
```

### tmpfs con `--mount`

```bash
docker run --mount type=tmpfs,target=/tmp/secrets ubuntu
```

> **Nota:** con `-v`, si el volumen no existe, Docker lo crea automáticamente. Con `--mount`, el comportamiento es idéntico. La diferencia principal es legibilidad y que `--mount` te obliga a ser explícito sobre el tipo, evitando confundir una ruta con un nombre de volumen.

---

## Gestión de named volumes con la CLI

```bash
# Crear un volumen con nombre
docker volume create mis_datos

# Listar todos los volúmenes
docker volume ls

# Ver detalles: dónde vive en disco, cuándo se creó, qué contenedores lo usan
docker volume inspect mis_datos

# Borrar un volumen (debe estar sin usar)
docker volume rm mis_datos

# Borrar todos los volúmenes que no usa ningún contenedor (cuidado)
docker volume prune
```

Ejemplo real de `docker volume inspect`:

```text
[
    {
        "CreatedAt": "2026-06-19T10:00:00Z",
        "Driver": "local",
        "Labels": {},
        "Mountpoint": "/var/lib/docker/volumes/mis_datos/_data",
        "Name": "mis_datos",
        "Options": {},
        "Scope": "local"
    }
]
```

El campo `Mountpoint` indica dónde guarda Docker los ficheros en el host. En Mac con Docker Desktop, esta ruta vive dentro de la VM de Linux que corre el daemon, no en tu sistema de ficheros visible directamente.

---

## Ejemplo guiado: persistir un fichero entre dos contenedores distintos

Este ejemplo demuestra el concepto central del día: **los datos sobreviven al contenedor**.

```bash
# Paso 1 — Crear el volumen
docker volume create demo_dia07

# Paso 2 — Arrancar un contenedor, escribir un fichero y salir
#   --rm: el contenedor se borra automáticamente al terminar
#   busybox: imagen ultraligera con shell, ideal para pruebas rápidas
docker run --rm -v demo_dia07:/datos busybox sh -c 'echo "Hola desde el contenedor 1" > /datos/mensaje.txt'

# El contenedor ya no existe (--rm lo borró), pero el volumen sigue vivo:
docker volume ls
# DRIVER    VOLUME NAME
# local     demo_dia07

# Paso 3 — Arrancar un SEGUNDO contenedor distinto y leer el mismo fichero
docker run --rm -v demo_dia07:/datos busybox cat /datos/mensaje.txt
# Salida: Hola desde el contenedor 1

# El dato persiste aunque el contenedor que lo escribió haya sido destruido.

# Limpieza
docker volume rm demo_dia07
```

---

## ¿Cuándo usar bind mount y cuándo named volume?

| Situación | Mecanismo recomendado | Por qué |
|---|---|---|
| Desarrollo local: quieres editar código y ver cambios sin reconstruir la imagen | **Bind mount** | Acceso directo a tus ficheros del host |
| Base de datos PostgreSQL en producción | **Named volume** | Docker gestiona el ciclo de vida; no depende de rutas del host |
| Archivos de configuración que controlas en Git | **Bind mount** | Están en tu repo; el contenedor los lee del host |
| Datos de usuario (uploads, avatares) | **Named volume** | Persistentes, portables, fáciles de hacer backup |
| Secretos en memoria que no deben tocarse disco | **tmpfs** | Se pierden al reiniciar, que es exactamente lo que quieres |
| Servir HTML/CSS estático en desarrollo | **Bind mount** | Recargas el navegador y ya; sin rebuild |

---

## Docker Desktop: la pestaña Volumes

Si usas Docker Desktop (recomendado en Mac/Windows), tienes una interfaz gráfica para los volúmenes:

1. Abre Docker Desktop.
2. Ve a la pestaña **Volumes** en el panel izquierdo.
3. Verás todos tus named volumes, cuándo se crearon y qué espacio ocupan.
4. Puedes explorar el contenido de un volumen sin arrancar ningún contenedor: haz clic sobre él y usa el explorador de ficheros integrado.
5. Desde ahí también puedes borrar volúmenes con un clic.

Es muy útil para inspeccionar si los datos de tu app se están guardando correctamente durante el desarrollo.

---

## Resumen

- Los contenedores son **efímeros**: todo lo que escriben en su sistema de ficheros desaparece al borrarlos.
- Para persistir datos usa uno de los tres mecanismos: **named volume** (Docker lo gestiona), **bind mount** (tú eliges la ruta) o **tmpfs** (solo RAM).
- Usa **named volumes** para bases de datos y datos de producción; **bind mounts** para código en desarrollo.
- La sintaxis `--mount` es más explícita y menos propensa a errores que `-v`.
- `docker volume create/ls/inspect/rm` es tu kit de herramientas para gestionar volúmenes.

Mañana conectaremos contenedores entre sí para que la app Flask pueda hablar con PostgreSQL sin exponer puertos al exterior.

---

[Día 08 — Redes](../08_Redes/)
