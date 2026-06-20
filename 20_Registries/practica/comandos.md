# Día 20 · Práctica — Comandos de registries

> Parte del [Día 20 — Registries](../readme.md)

---

## Login en Docker Hub

```bash
# Iniciar sesión (pide usuario y contraseña o token)
docker login

# Cerrar sesión
docker logout
```

---

## Etiquetar imágenes (tag)

```bash
# Etiquetar para Docker Hub
docker tag mi-app miusuario/mi-app:1.0.0

# Etiquetar para registry privado local
docker tag mi-app localhost:5050/mi-app:1.0.0
```

El formato es siempre: `registry/repositorio:tag`

- Docker Hub: `miusuario/mi-app:1.0.0` (se omite `docker.io/`)
- Registry privado: `localhost:5050/mi-app:1.0.0`

---

## Push — subir imágenes

### A Docker Hub

```bash
docker push miusuario/mi-app:1.0.0
```

### Al registry privado

```bash
docker push localhost:5050/mi-app:1.0.0
```

---

## Pull — descargar imágenes

### Desde Docker Hub

```bash
docker pull miusuario/mi-app:1.0.0
```

### Desde el registry privado

```bash
docker pull localhost:5050/mi-app:1.0.0
```

---

## Registry privado — levantar y gestionar

```bash
# Levantar el registry (desde practica/registry-privado/)
docker compose up -d

# Comprobar que responde
curl http://localhost:5050/v2/
# Respuesta: {}

# Listar todos los repositorios almacenados
curl http://localhost:5050/v2/_catalog
# {"repositories":["mi-app","otra-app"]}

# Listar tags de un repositorio concreto
curl http://localhost:5050/v2/mi-app/tags/list
# {"name":"mi-app","tags":["1.0.0","1.1.0"]}

# Parar el registry
docker compose down

# Parar y borrar los datos almacenados
docker compose down -v
```

---

## Flujo completo: build, tag, push, pull

```bash
# 1. Construir
docker build -t mi-app .

# 2. Etiquetar
docker tag mi-app localhost:5050/mi-app:1.0.0

# 3. Subir
docker push localhost:5050/mi-app:1.0.0

# 4. Borrar la imagen local (para simular otro equipo)
docker rmi localhost:5050/mi-app:1.0.0

# 5. Descargar desde el registry
docker pull localhost:5050/mi-app:1.0.0

# 6. Verificar
docker images | grep mi-app
```
