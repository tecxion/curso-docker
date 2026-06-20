# Chuleta de Comandos Docker

Referencia rápida con los comandos más usados de Docker y Docker Compose, agrupados por categoría.

> Usa `docker <comando> --help` para ver todas las opciones disponibles de cualquier comando.

---

## Contenedores

| Comando | Descripción |
|---------|-------------|
| `docker run <imagen>` | Crea y arranca un contenedor a partir de una imagen. |
| `docker run -d <imagen>` | Arranca el contenedor en modo detached (en segundo plano). |
| `docker run -it <imagen> bash` | Arranca el contenedor en modo interactivo con una terminal. |
| `docker run --name <nombre> <imagen>` | Asigna un nombre al contenedor. |
| `docker run -p 8080:80 <imagen>` | Publica el puerto 80 del contenedor en el puerto 8080 del host. |
| `docker run -e VARIABLE=valor <imagen>` | Pasa una variable de entorno al contenedor. |
| `docker run --env-file .env <imagen>` | Carga variables de entorno desde un archivo `.env`. |
| `docker run -v <volumen>:/ruta <imagen>` | Monta un volumen en la ruta indicada del contenedor. |
| `docker run -v $(pwd):/app <imagen>` | Monta el directorio actual como bind mount. |
| `docker run --rm <imagen>` | Elimina el contenedor automáticamente al detenerse. |
| `docker ps` | Lista los contenedores que están corriendo. |
| `docker ps -a` | Lista todos los contenedores (incluyendo los detenidos). |
| `docker start <nombre\|id>` | Arranca un contenedor detenido. |
| `docker stop <nombre\|id>` | Detiene un contenedor de forma limpia (señal SIGTERM). |
| `docker restart <nombre\|id>` | Reinicia un contenedor. |
| `docker rm <nombre\|id>` | Elimina un contenedor detenido. |
| `docker rm -f <nombre\|id>` | Fuerza la eliminación aunque esté corriendo. |
| `docker logs <nombre\|id>` | Muestra los logs del contenedor. |
| `docker logs -f <nombre\|id>` | Sigue los logs en tiempo real (como `tail -f`). |
| `docker logs --tail 100 <nombre\|id>` | Muestra las últimas 100 líneas de logs. |
| `docker exec -it <nombre\|id> bash` | Abre una terminal interactiva dentro de un contenedor en ejecución. |
| `docker exec <nombre\|id> <comando>` | Ejecuta un comando dentro del contenedor. |
| `docker inspect <nombre\|id>` | Muestra información detallada del contenedor en formato JSON. |
| `docker stats` | Muestra el uso de CPU, memoria y red de los contenedores en tiempo real. |
| `docker top <nombre\|id>` | Muestra los procesos que corren dentro del contenedor. |
| `docker cp <nombre>:/ruta ./local` | Copia un archivo desde el contenedor al host. |
| `docker cp ./local <nombre>:/ruta` | Copia un archivo desde el host al contenedor. |

---

## Imágenes

| Comando | Descripción |
|---------|-------------|
| `docker images` | Lista las imágenes disponibles en tu máquina. |
| `docker pull <imagen>` | Descarga una imagen de Docker Hub (o de otro registry). |
| `docker pull <imagen>:<tag>` | Descarga una versión específica de una imagen. |
| `docker rmi <imagen>` | Elimina una imagen local. |
| `docker rmi -f <imagen>` | Fuerza la eliminación aunque haya contenedores que la usen. |
| `docker image inspect <imagen>` | Muestra información detallada de una imagen. |
| `docker image history <imagen>` | Muestra las capas (layers) de una imagen. |
| `docker tag <imagen> <nuevo-nombre>:<tag>` | Crea un alias (tag) para una imagen. |
| `docker push <usuario>/<imagen>:<tag>` | Sube una imagen a Docker Hub. |
| `docker login` | Inicia sesión en Docker Hub (o en otro registry). |
| `docker logout` | Cierra la sesión del registry. |
| `docker search <término>` | Busca imágenes en Docker Hub desde la terminal. |
| `docker save -o imagen.tar <imagen>` | Exporta una imagen a un archivo `.tar`. |
| `docker load -i imagen.tar` | Importa una imagen desde un archivo `.tar`. |

---

## Volúmenes

| Comando | Descripción |
|---------|-------------|
| `docker volume create <nombre>` | Crea un volumen nombrado. |
| `docker volume ls` | Lista todos los volúmenes. |
| `docker volume inspect <nombre>` | Muestra información detallada de un volumen. |
| `docker volume rm <nombre>` | Elimina un volumen (debe estar sin usar). |
| `docker volume prune` | Elimina todos los volúmenes no usados por ningún contenedor. |

---

## Redes

