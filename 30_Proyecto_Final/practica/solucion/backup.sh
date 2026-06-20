#!/usr/bin/env bash
# Día 30 — Curso de Docker — Script de backup de la solución de referencia
#
# Copia LÓGICA de PostgreSQL con pg_dump + gzip, con rotación de copias antiguas.
# Igual que el Día 26, ajustado al nombre del contenedor de esta solución.
#
# Automatízalo con cron (un backup diario a las 3:00):
#   crontab -e
#   0 3 * * * /ruta/a/solucion/backup.sh >> /home/usuario/backups/backup.log 2>&1

set -euo pipefail

# ── Configuración — ajusta a tu entorno ───────────────────────────────────────
# El nombre del contenedor depende del nombre de la carpeta del proyecto.
# Compruébalo con: docker ps  (suele ser "solucion-db-1").
CONTENEDOR_DB="solucion-db-1"
USUARIO="alumno"                   # POSTGRES_USER (.env.prod)
BASEDATOS="cursodocker"            # POSTGRES_DB   (.env.prod)
DIR_BACKUP="/home/usuario/backups" # ruta absoluta donde guardar las copias
DIAS_RETENCION=7                   # días de copias a conservar

FECHA="$(date +%Y-%m-%d_%H%M%S)"
FICHERO="${DIR_BACKUP}/${BASEDATOS}_${FECHA}.sql.gz"

mkdir -p "$DIR_BACKUP"
echo "==> [$(date '+%Y-%m-%d %H:%M:%S')] Backup de '${BASEDATOS}'..."

# Volcado + compresión al vuelo (el .sql nunca se escribe sin comprimir)
docker exec "$CONTENEDOR_DB" pg_dump -U "$USUARIO" "$BASEDATOS" | gzip > "$FICHERO"

echo "==> Creado: ${FICHERO} ($(du -h "$FICHERO" | cut -f1))"

# Rotación: borra copias con más de DIAS_RETENCION días
find "$DIR_BACKUP" -name "${BASEDATOS}_*.sql.gz" -mtime +"${DIAS_RETENCION}" -delete

TOTAL="$(find "$DIR_BACKUP" -name "${BASEDATOS}_*.sql.gz" | wc -l | tr -d ' ')"
echo "==> Completado. Copias en ${DIR_BACKUP}: ${TOTAL}"
