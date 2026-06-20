# Task 10 Report — Día 09: Configuración y variables de entorno

## Archivos creados / editados

| Archivo | Acción |
|---------|--------|
| `09_Configuracion_Y_Variables/readme.md` | Reescrito (era placeholder de 3 líneas) |
| `09_Configuracion_Y_Variables/practica/.env.example` | Creado |
| `09_Configuracion_Y_Variables/practica/comandos.md` | Creado |
| `09_Configuracion_Y_Variables/reto.md` | Creado |
| `docs/superpowers/sdd/task-10-report.md` | Creado (este archivo) |

## Comandos ejecutados y salidas reales

### Build de la imagen (caché hit — imagen ya existía del Día 06)

```
docker build -t mi_app_flask:v1 .../06_Dockerfile_A_Fondo/practica/
#9 [5/5] COPY . .   CACHED
...
#10 naming to docker.io/library/mi_app_flask:v1 done
```

### Prueba --env-file con PORT=8000

```bash
printf 'PORT=8000\n' > /tmp/test_dia09.env
docker run -d -p 8000:8000 --env-file /tmp/test_dia09.env --name flask_reto_test mi_app_flask:v1
# → 320d14e5ea1275d2b739f2032c9f0ceadae1d55ce55af3b1cd9d95c346322a8a
```

### curl localhost:8000

```
{"mensaje":"¡Hola desde Docker! App Flask — Día 06"}
```

La app respondió correctamente en el puerto 8000 (sobreescribiendo el `ENV PORT=5000` del Dockerfile).

### docker exec — verificación de PORT

```bash
docker exec flask_reto_test env | grep PORT
# PORT=8000
```

### docker inspect — variables en texto plano

```
PORT=8000
PATH=/usr/local/bin:/usr/local/sbin:...
LANG=C.UTF-8
...
```

Confirma que las variables son visibles, lo que motiva la advertencia sobre secretos en el readme.

### Limpieza

```bash
docker rm -f flask_reto_test   # → flask_reto_test
rm /tmp/test_dia09.env         # archivo temporal, nunca en el repo
```

## Confirmación: no queda ningún .env real en el repositorio

```bash
find "/Users/kikomontero/Documents/curso docker" -name ".env" -not -name ".env.example"
# (sin salida — no hay ningún .env real)
```

Solo existe `.env.example` en `09_Configuracion_Y_Variables/practica/`, que es la plantilla sin valores reales.

## Contenido cubierto en readme.md

- `-e` y `--env-file`: sintaxis y cuándo usar cada uno
- Formato del archivo `.env` (ini, comentarios con `#`, sin espacios alrededor de `=`)
- Por qué `.env` no se sube a git; el patrón `.env.example`
- `ENV` en Dockerfile (build time) vs variables de runtime (ganan sobre `ENV`)
- Diagrama visual de la precedencia
- Nociones de secretos: `docker inspect` revela variables en texto plano; adelanto a Día 19
- Buenas prácticas 12-factor (tabla imagen vs variables)
- Ejemplo completo de flujo de trabajo

## Concerns / dudas

- Ninguno. La verificación fue limpia en primera ejecución.
- El `.gitignore` del curso ya cubre `.env`; no fue necesario tocarlo.
- La imagen `mi_app_flask:v1` ya existía en caché del Día 06, build instantáneo.
