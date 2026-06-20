# Día 04 — Reto: Comparar imágenes Python

## Objetivo

Descargar dos variantes de Python, comparar sus tamaños y entender por qué difieren.

---

## Enunciado

1. Descarga las imágenes `python:3.12-slim` y `python:3.12-alpine`.
2. Usa `docker images` para ver sus tamaños.
3. Responde: ¿cuánto ocupa cada una? ¿Por qué la diferencia?
4. Inspecciona las capas de ambas con `docker history` y compara el número de capas y el tamaño de la capa base.
5. Limpia `python:3.12-alpine` cuando hayas terminado (`python:3.12-slim` la usarás en días siguientes).

---

## Pistas

- El tag `-slim` indica una versión de Debian con paquetes no esenciales eliminados.
- El tag `-alpine` usa un sistema operativo completamente diferente llamado Alpine Linux.
- Busca en `docker history` la capa más antigua (la base) y compara sus tamaños.

---

<details>
<summary>Solución</summary>

### Paso 1 — Descargar las imágenes

```bash
docker pull python:3.12-slim
docker pull python:3.12-alpine
```

### Paso 2 — Comparar tamaños

```bash
docker images | grep python
```

```text
python   3.12-alpine   6d43704baacd   3 days ago    79.5MB
python   3.12-slim     d764629ce0dd   8 days ago    205MB
```

`python:3.12-slim` ocupa **205 MB** y `python:3.12-alpine` ocupa **79.5 MB**.
Es decir, la imagen slim ocupa unas **2,6 veces** lo que la alpine (205 ÷ 79,5 ≈ 2,6).

### Paso 3 — Comparar capas base

```bash
docker history python:3.12-slim
```

La capa base (la más antigua, al final de la lista) pesa **109 MB** y es Debian Trixie.

```bash
docker history python:3.12-alpine
```

La capa base de Alpine pesa **9.31 MB** — un sistema operativo completo en menos de 10 MB.

### Paso 4 — Por qué difieren

| Característica | `python:3.12-slim` | `python:3.12-alpine` |
|---|---|---|
| Sistema operativo base | Debian Trixie (recortado) | Alpine Linux 3.24 |
| Tamaño de la base | 109 MB | 9.31 MB |
| Tamaño total | 205 MB | 79.5 MB |
| Librería C | glibc (GNU) | musl libc |
| Shell | bash | /bin/sh (BusyBox) |
| Gestor de paquetes | apt | apk |

**Alpine** usa:
- **musl libc** en lugar de la glibc de GNU. Es una implementación minimalista de la librería C estándar.
- **BusyBox**: un único binario que incluye decenas de utilidades Unix (ls, sh, wget, etc.) en muy poco espacio.
- Solo instala lo imprescindible; sin documentación, sin cachés de apt, sin locales.

**Slim** es Debian con los paquetes no esenciales eliminados, pero mantiene glibc. Esto lo hace compatible con más paquetes Python que compilan extensiones nativas (como `cryptography`, `psycopg2`, `numpy`). Por eso lo usamos como imagen base del proyecto del curso.

> **Conclusión:** Alpine es más pequeña, pero con Python puede dar problemas al instalar paquetes que requieren compilación nativa, porque están precompilados para glibc y en Alpine hay que recompilarlos desde cero. Para producción con Flask + PostgreSQL, `python:3.12-slim` es la elección más robusta.

### Paso 5 — Limpiar Alpine

```bash
docker rmi python:3.12-alpine
```

</details>
