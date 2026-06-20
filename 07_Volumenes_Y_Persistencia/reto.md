# Día 07 — Reto: sirve tu propio HTML con nginx y bind mount

## Objetivo

Usar un **bind mount** para que nginx sirva un fichero `index.html` propio que tú creas en tu máquina, sin tocar la imagen ni hacer ningún `docker build`.

## Requisitos

- nginx corriendo en el puerto **8080** del host.
- El fichero `index.html` vive en una carpeta local que tú creas.
- nginx no debe poder escribir en esa carpeta (monta en **solo lectura**).
- `curl http://localhost:8080` debe devolver el contenido de tu HTML.

## Enunciado

1. Crea una carpeta en tu máquina (puede ser dentro del proyecto, en `/tmp`, donde prefieras).
2. Dentro de esa carpeta, crea un `index.html` con el contenido que quieras.
3. Arranca nginx con un bind mount que apunte tu carpeta a `/usr/share/nginx/html` dentro del contenedor. Monta en solo lectura.
4. Verifica con `curl` que sirve tu HTML.
5. Modifica el `index.html` en el host (sin parar nginx) y comprueba que el cambio se refleja inmediatamente.
6. Limpia: para el contenedor.

> **Pista:** nginx espera el HTML en `/usr/share/nginx/html`. La opción para solo lectura en `--mount` es `readonly`, y con `-v` es `:ro` al final.

---

<details>
<summary>Solución</summary>

### Paso 1: crear la carpeta y el index.html

```bash
mkdir -p ~/reto_dia07
```

```html
<!-- ~/reto_dia07/index.html -->
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Día 07 — Docker</title>
</head>
<body>
  <h1>¡Bind mount funcionando!</h1>
  <p>Este HTML lo sirve nginx desde tu máquina, sin rebuild.</p>
</body>
</html>
```

Guárdalo como `~/reto_dia07/index.html`.

### Paso 2: arrancar nginx con bind mount (solo lectura)

Con la bandera `-v` (forma corta):

```bash
docker run --rm -d \
  --name nginx_reto \
  -v $HOME/reto_dia07:/usr/share/nginx/html:ro \
  -p 8080:80 \
  nginx:alpine
```

O con `--mount` (forma explícita, equivalente):

```bash
docker run --rm -d \
  --name nginx_reto \
  --mount type=bind,source="$HOME/reto_dia07",target=/usr/share/nginx/html,readonly \
  -p 8080:80 \
  nginx:alpine
```

> Si el puerto 8080 está ocupado en tu máquina, usa cualquier otro (por ejemplo `-p 8081:80`) y ajusta los comandos siguientes.

### Paso 3: verificar con curl

```bash
curl http://localhost:8080
```

Salida esperada:

```text
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Día 07 — Docker</title>
</head>
<body>
  <h1>¡Bind mount funcionando!</h1>
  <p>Este HTML lo sirve nginx desde tu máquina, sin rebuild.</p>
</body>
</html>
```

### Paso 4: editar en vivo (sin rebuild)

```bash
echo "<h1>Actualizado — $(date)</h1>" > ~/reto_dia07/index.html
curl http://localhost:8080
```

El cambio se refleja al instante. nginx sigue sirviendo desde tu carpeta.

### Paso 5: limpieza

```bash
docker rm -f nginx_reto
rm -rf ~/reto_dia07
```

</details>

---

[Volver al readme del día](readme.md) | [Día 08 — Redes](../08_Redes/)
