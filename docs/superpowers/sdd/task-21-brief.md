## Task 21: Día 20 — `20_Registries`

**Files:** `20_Registries/readme.md`, `practica/registry-privado/docker-compose.yml`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** qué es un registry; Docker Hub: `login`, `tag`, `push`, `pull`; nombrado `usuario/imagen:tag` y versionado semántico; montar un **registry privado** propio con `registry:2` (con volumen); autenticación básica (htpasswd); push/pull contra el registry privado; cuándo usar Hub vs privado (p. ej. para tu Raspberry Pi).

**practica/:** compose del registry privado; `comandos.md` con tag/push/pull a Hub y al privado.

**reto.md:** publicar la imagen de la app en tu Docker Hub y también en el registry privado local. Solución incluida.

**Verification:** flujo tag→push→pull correcto; compose del registry válido.

