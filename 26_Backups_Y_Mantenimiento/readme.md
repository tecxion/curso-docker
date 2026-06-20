# Día 26 — Backups y mantenimiento

Ya tenemos la app **Flask + PostgreSQL** corriendo en producción, con dominio y
HTTPS (Días 23-25). El sistema funciona. Pero un servicio en producción no se
"termina": se **mantiene**. Y la primera regla del mantenimiento es esta: *si no
tienes copias de seguridad, no tienes datos; tienes datos hasta que algo falle*.

Hoy aprendemos a respaldar los datos correctamente, a restaurarlos cuando hace
falta, a automatizar las copias, a actualizar los contenedores sin romper nada y
a limpiar el disco que, en una Raspberry Pi o un VPS pequeño, se llena antes de
lo que crees.

El proyecto de referencia sigue siendo el del
[Día 14](../14_App_Python_Completa/): `postgres:16`, volumen con nombre `pgdata`,
usuario `alumno`, base de datos `cursodocker` y la tabla `tareas` con 6 filas.

---

## 1. ¿Qué hay que respaldar?

No todo lo que hay en Docker merece una copia de seguridad. La clave es
distinguir entre lo que es **reproducible** y lo que es **irreemplazable**.

| Elemento                     | ¿Backup? | Por qué                                              |
| ---------------------------- | -------- | ---------------------------------------------------- |
| Datos de PostgreSQL (`pgdata`) | ✅ **Sí** | Es tu información real. Si se pierde, no vuelve.    |
| Ficheros subidos por usuarios (otros volúmenes) | ✅ **Sí** | También son datos generados, no reproducibles.    |
| Ficheros `.env` / `.env.prod` | ✅ **Sí** | Contienen credenciales; guárdalos en sitio seguro.  |
| Contenedores                 | ❌ No     | Son efímeros: se recrean con `docker compose up`.   |
| Imágenes                     | ❌ No     | Se reconstruyen o se descargan del registry.        |
| El código fuente             | ❌ No*    | Ya está en tu repositorio Git (esa es su "copia").  |

> \* El código no necesita backup *del servidor* porque vive en Git. Pero los
> **datos** no están en Git: viven solo en el volumen del servidor.

**La idea central:** los contenedores y las imágenes son "ganado, no mascotas".
Si un contenedor muere, lo recreas idéntico en segundos. Lo que **no** puedes
recrear es la base de datos. Por eso el **dato es el activo crítico** y es lo
que protegemos hoy.

---

## 2. Backup de la base de datos con `pg_dump`

La forma correcta de respaldar PostgreSQL **no** es copiar los ficheros del
volumen mientras la base de datos está en marcha. Es usar `pg_dump`, la
herramienta oficial de Postgres para hacer **copias lógicas**.

```bash
docker compose exec db pg_dump -U alumno cursodocker > backup.sql
```

Desglose del comando:

- `docker compose exec db` → ejecuta el comando dentro del contenedor `db`.
- `pg_dump -U alumno cursodocker` → vuelca la base `cursodocker` como usuario `alumno`.
- `> backup.sql` → guarda la salida en un fichero **en el host** (no dentro del
  contenedor). El `>` redirige lo que `pg_dump` escribe por pantalla.

El resultado es un fichero de texto con las sentencias `CREATE TABLE` e `INSERT`
necesarias para reconstruir la base entera.

### ¿Por qué `pg_dump` y no copiar el volumen?

| Método                         | Problema                                                            |
| ------------------------------ | ------------------------------------------------------------------ |
| Copiar `pgdata` con la BD viva | **Inconsistencia**: Postgres puede estar escribiendo a la vez. La copia puede quedar a medias y ser inservible al restaurar. |
| `pg_dump`                      | **Consistente**: hace la copia dentro de una transacción, viendo la base en un instante coherente, aunque haya escrituras. |

`pg_dump` entiende lo que es una base de datos; `tar` solo ve bytes. Para
PostgreSQL **siempre** prefiere `pg_dump`. (El método con `tar` del apartado 4
es para *otros* volúmenes que no sean una base de datos en marcha.)

> 💡 Si no usas Compose, el equivalente con `docker` a secas es:
> `docker exec -t NOMBRE_CONTENEDOR pg_dump -U alumno cursodocker > backup.sql`

---

## 3. Restaurar un backup de PostgreSQL

Restaurar es el camino inverso: en vez de *sacar* SQL con `pg_dump`, *metemos*
el SQL en la base con `psql`.

