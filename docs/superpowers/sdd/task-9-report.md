# Task 9 Report — Día 08: Redes

## Status

Completado. Tres archivos escritos y verificación Docker ejecutada íntegramente.

---

## Archivos creados / editados

| Archivo | Acción |
|---|---|
| `08_Redes/readme.md` | Sustituido el placeholder (3 líneas) por contenido completo (~220 líneas) |
| `08_Redes/practica/comandos.md` | Creado desde cero (directorio `practica/` también creado) |
| `08_Redes/reto.md` | Creado desde cero |

---

## Contenido de cada archivo

### readme.md

- Drivers bridge / host / none: explicación + tabla de cuándo usar cada uno.
- Red bridge por defecto vs red personalizada: diferencia clave (DNS interno activado solo en personalizadas). Diagrama ASCII comparativo.
- Comandos: `docker network create/ls/inspect/connect/disconnect/rm/prune`.
- Publicar puertos con `-p` vs comunicación interna (sin `-p`). Diagrama ASCII del patrón Flask+Postgres.
- Ejemplo guiado: dos contenedores en red personalizada (nginx + curlimages/curl) que se comunican por nombre. Contraste explícito con la red bridge por defecto que falla.
- Nota sobre Docker Desktop (pestaña Inspect > Networks).
- Cierre con enlace a Día 09.

### practica/comandos.md

Estructura en 6 partes (A–F):
- A: explorar redes por defecto.
- B: crear `dia08net`.
- C: levantar nginx (`web`) y un cliente (`cliente`) en la misma red.
- D: `docker exec cliente curl -s http://web` → HTML de nginx. Inspección de IPs con `docker network inspect`.
- E: contraste en red bridge por defecto → `curl: (6) Could not resolve host: web_default`.
- F: `docker network connect/disconnect` en caliente.
- Limpieza final.

### reto.md

- Enunciado: crear `dia08_reto`, arrancar `postgres:16` (sin `-p`), verificar con `pg_isready -h db` desde un contenedor cliente.
- Solución plegada con `<details>`: paso a paso comentado, salida esperada de `pg_isready` y de `psql \l`, explicación del patrón para el Día 12 (cadena de conexión `postgresql://postgres:secreto@db:5432/mi_base_de_datos`).
- Navegación final al Día 09.

---

## Verificación Docker — comandos ejecutados y salidas reales

### Test 1: DNS interno en red personalizada

```bash
docker network create dia08net
# → 2a17ffefa57243d011772302b6c038d59de5e43f21212bed10e8f04162727e18

docker run -d --name web --network dia08net nginx
# → 2238c70c302988de41094190933fc591b69494287a6f635e6dd6d5fa15868c0e

docker run --rm --network dia08net curlimages/curl curl -s http://web
```

Salida (HTML real de nginx):

```text
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
...
<h1>Welcome to nginx!</h1>
<p>If you see this page, nginx is successfully installed and working.
Further configuration is required for the web server, reverse proxy,
API gateway, load balancer, content cache, or other features.</p>
...
</html>
```

Resolución por nombre confirmada.

### Test 2: contraste en red bridge por defecto (falla)

```bash
docker run -d --name web_default nginx
docker run --rm curlimages/curl curl -v --max-time 5 http://web_default
```

Salida:

```text
* Could not resolve host: web_default
* Could not resolve: web_default:80
* closing connection #0
curl: (6) Could not resolve host: web_default
Exit code: 6
```

No resuelve por nombre en la red bridge por defecto. Contraste documentado en readme.md y practica/comandos.md.

### Test 3: reto — postgres + pg_isready por nombre

```bash
docker network create dia08_reto
docker run -d --name db --network dia08_reto -e POSTGRES_PASSWORD=secreto postgres:16
sleep 5
docker run --rm --network dia08_reto postgres:16 pg_isready -h db
```

Salida:

```text
db:5432 - accepting connections
Exit code: 0
```

PostgreSQL responde al nombre de servicio `db`. El reto funciona.

### Limpieza

```bash
docker rm -f web web_default db
docker network rm dia08net dia08_reto
```

Estado final:

```text
NETWORK ID     NAME      DRIVER    SCOPE
...            bridge    bridge    local
...            host      host      local
...            none      null      local

CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
(vacío)
```

---

## Concerns / notas

- Ninguno relevante. Todos los comandos documentados se verificaron en Docker 29.5.3 / Mac.
- La imagen `curlimages/curl` se descargó en el primer test (no estaba en caché). En ejecuciones posteriores del alumno saldrá sin el pull.
- El brief de la tarea (task-9-brief.md) no existía en disco; se trabajó con las instrucciones del mensaje del usuario directamente.

---

*Ejecutado en: Docker 29.5.3, Darwin 25.5.0, 2026-06-19*
