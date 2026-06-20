# Día 20 · Reto — Publica tu imagen

> Parte del [Día 20 — Registries](readme.md)

---

## Objetivo

Practicar el flujo completo de **tag, push y pull** usando un registry
privado local.

---

## Parte 1 — Registry privado

1. Levanta el registry privado con el `docker-compose.yml` de la práctica.
2. Toma la imagen de la app del Día 14 (o cualquier imagen local que
   tengas, por ejemplo `alpine`).
3. Etiquétala apuntando a `localhost:5050`.
4. Haz `push` al registry privado.
5. Verifica que aparece usando la API del catálogo con `curl`.
6. Borra la imagen local y haz `pull` desde el registry para confirmar
   que funciona.

## Parte 2 — Bonus: Docker Hub

Si tienes cuenta en Docker Hub:

1. Haz `docker login`.
2. Etiqueta la misma imagen con tu usuario de Hub.
3. Haz `push` a Docker Hub.
4. Comprueba en `hub.docker.com` que tu imagen aparece.

---

<details>
<summary>Solución</summary>

### Parte 1

```bash
# 1. Levantar el registry
cd practica/registry-privado
docker compose up -d

# 2. Etiquetar una imagen existente
docker tag alpine localhost:5050/mi-alpine:1.0

# 3. Subir al registry privado
docker push localhost:5050/mi-alpine:1.0

# 4. Verificar con la API
curl http://localhost:5050/v2/_catalog
# {"repositories":["mi-alpine"]}

curl http://localhost:5050/v2/mi-alpine/tags/list
# {"name":"mi-alpine","tags":["1.0"]}

# 5. Borrar la imagen local
docker rmi localhost:5050/mi-alpine:1.0

# 6. Descargar desde el registry
docker pull localhost:5050/mi-alpine:1.0

# 7. Comprobar que está
docker images | grep mi-alpine

# 8. Limpiar
docker compose down -v
```

### Parte 2 (Bonus — Docker Hub)

```bash
# Login
docker login

# Etiquetar (sustituye "miusuario" por tu usuario real)
docker tag alpine miusuario/mi-alpine:1.0

# Subir
docker push miusuario/mi-alpine:1.0

# Comprobar en https://hub.docker.com/r/miusuario/mi-alpine
```

</details>

---

[Volver al readme del día](readme.md) | [Día 21 — Multiarquitectura](../21_Multiarquitectura/)
