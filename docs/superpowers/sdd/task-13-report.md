# Task 13 Report — Día 12: Compose multicontenedor

## Estructura de archivos creados

```
12_Compose_Multicontenedor/
├── readme.md                    ← reescrito (sustituye placeholder)
├── reto.md                      ← nuevo
└── practica/
    ├── app/
    │   ├── app.py               ← nuevo
    │   ├── Dockerfile           ← nuevo
    │   └── requirements.txt     ← nuevo
    ├── db/
    │   └── init.sql             ← nuevo
    ├── docker-compose.yml       ← nuevo
    └── .env.example             ← nuevo
```

## Driver y versión usada

- `psycopg2-binary==2.9.10` — versión binary (incluye libpq compilado, no requiere libpq-dev en la imagen)
- Flask 3.1.1 (igual que el hilo conductor)
- Postgres: imagen local `postgres:16` (081f1bc7bd5e)
- Docker 29.5.3, Compose v5.1.4

## Comandos ejecutados y salida real

### Arranque

```bash
# Desde practica/ con .env temporal (alumno / secreto_dia12 / cursodocker)
docker compose up -d --build --pull never
```

Postgres:16 ya estaba en local → build de la app tardó ~48 s (descarga de psycopg2-binary).

### Logs de la app (reintento de conexión)

```
app-1  | [app] BD no disponible aún (intento 1/10): connection to server at "db" (172.18.0.2), port 5432 failed: Connection refused
app-1  |        Is the server running on that host and accepting TCP/IP connections?. Reintentando en 1.0s...
app-1  | [app] Conexión a la BD establecida (intento 2)
app-1  |  * Serving Flask app 'app'
app-1  |  * Running on all addresses (0.0.0.0)
app-1  |  * Running on http://172.18.0.3:5000
```

### Verificación de endpoints

```bash
curl localhost:5001/salud
# → {"status":"ok"}

curl localhost:5001/tareas
# → {"tareas":[{"completada":true,"creada_en":"2026-06-19 08:44:15.120299","id":1,"titulo":"Instalar Docker"},
#              {"completada":true,...,"id":2,"titulo":"Entender las imágenes"},
#              ...
#              {"completada":false,...,"id":7,"titulo":"Añadir healthcheck al Compose"}],
#    "total":7}

curl localhost:5001/tareas/contar
# → {"total":7}
```

La respuesta de `/tareas` confirma que app→db se comunica **por nombre de servicio "db"** resuelto por la red interna `practica_default` de Compose.

## Cómo se resolvió el timing de conexión

El problema: `depends_on: db` solo espera a que el contenedor arranque, no a que Postgres esté listo para aceptar TCP. En la prueba real, el primer intento de conexión falló con "Connection refused" porque Postgres tardó ~1 segundo más en estar operativo.

Solución implementada: función `esperar_bd()` con bucle de reintento y backoff exponencial (espera inicial 1s, multiplicador 1.5, tope 10s, máximo 10 intentos). En la prueba conectó en el intento 2.

La solución definitiva (healthcheck en Compose) está documentada en readme.md como adelanto al Día 13.

## Incidencias durante la verificación

1. **TLS timeout al hacer pull de postgres:16**: la primera invocación de `docker compose up -d --build` falló con `net/http: TLS handshake timeout` al intentar verificar el digest de `postgres:16` en Docker Hub. Solución: usar `--pull never` ya que la imagen estaba disponible localmente.

2. **SyntaxError en app.py**: al añadir el endpoint del reto (`/tareas/contar`) con Edit, la función quedó dentro del bloque `try` del endpoint anterior (que no tenía `except` explícito en la versión inicial). La app no arrancó. Solución: reescribir `app.py` completo con ambos endpoints bien estructurados y `except Exception as e` en todos los endpoints.

## Limpieza

```bash
docker compose down -v   # eliminó contenedores + red practica_default + volumen practica_pgdata
rm .env                  # borrado del .env temporal de prueba
```

## Dudas / observaciones para el curso

- El `--pull never` usado en verificación NO debe estar en la documentación del readme (sería confuso para el alumno). El readme usa `docker compose up -d --build` estándar.
- El endpoint `/tareas/contar` (reto) se incluyó en `app.py` de la práctica para que el alumno tenga la referencia ejecutable, y también en `reto.md` como solución plegada. El alumno puede partir de la práctica sin él y añadirlo como ejercicio.
