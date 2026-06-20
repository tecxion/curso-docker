# Task 15 Report — Día 14: La app Python completa

## Estructura final del proyecto

```
14_App_Python_Completa/
├── readme.md                              ← reescrito (era placeholder)
├── reto.md                                ← creado
└── practica/
    └── proyecto/
        ├── app/
        │   ├── app.py                     ← Flask consolidado y comentado
        │   ├── Dockerfile                 ← python:3.12-slim, sin curl
        │   └── requirements.txt           ← flask==3.1.1, psycopg2-binary==2.9.10
        ├── db/
        │   └── init.sql                   ← 6 tareas oficiales
        ├── docker-compose.yml             ← healthchecks + depends_on condicional
        ├── .env.example                   ← plantilla (sin .env real)
        └── README.md                      ← README del proyecto para repo propio
```

## Datos oficiales de init.sql (fijados a partir de este día)

6 tareas que reflejan el temario real del curso:

| id | titulo                               | completada |
|----|--------------------------------------|------------|
| 1  | Instalar Docker y Docker Desktop     | TRUE       |
| 2  | Entender imágenes y contenedores     | TRUE       |
| 3  | Escribir el primer Dockerfile        | TRUE       |
| 4  | Conectar Flask con PostgreSQL        | TRUE       |
| 5  | Usar volúmenes y redes en Compose    | TRUE       |
| 6  | Añadir healthchecks al Compose       | FALSE      |

Decisión: 6 filas cubren los hitos principales de la primera mitad del curso; `completada` refleja el estado real del temario en el Día 14.

## Verificación Docker — comandos y salida real

### Arranque

```
$ cd practica/proyecto && cp .env.example .env
$ docker compose up -d --build

[build output: flask==3.1.1, psycopg2-binary==2.9.10 instalados OK]
 Container proyecto-db-1 Started
 Container proyecto-db-1 Healthy
 Container proyecto-app-1 Started
```

### Estado healthy (después de ~20s)

```
$ docker compose ps

NAME             IMAGE          COMMAND           SERVICE  STATUS
proyecto-app-1   proyecto-app   "python app.py"   app      Up (healthy)   0.0.0.0:5001->5000/tcp
proyecto-db-1    postgres:16    "docker-entr…"    db       Up (healthy)   5432/tcp
```

### Endpoints de la práctica

```
$ curl localhost:5001/
{
  "descripcion": "Stack Flask + PostgreSQL consolidado. Base para los días 23-30.",
  "endpoints": {"GET /": "este mensaje", "GET /salud": "...", "GET /tareas": "..."},
  "mensaje": "Día 14 — La app Python completa (versión oficial del curso)"
}

$ curl localhost:5001/salud
{"status": "ok"}

$ curl localhost:5001/tareas
{
  "tareas": [
    {"completada": true, "id": 1, "titulo": "Instalar Docker y Docker Desktop", ...},
    {"completada": true, "id": 2, "titulo": "Entender imágenes y contenedores", ...},
    {"completada": true, "id": 3, "titulo": "Escribir el primer Dockerfile", ...},
    {"completada": true, "id": 4, "titulo": "Conectar Flask con PostgreSQL", ...},
    {"completada": true, "id": 5, "titulo": "Usar volúmenes y redes en Compose", ...},
    {"completada": false, "id": 6, "titulo": "Añadir healthchecks al Compose", ...}
  ],
  "total": 6
}
```

## Verificación del endpoint del reto (POST /tareas)

Método: contenedor temporal (`reto-test`) con la solución del reto montada como volumen, conectado a la red `proyecto_default` del Compose activo. Puerto `5002` en el host.

```
$ curl -X POST localhost:5002/tareas \
    -H "Content-Type: application/json" \
    -d '{"titulo": "Aprender multi-stage builds"}'
→ HTTP 201
{"tarea": {"completada": false, "creada_en": "2026-06-19 11:53:12.250917", "id": 7, "titulo": "Aprender multi-stage builds"}}

$ curl -X POST localhost:5002/tareas -H "Content-Type: application/json" -d '{"titulo": ""}'
→ HTTP 400
{"error": "El campo 'titulo' es obligatorio y no puede estar vacío"}

$ curl -X POST localhost:5002/tareas -H "Content-Type: application/json" -d '{}'
→ HTTP 400
{"error": "El campo 'titulo' es obligatorio y no puede estar vacío"}
```

Solución del reto 100% funcional: INSERT ... RETURNING, commit, 201 Created, validación 400.

## Confirmaciones clave

- **POST /tareas NO está en la app de la práctica**: `curl -X POST localhost:5001/tareas` devuelve HTTP `405 Method Not Allowed`. Grep de "methods=\[.POST" en `practica/proyecto/app/app.py` → sin resultados.
- **No queda .env real**: `ls practica/proyecto/` solo muestra `.env.example`. El `.env` temporal fue creado y eliminado durante la verificación.
- **Limpieza completa**: `docker compose down -v` eliminó contenedores, red `proyecto_default` y volumen `proyecto_pgdata`. Contenedor `reto-test` eliminado con `docker rm -f`.

## Dudas / decisiones tomadas

- **Sin docker-compose.override.yml** en el proyecto del Día 14: el brief pedía el proyecto consolidado sin el override de desarrollo (que pertenece al Día 13). El proyecto es más limpio así y el override se puede reintroducir en días posteriores si es necesario.
- **6 tareas vs. 9 del Día 13**: se redujo de 9 a 6 para que los títulos sean más representativos del temario real y menos repetitivos. El brief pedía "5-6 tareas con títulos del temario".
- **`from flask import Flask, jsonify, request`** en la solución del reto: se indica explícitamente que hay que añadir `request` al import existente, para que el alumno sepa qué cambiar en `app.py`.
