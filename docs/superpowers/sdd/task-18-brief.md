## Task 18: Día 17 — `17_Nginx_Reverse_Proxy`

**Files:** `17_Nginx_Reverse_Proxy/readme.md`, `practica/nginx/default.conf`, `practica/docker-compose.yml`, `reto.md`.

**readme.md — secciones:** qué es un reverse proxy y por qué; Nginx delante de la app Flask; `proxy_pass` a un servicio de Compose por nombre; servir estáticos desde Nginx; añadir el servicio `nginx` al compose; exponer solo Nginx al exterior.

**practica/:** `default.conf` con `proxy_pass http://app:5000`; compose con `app`, `db`, `nginx`.

**reto.md:** servir un archivo estático (logo/HTML) directamente desde Nginx además de proxear la app. Solución incluida.

**Verification:** `proxy_pass` apunta al nombre de servicio; YAML/conf válidos; (si hay Docker) Nginx sirve la app en el puerto 80.

