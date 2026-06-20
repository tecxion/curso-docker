## Task 27: Día 26 — `26_Backups_Y_Mantenimiento`

**Files:** `26_Backups_Y_Mantenimiento/readme.md`, `practica/backup.sh`, `practica/docker-compose.watchtower.yml`, `reto.md`.

**readme.md — secciones:** qué hay que respaldar (volúmenes y base de datos); backup de un volumen con un contenedor auxiliar; backup de Postgres con `pg_dump`; restaurar un backup; automatizar con cron; actualizar contenedores (pull nueva imagen + recreate) y minimizar downtime; **Watchtower** para auto-actualización; limpieza con `docker system prune`.

**practica/:** `backup.sh` (pg_dump + tar del volumen); compose de Watchtower.

**reto.md:** crear un backup de la base de datos, borrarla y restaurarla. Solución incluida.

**Verification:** comandos de `pg_dump`/restore y del backup de volumen correctos; script válido.

