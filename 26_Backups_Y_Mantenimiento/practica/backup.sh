#!/usr/bin/env bash
# Día 26 — Curso de Docker — Script de backup (pg_dump + tar del volumen)
#
# Hace una copia LÓGICA de la base de datos PostgreSQL con pg_dump, la comprime
# con gzip y rota las copias antiguas (borra las que superen N días).
#
# Pensado para ejecutarse a mano o, mejor, de forma automática con cron:
#
#   crontab -e
#   0 3 * * * /ruta/absoluta/a/backup.sh >> /home/alumno/backups/backup.log 2>&1
#
# (un backup diario a las 3 de la madrugada, con su salida guardada en un log).
#
# Adáptalo a tu entorno cambiando las variables del bloque de configuración.

# ──────────────────────────────────────────────────────────────────────────────
# Seguridad del script:
#   -e          → aborta si cualquier comando falla (no sigue tras un error).
#   -u          → aborta si se usa una variable sin definir (erratas).
#   -o pipefail → en una tubería (a | b), si falla 'a' el pipe falla (no se
#                 enmascara el error de pg_dump con el éxito de gzip).
# ──────────────────────────────────────────────────────────────────────────────
set -euo pipefail

# ──────────────────────────────────────────────────────────────────────────────
# Configuración — ajusta estos valores a tu proyecto
# ──────────────────────────────────────────────────────────────────────────────
CONTENEDOR_DB="practica-db-1"      # nombre del contenedor de Postgres
                                   #   (mira el tuyo con: docker ps)
USUARIO="alumno"                   # POSTGRES_USER del Día 14
BASEDATOS="cursodocker"            # POSTGRES_DB del Día 14
DIR_BACKUP="/home/alumno/backups"  # dónde guardar las copias (ruta absoluta)
DIAS_RETENCION=7                   # cuántos días de copias conservar

# Marca de tiempo para el nombre del fichero: AAAA-MM-DD_HHMMSS
FECHA="$(date +%Y-%m-%d_%H%M%S)"
FICHERO="${DIR_BACKUP}/${BASEDATOS}_${FECHA}.sql.gz"

# ──────────────────────────────────────────────────────────────────────────────
# 1. Asegurar que existe el directorio de backups
# ──────────────────────────────────────────────────────────────────────────────
mkdir -p "$DIR_BACKUP"

echo "==> [$(date '+%Y-%m-%d %H:%M:%S')] Iniciando backup de '${BASEDATOS}'..."

# ──────────────────────────────────────────────────────────────────────────────
# 2. Volcar la base de datos con pg_dump y comprimir al vuelo con gzip
#
#    'docker exec' lanza pg_dump DENTRO del contenedor; su salida (el SQL) sale
#    por la tubería hacia gzip, que la comprime, y el resultado se guarda en el
#    host. Así el .sql nunca se escribe sin comprimir.
#
#    Si usas Docker Compose, el equivalente sería:
#      docker compose exec -T db pg_dump -U "$USUARIO" "$BASEDATOS" | gzip > "$FICHERO"
# ──────────────────────────────────────────────────────────────────────────────
docker exec "$CONTENEDOR_DB" pg_dump -U "$USUARIO" "$BASEDATOS" | gzip > "$FICHERO"

echo "==> Backup creado: ${FICHERO}"
echo "==> Tamaño: $(du -h "$FICHERO" | cut -f1)"

# ──────────────────────────────────────────────────────────────────────────────
# 3. Rotación: borrar copias con más de DIAS_RETENCION días de antigüedad
#
#    find ... -mtime +N -delete  → busca ficheros modificados hace MÁS de N días
#    y los elimina. Evita que los backups se acumulen y llenen el disco.
# ──────────────────────────────────────────────────────────────────────────────
echo "==> Rotando: elimino backups con más de ${DIAS_RETENCION} días..."
find "$DIR_BACKUP" -name "${BASEDATOS}_*.sql.gz" -mtime +"${DIAS_RETENCION}" -delete

# ──────────────────────────────────────────────────────────────────────────────
# 4. Resumen final
# ──────────────────────────────────────────────────────────────────────────────
TOTAL="$(find "$DIR_BACKUP" -name "${BASEDATOS}_*.sql.gz" | wc -l | tr -d ' ')"
echo "==> [$(date '+%Y-%m-%d %H:%M:%S')] Backup completado."
echo "==> Copias conservadas en ${DIR_BACKUP}: ${TOTAL}"
