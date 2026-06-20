## Task 20: Día 19 — `19_Seguridad`

**Files:** `19_Seguridad/readme.md`, `practica/Dockerfile.norootuser`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** por qué no correr como root; crear y usar un usuario no-root (`USER`); principio de mínimo privilegio; `--read-only`, `--cap-drop`; Docker secrets vs variables de entorno; escanear vulnerabilidades con Trivy y/o Docker Scout; usar imágenes oficiales/confiables y fijar versiones; no meter secretos en la imagen.

**practica/:** Dockerfile de la app con usuario no-root; `comandos.md` con un escaneo Trivy.

**reto.md:** endurecer el Dockerfile de la app (no-root + base mínima) y escanearlo. Solución incluida.

**Verification:** sintaxis `USER`/`cap-drop` correcta; comando de Trivy correcto.

