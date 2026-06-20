# Día 14 · Proyecto — App Python completa

> Parte del [Día 14 — La app Python completa](../../readme.md) del [Curso de Docker](https://github.com/tecxion/Curso-Python).

Stack Flask + PostgreSQL consolidado y autocontenido. Esta es la versión oficial del proyecto que se desplegará en producción durante los Días 23-30 del curso.

---

## Requisitos

- Docker 24+ y Docker Compose v2+ (incluido en Docker Desktop)
- Puerto `5001` libre en el host

---

## Arrancar el proyecto

```bash
# 1. Copia la plantilla de variables de entorno
cp .env.example .env

# 2. (Opcional) edita .env con tus propias credenciales
#    Por defecto usa: alumno / cursodocker / cambia_esta_clave

# 3. Construye las imágenes y arranca los contenedores
docker compose up -d --build

# 4. Comprueba que ambos servicios están healthy
docker compose ps
```

Espera unos 20-30 segundos a que los healthchecks confirmen el estado `healthy`.

---

## Endpoints

| Método | URL                      | Descripción                         |
|--------|--------------------------|-------------------------------------|
| GET    | `http://localhost:5001/` | Índice de la API                    |
| GET    | `http://localhost:5001/salud`  | Health-check de la app        |
| GET    | `http://localhost:5001/tareas` | Lista de tareas de la BD      |

```bash
curl localhost:5001/
curl localhost:5001/salud
curl localhost:5001/tareas
```

---

## Estructura

```text
.
├── app/
│   ├── app.py            ← aplicación Flask
│   ├── Dockerfile        ← imagen de la app
│   └── requirements.txt  ← dependencias Python
├── db/
│   └── init.sql          ← esquema y datos iniciales
├── docker-compose.yml    ← orquestación completa
├── .env.example          ← plantilla de variables (va al repo)
└── .env                  ← valores reales (NO va al repo)
```

---

## Parar el proyecto

```bash
# Para los contenedores (los datos se conservan en el volumen pgdata)
docker compose down

# Para los contenedores Y elimina el volumen con los datos de Postgres
docker compose down -v
```

---

## Logs

```bash
docker compose logs -f app   # logs de la app Flask
docker compose logs -f db    # logs de PostgreSQL
```