```bash
docker compose exec -T db psql -U alumno cursodocker < backup.sql
```

Desglose:

- `psql -U alumno cursodocker` → cliente de Postgres conectado a la base.
- `< backup.sql` → le pasa el contenido del fichero por la entrada estándar.
- `-T` → **clave al hacer pipe**: desactiva la asignación de un pseudo-TTY.

### ¿Por qué `-T`?

Por defecto `docker compose exec` reserva un TTY (un terminal interactivo). Pero
cuando redirigimos un fichero con `<`, no hay terminal interactivo: hay un flujo
de datos. Sin `-T`, Docker se queja con `the input device is not a TTY` o corta
la entrada. **`-T` siempre que canalices (`<` o `|`) hacia el contenedor.**

### Flujo completo de restauración

```bash
# 1. (Punto de partida) tenemos un backup.sql hecho con pg_dump
ls -lh backup.sql

# 2. Restauramos sobre la base existente
docker compose exec -T db psql -U alumno cursodocker < backup.sql

# 3. Comprobamos que los datos están de vuelta
docker compose exec db psql -U alumno cursodocker -c "SELECT count(*) FROM tareas;"
#  count
# -------
#      6
# (1 fila)
```

> ⚠️ El backup de `pg_dump` por defecto **no borra** lo que ya hay; añade. Si
> restauras sobre una base que ya tiene datos, puedes acabar con duplicados o
> errores de "ya existe". Para una restauración limpia, parte de una base vacía
> (recrea el volumen con `down -v` y `up -d`, o borra la tabla antes), o usa
> `pg_dump --clean` para que el dump incluya los `DROP` previos.

---

## 4. Backup de un volumen con un contenedor auxiliar

Para volúmenes que **no** son una base de datos en marcha (ficheros subidos,
datos de una app que no tiene su propia herramienta de dump...), el patrón
clásico es: lanzar un contenedor temporal que **monte el volumen** y un
**directorio del host**, y comprimir el contenido con `tar`.

### Hacer la copia

```bash
docker run --rm \
  -v pgdata:/data \
  -v "$(pwd)":/backup \
  alpine \
  tar czf /backup/pgdata.tar.gz -C /data .
```

Qué hace cada parte:

- `--rm` → el contenedor se borra solo al terminar (es de usar y tirar).
- `-v pgdata:/data` → monta el volumen `pgdata` en `/data`.
- `-v "$(pwd)":/backup` → monta el directorio actual del host en `/backup`.
- `alpine` → imagen mínima que ya trae `tar`.
- `tar czf /backup/pgdata.tar.gz -C /data .` → comprime todo `/data` y lo deja
  en `/backup` (es decir, en tu directorio actual del host).

### Restaurar el volumen

El proceso inverso: descomprimir el `.tar.gz` dentro del volumen.

```bash
docker run --rm \
  -v pgdata:/data \
  -v "$(pwd)":/backup \
  alpine \
  sh -c "rm -rf /data/* && tar xzf /backup/pgdata.tar.gz -C /data"
```

> ⚠️ **Para PostgreSQL, prefiere `pg_dump`** (apartados 2 y 3). El `tar` del
> volumen es seguro para datos "estáticos", pero copiar `pgdata` con Postgres
> escribiendo puede dar una copia inconsistente. Si vas a hacer `tar` de
> `pgdata`, **para el contenedor antes** (`docker compose stop db`). El método
> `tar` brilla con volúmenes que no son bases de datos vivas.

---

## 5. Automatizar backups con `cron`

Un backup que hay que recordar hacer a mano no se hace. La solución es un script
que lance la copia y un `cron` que lo ejecute solo, cada día.

En [`practica/backup.sh`](practica/backup.sh) tienes un script listo para usar
que hace el `pg_dump`, lo comprime con `gzip`, y **rota** las copias antiguas
(borra las que tengan más de N días). Lo importante es la idea:

```bash
#!/usr/bin/env bash
set -euo pipefail

# ... variables y pg_dump hacia un fichero con fecha ...

# Rotación: borra los backups con más de 7 días de antigüedad
find "$DIR_BACKUP" -name "*.sql.gz" -mtime +7 -delete
```

### Programarlo con `cron`

Editamos la tabla de tareas programadas del usuario:

```bash
crontab -e
```

Y añadimos una línea (un backup diario a las 3 de la madrugada):

```text
0 3 * * * /home/alumno/cursodocker/26_Backups_Y_Mantenimiento/practica/backup.sh >> /home/alumno/backups/backup.log 2>&1
```

