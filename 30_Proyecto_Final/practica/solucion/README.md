# Día 30 · Solución de referencia — Despliegue completo

> Parte del [Día 30 — Proyecto final](../../readme.md)

Despliegue de producción que integra todo el curso: **Traefik + HTTPS**, la app **Flask + PostgreSQL** desde el **registry**, **backups** automáticos y **monitorización**.

## Estructura

```text
solucion/
├── docker-compose.yml              # Traefik + app + db (producción con HTTPS)
├── docker-compose.monitoring.yml   # Prometheus + Grafana + cAdvisor + node-exporter
├── .env.prod.example               # plantilla de credenciales (copia a .env.prod)
├── backup.sh                       # backup de la BD (pg_dump + gzip + rotación)
├── traefik/
│   └── traefik.yml                 # config estática de Traefik (ACME, entrypoints)
├── prometheus/
│   └── prometheus.yml              # targets de Prometheus
└── db/
    └── init.sql                    # esquema oficial (6 tareas)
```

> El `app/` (Dockerfile + código Flask) es el del proyecto del [Día 14](../../../14_App_Python_Completa/practica/proyecto/). Constrúyelo y publícalo en tu registry como imagen multi-arch (Días 20-21).

## Pasos

### 1. Construir y publicar la imagen multi-arch (en tu máquina de desarrollo)

```bash
docker buildx build --platform linux/amd64,linux/arm64 \
  -t TU_USUARIO/cursodocker-app:1.0 --push \
  ../../../14_App_Python_Completa/practica/proyecto/app
```

### 2. En el servidor: preparar variables y dominio

```bash
cp .env.prod.example .env.prod
nano .env.prod        # POSTGRES_PASSWORD fuerte + IMAGE = TU_USUARIO/cursodocker-app:1.0

# Edita el dominio en docker-compose.yml (label Host) y el email en traefik/traefik.yml
# Crea el almacén de certificados con permisos restrictivos:
touch traefik/acme.json && chmod 600 traefik/acme.json
```

Asegúrate de que tu subdominio DuckDNS apunta a tu IP y que el router reenvía 80/443 (Día 25).

### 3. Levantar el despliegue principal

```bash
docker compose --env-file .env.prod up -d
docker compose --env-file .env.prod ps           # app y db deben estar (healthy)
docker compose --env-file .env.prod logs -f traefik   # ver la emisión del certificado
```

### 4. Levantar la monitorización

```bash
docker compose -f docker-compose.monitoring.yml up -d
# Grafana en http://IP-DEL-SERVIDOR:3000 → añade Prometheus (http://prometheus:9090)
```

### 5. Programar el backup diario

```bash
chmod +x backup.sh
crontab -e
# 0 3 * * * /ruta/absoluta/a/solucion/backup.sh >> /home/usuario/backups/backup.log 2>&1
```

## Comprobación

```bash
curl https://TU-DOMINIO/salud      # {"status":"ok"} con candado válido
curl https://TU-DOMINIO/tareas     # las 6 tareas desde PostgreSQL
curl -I http://TU-DOMINIO          # 301 → https://
```

## Limpieza

```bash
docker compose --env-file .env.prod down
docker compose -f docker-compose.monitoring.yml down
# Añade -v para borrar también los volúmenes (datos de la BD, Grafana, Prometheus)
```
