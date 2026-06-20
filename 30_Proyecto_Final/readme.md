# Día 30 — Proyecto final

Has llegado al último día. Hace 30 días ejecutaste tu primer `docker run hello-world`; hoy vas a desplegar una aplicación real, en tu propio servidor, con HTTPS, copias de seguridad automáticas y monitorización. Eso es exactamente lo que hace un equipo de operaciones en producción.

---

## El viaje, de un vistazo

```text
Fase 1 · Fundamentos          Días 01-06   contenedores, imágenes, Dockerfile
Fase 2 · Datos y redes        Días 07-13   volúmenes, redes, Compose, PostgreSQL
Fase 3 · App real             Días 14-17   la app completa, multistage, optimización, Nginx
Fase 4 · Distribución/CI      Días 18-22   logs, seguridad, registries, multi-arch, CI/CD
Fase 5 · Despliegue real      Días 23-26   servidor, deploy, dominio+HTTPS, backups
Fase 6 · Escala y cierre      Días 27-30   Swarm, Kubernetes, monitorización, PROYECTO
```

De `hello-world` a un despliegue de producción. Hoy lo juntas todo.

---

## Enunciado del proyecto final

Despliega la app **Flask + PostgreSQL** del curso en **tu servidor** (Raspberry Pi, PC viejo con Ubuntu, o VPS) cumpliendo **todo** lo siguiente:

1. **Imagen multi-arquitectura** construida con `buildx` y publicada en tu registry (Docker Hub o registry privado). — *Días 20, 21*
2. **Despliegue de producción** con un `docker-compose` que usa la imagen del registry (no `build`), con `restart: always`, healthchecks y rotación de logs. — *Día 24*
3. **Reverse proxy + HTTPS** con Traefik y un certificado válido de Let's Encrypt, sobre un dominio (subdominio DuckDNS o tu dominio). Redirección HTTP→HTTPS. — *Día 25*
4. **Backups automáticos** de la base de datos con `pg_dump` + cron, con rotación. — *Día 26*
5. **Monitorización** con Prometheus + Grafana + cAdvisor + node-exporter, con al menos un dashboard. — *Día 29*

La solución de referencia completa está en [`practica/solucion/`](practica/solucion/).

---

## Criterios de "hecho" (checklist de aceptación)

Tu proyecto está terminado cuando puedes marcar **todas** estas casillas:

- [ ] `curl https://TU-DOMINIO/salud` devuelve `{"status":"ok"}` **con candado válido** (certificado de Let's Encrypt, no autofirmado).
- [ ] `curl https://TU-DOMINIO/tareas` devuelve las tareas desde PostgreSQL.
- [ ] Una petición a `http://TU-DOMINIO` (sin la s) **redirige** a `https://`.
- [ ] La app corre desde una **imagen del registry** (`docker compose config` muestra `image:`, no `build:`), y es **multi-arch** (`docker buildx imagetools inspect` muestra amd64 y arm64).
- [ ] Todos los servicios tienen `restart: always` y arrancan solos tras reiniciar el servidor.
- [ ] La base de datos **no** expone puerto al host (solo es accesible por la red interna).
- [ ] Existe un **backup** reciente (`ls` en la carpeta de backups muestra un `.sql.gz` del día) y el cron está configurado (`crontab -l`).
- [ ] Has probado **restaurar** un backup y los datos vuelven (borrar → restaurar → las tareas reaparecen).
- [ ] **Grafana** carga en su puerto/subdominio y muestra métricas de CPU/memoria de los contenedores.
- [ ] El firewall (`ufw status`) solo permite los puertos necesarios (22, 80, 443).

---

## Cómo desplegar la solución de referencia

Resumen (los detalles, en [`practica/solucion/README.md`](practica/solucion/README.md)):

```bash
# 1. Construir y publicar la imagen multi-arch (desde tu máquina de desarrollo)
docker buildx build --platform linux/amd64,linux/arm64 \
  -t TU_USUARIO/cursodocker-app:1.0 --push ./app

# 2. En el servidor: clonar/copiar solucion/, preparar variables y certificado
cp .env.prod.example .env.prod      # y edita las credenciales
touch traefik/acme.json && chmod 600 traefik/acme.json

# 3. Levantar la app con Traefik + HTTPS
docker compose --env-file .env.prod up -d

# 4. Levantar la monitorización
docker compose -f docker-compose.monitoring.yml up -d

# 5. Programar el backup diario
crontab -e
# 0 3 * * * /ruta/a/solucion/backup.sh >> /home/usuario/backups/backup.log 2>&1
```

---

## Ideas de ampliación

Cuando lo tengas funcionando, sube el listón:

- **CI/CD completo** (Día 22): que un `git push` reconstruya la imagen multi-arch y la publique sola.
- **Auto-despliegue**: Watchtower (Día 26) para que el servidor actualice la imagen cuando publiques una nueva.
- **Alertas** (Día 29): que Grafana/Alertmanager te avise por Telegram si la CPU o el disco se disparan.
- **Grafana detrás de Traefik** con su propio subdominio y HTTPS, en lugar de un puerto suelto.
- **Alta disponibilidad**: pasa el despliegue a un Swarm (Día 27) de varias Pis con réplicas.
- **Más app**: añade endpoints (POST /tareas del reto del Día 14), una pequeña interfaz web, o conéctalo con el [Curso de Python](https://github.com/tecxion/Curso-Python).

---

## Cierre

Empezaste sin saber qué era un contenedor. Ahora sabes construir imágenes optimizadas y seguras, orquestar varios servicios, publicarlos en registries, automatizar su construcción, desplegarlos en un servidor real con HTTPS, respaldarlos y monitorizarlos. Ese conjunto de habilidades es justo lo que se pide en el mundo real para "desplegar aplicaciones".

Lo que viene ahora depende de ti: profundiza en Kubernetes, monta tu homelab con varias Pis, automatiza tu propio software, o aplica todo esto a tus proyectos del [Curso de Python](https://github.com/tecxion/Curso-Python).

Gracias por llegar hasta el Día 30. **Ahora ve y despliega algo tuyo.** 🐳

---

[Volver al índice del curso](../README.md) | [El reto final](reto.md)