Cómo se lee `0 3 * * *`:

```text
┌───── minuto (0)
│ ┌─── hora (3 = 3 AM)
│ │ ┌─ día del mes (* = todos)
│ │ │ ┌ mes (* = todos)
│ │ │ │ ┌ día de la semana (* = todos)
│ │ │ │ │
0 3 * * *   /ruta/al/backup.sh
```

- Usa **rutas absolutas** en la línea de cron: cron no hereda tu `PATH` ni tu
  directorio de trabajo habitual.
- `>> .../backup.log 2>&1` guarda la salida y los errores en un log, para poder
  revisar después si una copia falló.
- La **rotación** evita que los backups llenen el disco. "Guardar los últimos N"
  es un equilibrio entre poder recuperar versiones antiguas y no quedarte sin
  espacio.

> 💡 Regla 3-2-1: 3 copias, en 2 medios distintos, 1 de ellas fuera del
> servidor. Un backup que vive en el mismo disco que la BD no te salva de un
> fallo de disco. Copia los `.sql.gz` periódicamente a otro sitio (otra máquina,
> almacenamiento en la nube...).

---

## 6. Actualizar contenedores

Mantener el sistema también es mantenerlo **al día**: nuevas versiones de la
imagen traen parches de seguridad y correcciones. Con Compose, actualizar es:

```bash
docker compose pull        # descarga las versiones nuevas de las imágenes
docker compose up -d        # recrea solo los servicios cuya imagen cambió
```

- `pull` baja del registry la última imagen para cada `image:` del compose.
- `up -d` compara lo que corre con lo que debería correr: **solo recrea los
  servicios cuya imagen ha cambiado**. Si `db` no cambió y `app` sí, solo se
  reinicia `app`. Eso minimiza el tiempo de caída.

### Antes de actualizar: **haz un backup**

Una actualización puede salir mal (una versión mayor de Postgres puede requerir
migración de datos, una imagen nueva puede tener un bug...). **Siempre** un
`pg_dump` antes de un `pull` que toque la base de datos:

```bash
docker compose exec db pg_dump -U alumno cursodocker > pre-update.sql
docker compose pull && docker compose up -d
```

Si algo se rompe, vuelves a la imagen anterior y restauras el dump.

> El `up -d` recrea contenedores, pero el **volumen `pgdata` se conserva**: no
> se borra al recrear el contenedor `db`. Tus datos sobreviven a la
> actualización (mientras no uses `down -v`).

### ¿Y el tiempo de caída?

Recrear un contenedor implica unos segundos de parada de ese servicio. Para una
app personal o un homelab es perfectamente asumible. Si necesitas
**cero tiempo de caída** (rolling updates: levantar la nueva versión antes de
tirar la vieja), eso requiere un orquestador como **Docker Swarm**
([Día 27](../27_Docker_Swarm/)) o **Kubernetes** ([Día 28](../28_Kubernetes/)),
que veremos a continuación.

---

## 7. Watchtower — auto-actualización

