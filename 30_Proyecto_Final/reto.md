# Día 30 · Reto — El proyecto final

> Parte del [Día 30 — Proyecto final](readme.md)

## Enunciado

Este es **el reto que resume el curso**. Despliega la app **Flask + PostgreSQL** en tu servidor (Raspberry Pi, PC viejo o VPS) en condiciones de producción: imagen multi-arch desde tu registry, HTTPS con dominio propio, backups automáticos y monitorización.

No hay solución "de copiar y pegar línea a línea" porque depende de **tu** servidor, **tu** dominio y **tu** registry. Pero tienes el despliegue de referencia completo en [`practica/solucion/`](practica/solucion/) y las pistas de cada día.

## Checklist de aceptación

Tu proyecto está **hecho** cuando cumples todo esto:

- [ ] **Imagen multi-arch publicada**: `docker buildx imagetools inspect TU_USUARIO/cursodocker-app:1.0` muestra `linux/amd64` y `linux/arm64`. *(Días 20-21)*
- [ ] **Despliegue desde el registry**: `docker compose config` muestra `image:` (no `build:`), con `restart: always` y healthchecks. *(Día 24)*
- [ ] **HTTPS válido**: `curl https://TU-DOMINIO/salud` → `{"status":"ok"}` con certificado de Let's Encrypt (candado en el navegador). *(Día 25)*
- [ ] **Redirección**: `curl -I http://TU-DOMINIO` devuelve `301` hacia `https://`. *(Día 25)*
- [ ] **Datos reales**: `curl https://TU-DOMINIO/tareas` devuelve las tareas desde PostgreSQL. *(Día 14)*
- [ ] **BD no expuesta**: la base de datos no publica puerto al host. *(Día 24)*
- [ ] **Backup + restauración probada**: tienes un `.sql.gz` reciente, cron configurado (`crontab -l`), y has comprobado que restaurar funciona (borrar → restaurar → vuelven las tareas). *(Día 26)*
- [ ] **Monitorización**: Grafana muestra un dashboard con CPU/memoria de los contenedores; los targets de Prometheus están `UP`. *(Día 29)*
- [ ] **Firewall**: `sudo ufw status` solo permite 22, 80 y 443. *(Día 23)*

---

<details>
<summary>Guía de la solución de referencia</summary>

La solución completa está en [`practica/solucion/`](practica/solucion/) con su propio [README](practica/solucion/README.md). Resumen del flujo:

### 1. Imagen multi-arch (máquina de desarrollo)

```bash
docker buildx build --platform linux/amd64,linux/arm64 \
  -t TU_USUARIO/cursodocker-app:1.0 --push \
  ../../14_App_Python_Completa/practica/proyecto/app

docker buildx imagetools inspect TU_USUARIO/cursodocker-app:1.0   # verifica amd64 + arm64
```

### 2. Preparar el servidor (Día 23)

Servidor con Docker, usuario no-root, y firewall:

```bash
sudo ufw allow 22/tcp && sudo ufw allow 80/tcp && sudo ufw allow 443/tcp
sudo ufw enable
```

### 3. Variables, dominio y certificado

```bash
cd solucion
cp .env.prod.example .env.prod      # POSTGRES_PASSWORD fuerte + IMAGE=TU_USUARIO/...
# Edita el Host(...) en docker-compose.yml y el email en traefik/traefik.yml
touch traefik/acme.json && chmod 600 traefik/acme.json
```

Apunta tu subdominio DuckDNS a tu IP y reenvía 80/443 en el router (Día 25).

### 4. Levantar todo

```bash
docker compose --env-file .env.prod up -d
docker compose -f docker-compose.monitoring.yml up -d
```

### 5. Backup automático (Día 26)

```bash
chmod +x backup.sh
crontab -e
# 0 3 * * * /ruta/a/solucion/backup.sh >> /home/usuario/backups/backup.log 2>&1
```

### 6. Verificación final

```bash
curl https://TU-DOMINIO/salud      # {"status":"ok"}
curl https://TU-DOMINIO/tareas     # las 6 tareas
curl -I http://TU-DOMINIO          # 301 → https

# Probar restauración (Día 26):
docker exec solucion-db-1 pg_dump -U alumno cursodocker | gzip > /tmp/prueba.sql.gz
docker exec solucion-db-1 psql -U alumno cursodocker -c "DELETE FROM tareas;"
gunzip -c /tmp/prueba.sql.gz | docker exec -i solucion-db-1 psql -U alumno cursodocker
curl https://TU-DOMINIO/tareas     # las tareas vuelven
```

### Errores típicos

- **El certificado no se emite**: el puerto 80 debe estar abierto y el dominio resolver a tu IP (Let's Encrypt usa el reto HTTP-01). Mira `docker compose logs traefik`.
- **502 Bad Gateway**: la app aún no está `healthy` o el `loadbalancer.server.port` no es 5000.
- **`/tareas` da error de tabla**: el volumen `pgdata` ya existía sin el esquema → `docker compose down -v` y vuelve a levantar para reejecutar `init.sql`.

</details>

---

¡Enhorabuena por completar el **Curso de Docker**! 🐳

[Volver al readme del día](readme.md) | [Índice del curso](../README.md)
