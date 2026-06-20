## Task 22: Día 21 — `21_Multiarquitectura`

**Files:** `21_Multiarquitectura/readme.md`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** por qué la arquitectura importa (amd64 vs arm64 de la Raspberry Pi); qué es `docker buildx`; crear un builder; `buildx build --platform linux/amd64,linux/arm64 --push`; QEMU/emulación; verificar manifest multi-arch; el caso real: construir en el PC y desplegar en la Pi.

**practica/comandos.md:** crear builder y construir/publicar la imagen de la app para amd64 + arm64.

**reto.md:** construir y publicar la imagen de la app como multi-arch y verificar el manifest. Solución incluida.

**Verification:** sintaxis de `buildx --platform` correcta; pasos de builder correctos.