[Watchtower](https://containrrr.dev/watchtower/) es un contenedor que **vigila**
las imágenes de tus contenedores en marcha y, cuando detecta una versión nueva
en el registry, descarga la imagen y **recrea el contenedor automáticamente**.

Tienes un compose listo en
[`practica/docker-compose.watchtower.yml`](practica/docker-compose.watchtower.yml).
La esencia es:

```yaml
services:
  watchtower:
    image: containrrr/watchtower
    restart: always
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock   # le da control sobre Docker
    environment:
      WATCHTOWER_CLEANUP: "true"         # borra las imágenes viejas tras actualizar
      WATCHTOWER_SCHEDULE: "0 0 4 * * *" # cron de 6 campos: cada día a las 4 AM
```

- Monta `docker.sock`: así Watchtower puede hablar con el demonio de Docker para
  recrear contenedores.
- `WATCHTOWER_CLEANUP=true`: limpia las imágenes antiguas que quedan huérfanas
  tras cada actualización (no se acumulan en disco).
- `WATCHTOWER_SCHEDULE`: cuándo revisar. Usa el formato cron de **6 campos**
  (incluye segundos). Como alternativa, `WATCHTOWER_POLL_INTERVAL` (en segundos).

### ⚠️ El riesgo de la auto-actualización

Auto-actualizar suena cómodo, pero **actualizar sin supervisión puede romper la
producción**: una imagen nueva con un cambio incompatible se desplegará sola, sin
que tú lo veas venir y sin backup previo.

- ✅ **Homelab / proyectos personales**: muy práctico, el riesgo es bajo.
- ❌ **Producción crítica**: arriesgado. Mejor actualizar a mano (apartado 6),
  con backup antes y comprobando que todo sigue sano después.

Si lo usas, **acótalo**: por defecto Watchtower vigila *todos* los contenedores.
Puedes hacer que vigile **solo los que tú marques** con una etiqueta, arrancando
Watchtower con `--label-enable` y poniendo en los contenedores a vigilar la
etiqueta `com.centurylinklabs.watchtower.enable=true`. Así dejas la base de
datos fuera del auto-update.

---

## 8. Limpieza con `docker system prune`

Con el tiempo, Docker acumula basura: imágenes que ya no usa ninguna versión,
contenedores parados, redes sin uso, capas de builds antiguos. En un servidor
pequeño esto **llena el disco**. La familia `prune` lo limpia.

```bash
docker system prune
```

Borra lo "colgante" (*dangling*), lo claramente inservible:

- contenedores parados,
- redes que no usa ningún contenedor,
- imágenes *dangling* (capas sin etiqueta, restos de builds),
- caché de build.

Te dice cuánto espacio reclamó al terminar (`Total reclaimed space: ...`).

### Variantes (de menos a más agresivas)

| Comando                    | Qué borra                                                          |
| -------------------------- | ----------------------------------------------------------------- |
| `docker container prune`   | Solo contenedores parados.                                         |
| `docker image prune`       | Imágenes *dangling* (sin etiqueta).                               |
| `docker image prune -a`    | **Todas** las imágenes que no use ningún contenedor en marcha.    |
| `docker volume prune`      | Volúmenes que no usa ningún contenedor.                            |
| `docker network prune`     | Redes sin contenedores conectados.                                |
| `docker system prune`      | Todo lo *dangling* de golpe (contenedores, redes, imágenes, caché).|
| `docker system prune -a`   | Lo anterior **+ todas las imágenes no usadas** ahora mismo.        |

### ⚠️ Cuidado con `-a` y con los volúmenes

- **`docker system prune -a`** borra *toda* imagen que no esté usando un
  contenedor **en marcha**. Si tu app está parada en ese momento, su imagen se
  borrará y tendrás que volver a hacer `pull`/`build`. Útil para liberar mucho
  espacio, pero sé consciente de lo que te llevas por delante.

- **`docker volume prune`** y `docker system prune --volumes` borran volúmenes
  sin usar. **Aquí viven tus datos.** Un volumen `pgdata` cuyo contenedor esté
  parado podría considerarse "sin uso". **Nunca lances un prune de volúmenes a
  ciegas en producción.** Antes, asegúrate de tener un backup y de saber qué
  volúmenes hay (`docker volume ls`).

> Regla práctica: en mantenimiento rutinario usa `docker system prune` (sin
> `-a`, sin `--volumes`). Reserva `-a` y los volúmenes para limpiezas
> conscientes, con backup hecho.

---

## 9. Resumen — rutina de mantenimiento

El mantenimiento es **hábito**, no heroísmo. Una rutina simple que cabe en un
post-it:

| Frecuencia    | Tarea                                                              |
| ------------- | ----------------------------------------------------------------- |
| **Diario**    | Backup automático con `cron` + `backup.sh` (3 AM). Revisar el log. |
| **Semanal**   | Comprobar actualizaciones: `docker compose pull` y, si hay, backup + `up -d`. Verificar que todo está `healthy`. |
| **Semanal**   | Probar que un backup **restaura** de verdad (un backup sin probar no es un backup). |
| **Mensual**   | Limpieza: `docker system prune` para recuperar disco. Revisar `df -h`. |
| **Mensual**   | Copiar los backups fuera del servidor (regla 3-2-1).               |

Lista de comprobación rápida:

```text
[ ] ¿Tengo backups automáticos? (cron + backup.sh)
[ ] ¿He probado restaurar uno alguna vez?
[ ] ¿Los backups se guardan también fuera del servidor?
[ ] ¿Hago backup ANTES de cada actualización?
[ ] ¿Reviso el espacio en disco (df -h) y limpio con prune?
[ ] ¿Tengo a buen recaudo los .env con las credenciales?
```

Con esto, tu app no solo funciona: **sobrevive** a fallos de disco, errores
humanos y actualizaciones que salen mal.

---

➡️ **Siguiente:** [Día 27 — Docker Swarm](../27_Docker_Swarm/)

🛠️ ¿Listo para practicar? Ve al [reto del día](reto.md).
