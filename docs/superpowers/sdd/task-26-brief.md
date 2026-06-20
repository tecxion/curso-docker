## Task 26: Día 25 — `25_Dominio_Y_HTTPS`

**Files:** `25_Dominio_Y_HTTPS/readme.md`, `practica/traefik/docker-compose.yml`, `practica/traefik/traefik.yml`, `reto.md`.

**readme.md — secciones:** DNS básico y cómo apuntar un dominio a tu IP; **dominio dinámico gratis con DuckDNS** (para IP doméstica cambiante de la Pi); abrir puertos 80/443 en el router (port forwarding); reverse proxy de producción: **Traefik** (o mención a Nginx Proxy Manager como alternativa con UI); certificados **Let's Encrypt** automáticos; etiquetas de Traefik en los servicios; forzar HTTPS.

**practica/traefik/:** compose con Traefik + la app, con labels para routing y TLS automático; `traefik.yml` con el resolver ACME.

**reto.md:** publicar la app con un subdominio DuckDNS y HTTPS válido. Solución incluida.

**Verification:** labels de Traefik y config ACME correctas; pasos de DuckDNS/port forwarding correctos.