| Comando | Descripción |
|---------|-------------|
| `docker network ls` | Lista todas las redes Docker. |
| `docker network create <nombre>` | Crea una red bridge personalizada. |
| `docker network inspect <nombre>` | Muestra información detallada de una red. |
| `docker network connect <red> <contenedor>` | Conecta un contenedor a una red. |
| `docker network disconnect <red> <contenedor>` | Desconecta un contenedor de una red. |
| `docker network rm <nombre>` | Elimina una red. |
| `docker network prune` | Elimina todas las redes que no usan ningún contenedor. |

---

## Docker Compose

> Todos los comandos de Compose se ejecutan desde el directorio donde está el archivo `docker-compose.yml` (Compose también reconoce el nombre `compose.yml`).

| Comando | Descripción |
|---------|-------------|
| `docker compose up` | Crea e inicia todos los servicios definidos en el Compose. |
| `docker compose up -d` | Inicia los servicios en modo detached (segundo plano). |
| `docker compose up --build` | Reconstruye las imágenes antes de arrancar los servicios. |
| `docker compose down` | Detiene y elimina los contenedores y redes creados por Compose. |
| `docker compose down -v` | También elimina los volúmenes (¡cuidado, borra datos!). |
| `docker compose ps` | Lista el estado de los servicios del Compose. |
| `docker compose logs` | Muestra los logs de todos los servicios. |
| `docker compose logs -f <servicio>` | Sigue los logs de un servicio concreto en tiempo real. |
| `docker compose exec <servicio> bash` | Abre una terminal en el contenedor del servicio. |
| `docker compose restart <servicio>` | Reinicia un servicio sin recrear el contenedor. |
| `docker compose stop` | Detiene los servicios sin eliminarlos. |
| `docker compose start` | Arranca servicios previamente detenidos. |
| `docker compose build` | Construye o reconstruye las imágenes de los servicios. |
| `docker compose pull` | Descarga las imágenes más recientes definidas en el Compose. |
| `docker compose config` | Valida y muestra la configuración del Compose completa. |
| `docker compose run <servicio> <comando>` | Lanza un comando puntual en un servicio nuevo (útil para migraciones). |

---

## Build y Buildx (multi-arquitectura)

| Comando | Descripción |
|---------|-------------|
| `docker build -t <nombre>:<tag> .` | Construye una imagen desde el Dockerfile en el directorio actual. |
| `docker build -t <nombre>:<tag> -f Dockerfile.prod .` | Usa un Dockerfile con nombre personalizado. |
| `docker build --no-cache -t <nombre> .` | Construye sin usar la caché de capas. |
| `docker build --target <etapa> .` | En un multi-stage build, construye solo hasta la etapa indicada. |
| `docker buildx ls` | Lista los builders disponibles (para multi-arquitectura). |
| `docker buildx create --use --name multiarch` | Crea y activa un builder con soporte multi-arquitectura. |
| `docker buildx build --platform linux/amd64,linux/arm64 -t <usuario>/<imagen>:<tag> --push .` | Construye y publica una imagen para amd64 y arm64 simultáneamente. |
| `docker buildx imagetools inspect <imagen>` | Muestra las plataformas soportadas por una imagen multi-arquitectura. |

---

## Sistema y limpieza

| Comando | Descripción |
|---------|-------------|
| `docker version` | Muestra la versión del cliente y del servidor Docker. |
| `docker info` | Muestra información detallada del sistema Docker. |
| `docker system df` | Muestra el espacio en disco usado por Docker (imágenes, contenedores, volúmenes). |
| `docker system prune` | Elimina contenedores detenidos, redes sin usar e imágenes huérfanas. |
| `docker system prune -a` | Como el anterior, pero también elimina todas las imágenes sin contenedores activos. |
| `docker system prune --volumes` | Como el anterior, e incluye también los volúmenes sin usar. |
| `docker container prune` | Elimina todos los contenedores detenidos. |
| `docker image prune` | Elimina las imágenes huérfanas (sin tag). |
| `docker image prune -a` | Elimina todas las imágenes no usadas por ningún contenedor. |

---

## Referencia de flags comunes

| Flag | Descripción |
|------|-------------|
| `-d` | Detached: ejecuta en segundo plano. |
| `-it` | Interactivo + TTY: abre una sesión de terminal. |
| `-p host:contenedor` | Publica un puerto del contenedor en el host. |
| `-v nombre:/ruta` | Monta un volumen nombrado. |
| `-v $(pwd):/ruta` | Monta el directorio actual como bind mount. |
| `-e VARIABLE=valor` | Define una variable de entorno. |
| `--env-file archivo` | Carga variables de entorno desde un archivo. |
| `--name nombre` | Asigna un nombre al contenedor. |
| `--rm` | Elimina el contenedor al detenerse. |
| `--network nombre` | Conecta el contenedor a una red específica. |
| `--restart unless-stopped` | Reinicia el contenedor automáticamente salvo que lo pares a mano. |
| `--user usuario` | Especifica el usuario con el que corre el proceso dentro del contenedor. |

---

> Para una referencia completa, consulta la [documentación oficial de Docker](https://docs.docker.com/reference/).
