# Día 19 · Práctica — Comandos de seguridad

> Parte del [Día 19 — Seguridad de contenedores](../readme.md)

---

## Ejecutar contenedor con filesystem de solo lectura

```bash
docker run --read-only --tmpfs /tmp mi-app-segura
```

Si la app necesita escribir en más directorios temporales, añade más `--tmpfs`:

```bash
docker run --read-only --tmpfs /tmp --tmpfs /var/cache mi-app-segura
```

---

## Eliminar capabilities

Eliminar todas las capabilities y devolver solo las necesarias:

```bash
docker run --cap-drop ALL --cap-add NET_BIND_SERVICE mi-app-segura
```

Si la app no necesita escuchar en puertos < 1024 (como es el caso de Flask en el puerto 5000), no hace falta devolver ninguna capability:

```bash
docker run --cap-drop ALL mi-app-segura
```

---

## Impedir escalada de privilegios

```bash
docker run --security-opt no-new-privileges mi-app-segura
```

---

## Combinación completa de opciones de seguridad

```bash
docker run -d \
  --name app-segura \
  --read-only \
  --tmpfs /tmp \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  -p 5001:5000 \
  mi-app-segura
```

---

## Escaneo con Docker Scout

Docker Scout viene integrado con Docker Desktop.

```bash
# Vista rápida de vulnerabilidades
docker scout quickview mi-app-segura

# Listado completo de CVEs
docker scout cves mi-app-segura
```

---

## Escaneo con Trivy

```bash
# Escaneo básico (requiere tener trivy instalado)
trivy image mi-app-segura

# Alternativa: ejecutar Trivy como contenedor
docker run --rm \
  -v /var/run/docker.sock:/var/run/docker.sock \
  aquasec/trivy image mi-app-segura
```

---

## Buscar secretos filtrados en las capas de la imagen

```bash
docker history --no-trunc mi-app-segura
```

Busca líneas sospechosas como `COPY .env`, `ARG PASSWORD=...` o cualquier credencial visible en la salida.

---

## Verificar que el contenedor corre como usuario no-root

```bash
# Debe devolver "appuser"
docker run --rm mi-app-segura whoami

# Información completa del usuario
docker run --rm mi-app-segura id
# Salida esperada: uid=1001(appuser) gid=1001(appuser) groups=1001(appuser)
```
