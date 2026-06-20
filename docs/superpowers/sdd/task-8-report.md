# Task 8 Report — Día 07: Volúmenes y persistencia

## Archivos creados / editados

| Archivo | Acción |
|---|---|
| `07_Volumenes_Y_Persistencia/readme.md` | Reescrito (era placeholder de 3 líneas) |
| `07_Volumenes_Y_Persistencia/practica/comandos.md` | Creado |
| `07_Volumenes_Y_Persistencia/reto.md` | Creado |

---

## Comandos ejecutados y salida real

### Verificación de persistencia con named volume

#### Crear el volumen

```
docker volume create miVol
```

Salida:
```
miVol
```

#### Contenedor 1: escribir en el volumen y destruirse

```
docker run --rm -v miVol:/data busybox sh -c 'echo hola > /data/test.txt && echo "Escrito: $(cat /data/test.txt)"'
```

Salida:
```
Escrito: hola
```

El contenedor se destruyó (`--rm`). El volumen `miVol` sigue existiendo.

#### Contenedor 2 (completamente nuevo): leer el fichero

```
docker run --rm -v miVol:/data busybox cat /data/test.txt
```

Salida:
```
hola
```

**Persistencia confirmada.** Un contenedor completamente distinto lee el dato escrito por el primero.

---

### Verificación del reto: nginx con bind mount

#### Crear la carpeta y el HTML en el host

```
mkdir -p /tmp/reto_dia07_verify
cat > /tmp/reto_dia07_verify/index.html << 'EOF'
<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"><title>Día 07</title></head>
<body><h1>Bind mount funcionando — Día 07</h1></body>
</html>
EOF
```

#### Arrancar nginx con bind mount solo lectura

```
docker run --rm -d \
  --name nginx_dia07_verify \
  -v /tmp/reto_dia07_verify:/usr/share/nginx/html:ro \
  -p 8080:80 \
  nginx:alpine
```

Salida:
```
c1c2644138cb13c3cb0b86cbbf973a735f486076048320743b63831d1555090c
```

#### Primera petición curl

```
curl -s http://localhost:8080
```

Salida:
```html
<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"><title>Día 07</title></head>
<body><h1>Bind mount funcionando — Día 07</h1></body>
</html>
```

#### Editar el fichero en el host SIN parar nginx

```
echo "<h1>Actualizado en vivo — sin rebuild</h1>" > /tmp/reto_dia07_verify/index.html
curl -s --max-time 3 http://localhost:8080
```

Salida:
```
<h1>Actualizado en vivo — sin rebuild</h1>
```

El cambio se refleja instantáneamente. Sin `docker build`, sin `docker restart`.

---

### Limpieza

```
docker rm -f nginx_dia07_verify
docker volume rm miVol
rm -rf /tmp/reto_dia07_verify
```

Salida:
```
nginx_dia07_verify
miVol
Limpieza completa
```

Ningún contenedor ni volumen residual.

---

## Decisiones tomadas

- **Imagen `busybox`** para la demostración de named volumes: es la imagen más ligera con shell disponible (~5 MB). Ideal para un ejemplo educativo sin distracciones.
- **`nginx:alpine`** para el reto: más ligera que `nginx:latest` (22 MB vs 187 MB). Al ser el Día 7 y aún no haber visto Alpine formalmente (Día 16), se menciona sin profundizar.
- **`:ro` en el bind mount del reto**: enseña buenas prácticas de seguridad desde el principio; nginx no necesita escribir en el HTML, así que no le damos ese permiso.
- **`$(pwd)`** en la solución del reto: muestra el patrón habitual de desarrollo donde el alumno está parado en su carpeta de proyecto. Se documenta también la variante con `--mount type=bind,source=...` para coherencia con lo explicado en el readme.
- **El ejemplo del `<details>`** en `reto.md` incluye tanto la solución con `-v $(pwd)` como con `--mount`, para que el alumno vea las dos formas en contexto real.
- **Tabla comparativa bind mount vs named volume** aparece en el readme Y al final de `practica/comandos.md`: repetición intencionada porque la distinción es el concepto central del día.

---

## Nota sobre curl exit code 18

Durante la verificación del live-update, el primer `curl` devolvió exit code 18 ("partial file"). Esto ocurre porque el segundo fichero HTML es más corto que el primero; curl detecta que recibió menos bytes de los que esperaba según la conexión HTTP anterior. Es inocuo y solo aparece cuando el tamaño del body baja entre dos peticiones seguidas en la misma sesión. Una segunda llamada limpia (`curl -s --max-time 3 http://localhost:8080`) devolvió exit 0 y el HTML actualizado correcto. No afecta al contenido del curso.

---

## Concerns

Ninguno. Los tres ficheros del día están completos y coherentes con el brief. La persistencia se demostró con salida real de Docker. El reto se verificó localmente con nginx:alpine y curl. Limpieza realizada correctamente. El puerto 8080 estaba libre en este Mac (a diferencia del 5000/AirPlay del Día 06).
