# Día 21 · Reto — Construye una imagen multi-arch

> Parte del [Día 21 — Imágenes multiarquitectura](readme.md)

---

## Enunciado

Construye la app Flask del [Día 14](../14_App_Python_Completa/) para **dos arquitecturas**: `linux/amd64` y `linux/arm64`.

Como no puedes usar `--push` sin un registry, utiliza el **registry privado local** del [Día 20](../20_Registries/) (`localhost:5050`).

Tu tarea:

1. **Levantar el registry local** en `localhost:5050` (si no lo tienes corriendo del Día 20).
2. **Crear un builder** con `docker buildx create` que soporte múltiples plataformas.
3. **Construir la imagen** del Día 14 para `linux/amd64` y `linux/arm64`, enviándola al registry local con `--push`.
4. **Verificar el manifest** con `docker buildx imagetools inspect` y confirmar que aparecen ambas plataformas.

### Pistas

- El registry local necesita estar corriendo antes de hacer `--push`.
- Recuerda que el builder debe usar el driver `docker-container` (no el `docker` por defecto).
- El Dockerfile del Día 14 debería funcionar sin cambios para ambas plataformas, porque `python:3.12-slim` ya es una imagen multi-arch.
- La construcción para la plataforma emulada será más lenta. Es normal.

---

<details>
<summary>Solución</summary>

### 1. Levantar el registry local

Si no tienes el registry corriendo del Día 20:

```bash
docker run -d \
  --name registry \
  -p 5050:5000 \
  --restart unless-stopped \
  registry:2
```

Verificar que responde:

```bash
curl http://localhost:5050/v2/_catalog
```

```text
{"repositories":[]}
```

### 2. Crear el builder

```bash
# Crear un builder con driver docker-container
docker buildx create --name curso-builder --use

# Arrancar y verificar que soporta amd64 y arm64
docker buildx inspect --bootstrap
```

### 3. Construir la imagen multi-arch

Desde el directorio del Día 14 donde está el Dockerfile:

```bash
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t localhost:5050/cursodocker-app:multiarch \
  --push \
  ../14_App_Python_Completa/practica/proyecto/app/
```

> La construcción para la plataforma emulada (probablemente amd64 si estás en un Mac arm64) tardará más. Es normal, QEMU está emulando la otra arquitectura.

### 4. Verificar el manifest

```bash
docker buildx imagetools inspect localhost:5050/cursodocker-app:multiarch
```

```text
# Deberías ver algo como:
Name:      localhost:5050/cursodocker-app:multiarch
MediaType: application/vnd.oci.image.index.v1+json
Manifests:
  Name:      localhost:5050/cursodocker-app:multiarch@sha256:aaa...
  Platform:  linux/amd64

  Name:      localhost:5050/cursodocker-app:multiarch@sha256:bbb...
  Platform:  linux/arm64
```

Si aparecen ambas plataformas, la imagen multi-arch está lista.

### 5. Comprobar que el registry la tiene

```bash
curl http://localhost:5050/v2/_catalog
```

```text
{"repositories":["cursodocker-app"]}
```

### Limpieza

```bash
# Eliminar el builder
docker buildx rm curso-builder

# Parar el registry (si no lo necesitas)
docker stop registry && docker rm registry
```

</details>

---

[Volver al readme del día](readme.md) | [Día 22 — CI/CD con Docker](../22_CICD/)
