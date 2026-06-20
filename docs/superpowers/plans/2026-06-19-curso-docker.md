# Curso de Docker — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir un curso de Docker en español de 30 días, alojable en GitHub, que lleve al alumno de cero hasta desplegar una app Python + PostgreSQL en un servidor casero (Raspberry Pi / PC viejo) o un VPS cloud.

**Architecture:** Repositorio de contenido didáctico. Una carpeta numerada por día (`NN_Nombre`), cada una con `readme.md` (teoría), `practica/` (archivos ejecutables reales) y `reto.md` (ejercicio con solución). Un único proyecto Flask + PostgreSQL evoluciona como hilo conductor desde el Día 06 hasta el proyecto final del Día 30.

**Tech Stack:** Markdown, Docker, Docker Compose, Python 3 + Flask, PostgreSQL, Nginx, Traefik / Nginx Proxy Manager, GitHub Actions, Docker Swarm, k3s/Kubernetes, Prometheus + Grafana. Repo en git para GitHub.

## Global Constraints

- **Idioma:** español; términos técnicos en inglés (igual que el Curso de Python).
- **Tono:** principiante y paso a paso al inicio; dificultad creciente día a día.
- **Nombres de carpeta de día:** `NN_Nombre_Del_Tema`, dos dígitos, `snake_case` con mayúscula inicial por palabra. Ej.: `01_Que_es_Docker`.
- **Archivo de teoría:** siempre `readme.md` en minúsculas dentro de cada día.
- **Cada día contiene:** `readme.md` + (salvo días conceptuales) carpeta `practica/` con archivos reales + `reto.md` con enunciado **y solución incluida**.
- **Hilo conductor:** app web **Flask + PostgreSQL**; nace en Día 06 y evoluciona hasta el Día 30. No reintroducir el stack desde cero cada día: reutilizar y ampliar.
- **Imagen base de la app:** `python:3.12-slim` (se enseñan `alpine`/`distroless` en Día 16).
- **Enfoque de despliegue:** self-hosting (Raspberry Pi / PC viejo, ARM64) + VPS cloud. Dar peso a multi-arquitectura, DuckDNS y Let's Encrypt.
- **Enlaces cruzados:** referenciar el [Curso de Python](https://github.com/tecxion/Curso-Python) donde aparezca código Python.
- **No enseñar a programar en Python:** el código se entrega hecho y comentado.
- **Docker Desktop:** es la herramienta recomendada para Windows/Mac. Presentarlo
  explícitamente desde el Día 01/02 y enseñar su interfaz gráfica (pestañas
  Containers, Images, Volumes) en paralelo a la CLI durante los primeros días, de
  modo que el principiante pueda ver visualmente lo que hace cada comando.
- **git / commits:** el repositorio **todavía NO está inicializado** (decisión del
  usuario). NO ejecutar `git init` ni `git commit` durante la ejecución. Los
  commits quedan **diferidos**: cuando el usuario lo pida, se hará `git init` y un
  commit inicial. Donde el patrón de tarea diga "Commit", se omite por ahora.
- **Verificación:** Docker Desktop **está instalado y corriendo** (Docker 29.5.3,
  Compose v5.1.4). La verificación por defecto **incluye ejecutar de verdad** los
  ejemplos relevantes (`docker build`, `docker compose up`, `curl`) además de los
  checks de contenido (estructura, enlaces, validez de Dockerfiles/YAML). Limpiar
  recursos tras verificar (`docker compose down`, `docker rm`, etc.). Donde no sea
  ejecutable en este Mac (VPS real, cluster de varias Pis, ARM físico), verificar
  lo que sí corra localmente (p. ej. k3s/minikube, `swarm init` local, `buildx`).

## File Structure

```
Curso-Docker/
├── .gitignore                  # ignora __pycache__, .env, *.pyc, datos de volúmenes locales
├── README.md                   # portada + índice de los 30 días
├── INSTALACION.md              # guía: Docker Desktop / Linux consola / VirtualBox
├── COMANDOS.md                 # chuleta de comandos Docker + Compose
├── recursos/                   # imágenes y diagramas (.md placeholder inicial)
├── 01_Que_es_Docker/
│   └── readme.md
├── 02_Instalacion/
│   ├── readme.md
│   └── reto.md
├── 03_Primeros_Comandos/
│   ├── readme.md
│   ├── practica/
│   └── reto.md
│   ... (mismo patrón para cada día)
└── 30_Proyecto_Final/
    ├── readme.md
    ├── practica/
    └── reto.md
```

Responsabilidad de cada pieza:
- **README.md** — única puerta de entrada: vende el curso y enlaza todo.
- **INSTALACION.md / COMANDOS.md** — referencias transversales citadas desde varios días.
- **NN_*/readme.md** — teoría autocontenida de un solo tema.
- **NN_*/practica/** — artefactos ejecutables de ese día (Dockerfiles, compose, código).
- **NN_*/reto.md** — práctica evaluable con solución.

---

## Task 1: Esqueleto del repositorio y archivos raíz

**Files:**
- Create: `.gitignore`, `README.md`, `INSTALACION.md`, `COMANDOS.md`, `recursos/.gitkeep`
- Create: las 30 carpetas de día con un `readme.md` mínimo (título + "En construcción") como esqueleto navegable.

**Interfaces:**
- Produces: estructura de carpetas y los enlaces del índice del `README.md` que el resto de tareas rellenan. Nombres de carpeta exactos definidos en la sección "Currículo" (Tasks 2–31).

> Sin `git init` (decisión del usuario). El `.gitignore` se crea igualmente para que sirva cuando se inicialice git más adelante.

- [ ] **Step 1: Crear `.gitignore`**

Contenido: `__pycache__/`, `*.pyc`, `.env`, `*.env` (excepto `!.env.example`), `data/`, `pgdata/`, `.DS_Store`.

- [ ] **Step 2: Crear las 30 carpetas con `readme.md` esqueleto**

Crear `01_Que_es_Docker/` … `30_Proyecto_Final/` (nombres exactos en Tasks 2–31), cada una con un `readme.md` que contenga solo el título del día y una nota "En construcción". Crear `recursos/.gitkeep`.

- [ ] **Step 3: Escribir `README.md` (portada)**

Secciones obligatorias: título y presentación; a quién va dirigido y requisitos previos; **qué necesitas (Docker Desktop en Win/Mac)**; qué aprenderás / objetivos; cómo seguir el curso (orden, cómo usar `readme.md`/`practica/`/`reto.md`); **índice con enlace a cada uno de los 30 días** agrupados por las 6 fases; enlace al [Curso de Python](https://github.com/tecxion/Curso-Python); licencia y cómo contribuir.

- [ ] **Step 4: Escribir `INSTALACION.md`**

Secciones: **Docker Desktop en Windows** (descarga, instalación, WSL2, abrir la app, dashboard); **Docker Desktop en macOS** (Intel vs Apple Silicon, instalación, dashboard); recorrido por la interfaz de Docker Desktop (Containers, Images, Volumes, Settings); instalación nativa en Linux por consola (script oficial + post-instalación: grupo `docker`); máquina virtual con VirtualBox + Ubuntu (cuándo y por qué); verificación final con `docker run hello-world`; problemas comunes.

- [ ] **Step 5: Escribir `COMANDOS.md`**

Chuleta por categorías: contenedores, imágenes, volúmenes, redes, Compose, sistema (`prune`, `stats`), build/buildx. Cada comando con una línea de descripción.

- [ ] **Step 6: Verificación**

Comprobar: las 30 carpetas existen con el nombre exacto; todos los enlaces del índice del `README.md` resuelven a una carpeta existente; sin enlaces rotos. (Sin commit: git diferido.)

---

> **Patrón común para los Tasks 2–31 (un día por tarea):**
> Cada tarea produce `readme.md`, los archivos de `practica/` indicados, y `reto.md` (con solución).
> Pasos de cada tarea:
> 1. Escribir `readme.md` con las secciones indicadas.
> 2. Crear los archivos de `practica/` indicados.
> 3. Escribir `reto.md` (enunciado + solución plegada/al final).
> 4. Verificar: secciones presentes, enlaces/referencias correctos, YAML/Dockerfile válidos, y **ejecutar de verdad** los ejemplos que corran en este Mac (build/compose up/curl), limpiando después. Donde marque "(si hay Docker)" ahora SÍ se ejecuta.
> 5. (Commit diferido: no se hace `git commit` todavía.)

---

## Task 2: Día 01 — `01_Que_es_Docker`

**Files:** Create `01_Que_es_Docker/readme.md` (día conceptual: sin `practica/`, sin `reto.md`).

**readme.md — secciones:** ¿Qué problema resuelve Docker? ("funciona en mi máquina"); qué es un contenedor; contenedores vs máquinas virtuales (con diagrama/tabla); conceptos clave: imagen, contenedor, registry, Docker Engine, Docker Hub; **qué es Docker Desktop** (Engine + interfaz gráfica + Compose en una sola app, recomendado en Win/Mac) y cómo se relaciona con la CLI; flujo mental Dockerfile → imagen → contenedor; qué construiremos a lo largo del curso (presentar el proyecto Flask + PostgreSQL); resumen.

**Verification:** secciones presentes; la analogía VM vs contenedor es correcta; enlaza a `02_Instalacion`.

## Task 3: Día 02 — `02_Instalacion`

**Files:** Create `02_Instalacion/readme.md`, `02_Instalacion/reto.md`. (Sin `practica/`: la práctica es instalar.)

**readme.md — secciones:** resumen de los tres caminos (Desktop / Linux consola / VM) remitiendo a `INSTALACION.md` para el detalle; cómo elegir según tu sistema; **recorrido por Docker Desktop**: la ballena en la barra, el dashboard y las pestañas Containers / Images / Volumes, y dónde está la terminal; primer contenedor `docker run hello-world` explicado línea a línea **y verlo aparecer en la pestaña Containers/Images de Docker Desktop**; `docker version` / `docker info`; comprobar que todo funciona.

**reto.md:** dejar Docker instalado y ejecutar `hello-world` + un `docker run -it ubuntu bash` y salir; localizar el contenedor y la imagen en Docker Desktop. Solución: comandos y salida esperada, e indicación de dónde verlos en la GUI.

**Verification:** coherencia con `INSTALACION.md`; comandos correctos para Win/Mac/Linux.

## Task 4: Día 03 — `03_Primeros_Comandos`

**Files:** `03_Primeros_Comandos/readme.md`, `practica/comandos.md` (lista de comandos para copiar/pegar), `reto.md`.

**readme.md — secciones:** ciclo de vida de un contenedor (created→running→stopped→removed); `docker run` y flags `-d`, `-it`, `-p`, `--name`, `-e`, `--rm`; `ps` / `ps -a`; `stop`/`start`/`restart`; `rm`; `logs` (y `-f`); `exec -it` para entrar a un contenedor; ejemplo guiado levantando `nginx` y viéndolo en el navegador; **paralelismo con Docker Desktop**: hacer lo mismo desde la GUI (ver el contenedor en Containers, abrir sus logs, su terminal y el botón de borrar) para asociar cada comando con su equivalente visual.

**practica/comandos.md:** secuencia comentada que levanta nginx, lo inspecciona, entra con exec y lo borra.

**reto.md:** levantar un contenedor `nginx` con nombre propio en el puerto 8080, ver logs, entrar con exec, pararlo y borrarlo. Solución incluida.

**Verification:** flags correctos; el ejemplo de nginx publica puerto bien; (si hay Docker) la secuencia funciona.

## Task 5: Día 04 — `04_Imagenes`

**Files:** `04_Imagenes/readme.md`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** qué es una imagen; Docker Hub y cómo buscar imágenes oficiales; `pull`, `images`, `rmi`; tags y por qué `latest` es peligroso; capas (layers) y cómo se cachean/comparten; `docker history`; `docker image inspect` básico.

**practica/comandos.md:** descargar varias versiones de python, inspeccionar capas con `history`, limpiar.

**reto.md:** descargar `python:3.12-slim` y `python:3.12-alpine`, comparar tamaños con `docker images`, explicar la diferencia. Solución incluida.

**Verification:** explicación de capas correcta; tags reales existentes.

## Task 6: Día 05 — `05_Primer_Dockerfile`

**Files:** `05_Primer_Dockerfile/readme.md`, `practica/Dockerfile`, `practica/app.py` (script Python mínimo que imprime algo), `reto.md`.

**readme.md — secciones:** qué es un Dockerfile; `FROM`, `RUN`, `COPY`, `CMD`; `docker build -t nombre .`; el contexto de build (`.`); ejecutar la imagen creada; iterar (cambiar código → rebuild).

**practica/Dockerfile:** `FROM python:3.12-slim`, `WORKDIR /app`, `COPY app.py .`, `CMD ["python", "app.py"]`. **practica/app.py:** script que imprime un mensaje.

**reto.md:** modificar el script para que lea una variable de entorno y reconstruir. Solución incluida.

**Verification:** Dockerfile sintácticamente correcto; (si hay Docker) `docker build` + `docker run` imprime el mensaje.

## Task 7: Día 06 — `06_Dockerfile_A_Fondo`

**Files:** `06_Dockerfile_A_Fondo/readme.md`, `practica/Dockerfile`, `practica/app.py` (**primera versión de la app Flask: un endpoint `/` que devuelve "Hola"**), `practica/requirements.txt`, `practica/.dockerignore`, `reto.md`.

**readme.md — secciones:** `WORKDIR`, `ENV`, `ARG`, `EXPOSE`; `ENTRYPOINT` vs `CMD` (tabla comparativa); `.dockerignore` y por qué; instalar dependencias con `pip install -r requirements.txt`; **nace el proyecto: app Flask mínima** (referencia al Curso de Python para el código); construir y servir en `-p 5000:5000`.

**practica/:** Flask app con un endpoint, `requirements.txt` (`flask`), Dockerfile que copia requirements, instala y ejecuta, `.dockerignore`.

**reto.md:** añadir un segundo endpoint `/salud` que devuelva `{"status":"ok"}` y reconstruir. Solución incluida.

**Verification:** Dockerfile válido; requirements correcto; (si hay Docker) `curl localhost:5000` responde.

## Task 8: Día 07 — `07_Volumenes_Y_Persistencia`

**Files:** `07_Volumenes_Y_Persistencia/readme.md`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** por qué se pierden los datos al borrar un contenedor; bind mounts vs named volumes vs tmpfs (tabla); `-v` y `--mount`; `docker volume create/ls/inspect/rm`; ejemplo: persistir un fichero entre ejecuciones; cuándo usar cada tipo.

**practica/comandos.md:** crear un volumen, montarlo, escribir datos, recrear el contenedor y comprobar que persisten; ejemplo de bind mount con una carpeta local.

**reto.md:** montar una carpeta local en un contenedor nginx para servir un `index.html` propio. Solución incluida.

**Verification:** diferencia bind vs named correcta; rutas de ejemplo coherentes.

## Task 9: Día 08 — `08_Redes`

**Files:** `08_Redes/readme.md`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** drivers `bridge`, `host`, `none`; red bridge por defecto vs redes personalizadas; DNS interno (contenedores se ven por nombre); `docker network create/ls/inspect/connect`; publicar puertos vs comunicación interna; ejemplo: dos contenedores en la misma red que se hacen ping por nombre.

**practica/comandos.md:** crear red, levantar dos contenedores, comunicarlos por nombre.

**reto.md:** crear una red propia, levantar un contenedor `postgres` y otro que se conecte a él por nombre de servicio. Solución incluida.

**Verification:** DNS interno bien explicado; (si hay Docker) los contenedores se resuelven por nombre.

## Task 10: Día 09 — `09_Configuracion_Y_Variables`

**Files:** `09_Configuracion_Y_Variables/readme.md`, `practica/.env.example`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** configurar contenedores con `-e` y `--env-file`; archivos `.env` y por qué NO se suben a git; diferencia entre `ENV` (build) y variables de runtime; nociones de secretos (adelanto a Día 19); buenas prácticas (12-factor light).

**practica/:** `.env.example` con variables de la app (DB host, user, password); `comandos.md` mostrando `--env-file`.

**reto.md:** parametrizar la app Flask para leer el puerto desde una variable de entorno vía `.env`. Solución incluida.

**Verification:** `.env` en `.gitignore`; ejemplo de `--env-file` correcto.

## Task 11: Día 10 — `10_Bases_De_Datos`

**Files:** `10_Bases_De_Datos/readme.md`, `practica/comandos.md`, `practica/init.sql`, `reto.md`.

**readme.md — secciones:** levantar PostgreSQL con `docker run` (variables `POSTGRES_*`); conectarse con `psql` vía `exec`; persistir con volumen; scripts de inicialización (`/docker-entrypoint-initdb.d`); exponer el puerto para clientes externos.

**practica/:** `comandos.md` para levantar Postgres con volumen; `init.sql` que crea una tabla de ejemplo.

**reto.md:** levantar Postgres persistente, crear una tabla, borrar y recrear el contenedor y comprobar que los datos siguen. Solución incluida.

**Verification:** variables de Postgres correctas; (si hay Docker) los datos persisten.

## Task 12: Día 11 — `11_Docker_Compose_Intro`

**Files:** `11_Docker_Compose_Intro/readme.md`, `practica/docker-compose.yml`, `reto.md`.

**readme.md — secciones:** qué problema resuelve Compose; anatomía de `docker-compose.yml` (services, image, ports, environment, volumes); `docker compose up`/`down`/`ps`/`logs`; convertir un `docker run` largo en Compose; `up -d`.

**practica/docker-compose.yml:** un único servicio (p. ej. nginx o la app Flask) equivalente a un `docker run` visto antes.

**reto.md:** pasar a Compose el contenedor de Postgres del Día 10. Solución incluida.

**Verification:** YAML válido; (si hay Docker) `docker compose config` valida.

## Task 13: Día 12 — `12_Compose_Multicontenedor`

**Files:** `12_Compose_Multicontenedor/readme.md`, `practica/docker-compose.yml`, `practica/app/` (app Flask que conecta a Postgres), `practica/app/Dockerfile`, `practica/app/requirements.txt`, `practica/.env.example`, `reto.md`.

**readme.md — secciones:** definir varios servicios (app + db); `depends_on`; redes implícitas de Compose y conexión por nombre de servicio; volúmenes para la db; variables vía `.env`; **el proyecto pasa a multi-contenedor: Flask hablando con Postgres**.

**practica/:** compose con servicios `app` (build) y `db` (postgres); app Flask que hace una query simple a Postgres; `.env.example`.

**reto.md:** añadir un endpoint que cuente filas de una tabla en Postgres. Solución incluida.

**Verification:** la app referencia `db` por nombre de servicio; YAML válido; (si hay Docker) `compose up` y `curl` responde con datos de la db.

## Task 14: Día 13 — `13_Compose_Avanzado`

**Files:** `13_Compose_Avanzado/readme.md`, `practica/docker-compose.yml`, `practica/docker-compose.override.yml`, `reto.md`.

**readme.md — secciones:** `healthcheck`; `restart` policies; `depends_on` con `condition: service_healthy`; perfiles (`profiles`); ficheros override (base + override para dev); escalado con `--scale`; `env_file`.

**practica/:** compose con healthcheck en db y `depends_on` condicional; override para desarrollo.

**reto.md:** añadir un healthcheck a la app Flask (endpoint `/salud`) y hacer que la db espere a estar healthy. Solución incluida.

**Verification:** sintaxis de healthcheck/condition correcta; YAML válido.

## Task 15: Día 14 — `14_App_Python_Completa`

**Files:** `14_App_Python_Completa/readme.md`, `practica/proyecto/` (estructura completa: `app/`, `app/Dockerfile`, `requirements.txt`, `docker-compose.yml`, `.env.example`, `README.md` del proyecto), `reto.md`.

**readme.md — secciones:** estructura de un proyecto real (separación código/config); la app Flask completa (varios endpoints + acceso a Postgres) — código entregado y comentado, con referencia al Curso de Python; cómo arrancarlo con un solo `docker compose up`; este es el proyecto que se desplegará.

**practica/proyecto/:** versión consolidada y ordenada del stack Flask + Postgres que se usará de aquí en adelante.

**reto.md:** añadir una funcionalidad pequeña (p. ej. endpoint que inserta un registro). Solución incluida.

**Verification:** estructura coherente; compose válido; (si hay Docker) arranca con un solo comando.

## Task 16: Día 15 — `15_Multistage_Builds`

**Files:** `15_Multistage_Builds/readme.md`, `practica/Dockerfile.singlestage`, `practica/Dockerfile.multistage`, `reto.md`.

**readme.md — secciones:** qué es un multi-stage build; separar etapa de build de la de runtime; ejemplo con dependencias de compilación de Python (`build-essential` solo en build); `COPY --from`; comparar tamaño final single vs multi-stage; cuándo merece la pena.

**practica/:** dos Dockerfiles equivalentes (single y multi-stage) de la app para comparar.

**reto.md:** convertir el Dockerfile de la app del Día 14 a multi-stage y comparar tamaños. Solución incluida.

**Verification:** `COPY --from` correcto; (si hay Docker) la imagen multi-stage es menor.

## Task 17: Día 16 — `16_Optimizacion_Imagenes`

**Files:** `16_Optimizacion_Imagenes/readme.md`, `practica/Dockerfile.optimizado`, `practica/comparativa.md`, `reto.md`.

**readme.md — secciones:** elegir imagen base (`slim` vs `alpine` vs `distroless`, pros y contras); orden de instrucciones para aprovechar la caché (copiar `requirements.txt` antes que el código); combinar `RUN` y limpiar en la misma capa; `.dockerignore`; usuario no-root (adelanto a seguridad); medir con `docker images`/`history`; lista de buenas prácticas.

**practica/:** Dockerfile optimizado de la app + `comparativa.md` de tamaños.

**reto.md:** optimizar el Dockerfile de la app para minimizar tamaño y maximizar caché. Solución incluida.

**Verification:** orden de capas correcto; explicación de caché precisa.

## Task 18: Día 17 — `17_Nginx_Reverse_Proxy`

**Files:** `17_Nginx_Reverse_Proxy/readme.md`, `practica/nginx/default.conf`, `practica/docker-compose.yml`, `reto.md`.

**readme.md — secciones:** qué es un reverse proxy y por qué; Nginx delante de la app Flask; `proxy_pass` a un servicio de Compose por nombre; servir estáticos desde Nginx; añadir el servicio `nginx` al compose; exponer solo Nginx al exterior.

**practica/:** `default.conf` con `proxy_pass http://app:5000`; compose con `app`, `db`, `nginx`.

**reto.md:** servir un archivo estático (logo/HTML) directamente desde Nginx además de proxear la app. Solución incluida.

**Verification:** `proxy_pass` apunta al nombre de servicio; YAML/conf válidos; (si hay Docker) Nginx sirve la app en el puerto 80.

## Task 19: Día 18 — `18_Logs_Y_Debugging`

**Files:** `18_Logs_Y_Debugging/readme.md`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** `docker logs` (y `-f`, `--tail`); drivers de logging (visión general); `docker inspect` (leer config/red/montajes); `docker stats` (CPU/memoria); `docker exec` para depurar dentro; `docker compose logs`; problemas comunes (puerto ocupado, contenedor que se reinicia, "no such host", permisos de volumen) y cómo diagnosticarlos.

**practica/comandos.md:** recetas de diagnóstico para los problemas comunes.

**reto.md:** dado un contenedor que falla al arrancar, diagnosticar la causa con `logs`/`inspect`. Solución incluida (incluye un compose con un fallo provocado).

**Verification:** comandos correctos; los problemas comunes son reales y bien diagnosticados.

## Task 20: Día 19 — `19_Seguridad`

**Files:** `19_Seguridad/readme.md`, `practica/Dockerfile.norootuser`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** por qué no correr como root; crear y usar un usuario no-root (`USER`); principio de mínimo privilegio; `--read-only`, `--cap-drop`; Docker secrets vs variables de entorno; escanear vulnerabilidades con Trivy y/o Docker Scout; usar imágenes oficiales/confiables y fijar versiones; no meter secretos en la imagen.

**practica/:** Dockerfile de la app con usuario no-root; `comandos.md` con un escaneo Trivy.

**reto.md:** endurecer el Dockerfile de la app (no-root + base mínima) y escanearlo. Solución incluida.

**Verification:** sintaxis `USER`/`cap-drop` correcta; comando de Trivy correcto.

## Task 21: Día 20 — `20_Registries`

**Files:** `20_Registries/readme.md`, `practica/registry-privado/docker-compose.yml`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** qué es un registry; Docker Hub: `login`, `tag`, `push`, `pull`; nombrado `usuario/imagen:tag` y versionado semántico; montar un **registry privado** propio con `registry:2` (con volumen); autenticación básica (htpasswd); push/pull contra el registry privado; cuándo usar Hub vs privado (p. ej. para tu Raspberry Pi).

**practica/:** compose del registry privado; `comandos.md` con tag/push/pull a Hub y al privado.

**reto.md:** publicar la imagen de la app en tu Docker Hub y también en el registry privado local. Solución incluida.

**Verification:** flujo tag→push→pull correcto; compose del registry válido.

## Task 22: Día 21 — `21_Multiarquitectura`

**Files:** `21_Multiarquitectura/readme.md`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** por qué la arquitectura importa (amd64 vs arm64 de la Raspberry Pi); qué es `docker buildx`; crear un builder; `buildx build --platform linux/amd64,linux/arm64 --push`; QEMU/emulación; verificar manifest multi-arch; el caso real: construir en el PC y desplegar en la Pi.

**practica/comandos.md:** crear builder y construir/publicar la imagen de la app para amd64 + arm64.

**reto.md:** construir y publicar la imagen de la app como multi-arch y verificar el manifest. Solución incluida.

**Verification:** sintaxis de `buildx --platform` correcta; pasos de builder correctos.

## Task 23: Día 22 — `22_CICD`

**Files:** `22_CICD/readme.md`, `practica/.github/workflows/docker.yml`, `reto.md`.

**readme.md — secciones:** qué es CI/CD; GitHub Actions básico (triggers, jobs, steps); secretos del repo (`DOCKERHUB_TOKEN`); workflow que hace login, build (multi-arch con buildx) y push al hacer push a `main`; añadir un paso de test; etiquetar imágenes por commit/tag; cómo encaja con el despliegue.

**practica/.github/workflows/docker.yml:** workflow completo build+push (usando `docker/build-push-action`).

**reto.md:** añadir al workflow un job que ejecute los tests de la app antes del push. Solución incluida.

**Verification:** YAML del workflow válido; usa acciones reales y secretos correctamente.

## Task 24: Día 23 — `23_Preparar_Servidor`

**Files:** `23_Preparar_Servidor/readme.md`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** opciones de servidor (Raspberry Pi, PC viejo con Ubuntu Server, VPS cloud); instalar el SO (Raspberry Pi Imager / instalación Ubuntu); acceso por SSH (claves vs contraseña); crear usuario no-root con sudo; instalar Docker en el servidor (script oficial); firewall básico con `ufw` (abrir 22/80/443); buenas prácticas de seguridad mínimas.

**practica/comandos.md:** secuencia de preparación de un servidor Ubuntu desde cero hasta tener Docker + ufw.

**reto.md:** dejar un servidor (Pi/VPS/VM) accesible por SSH con Docker instalado y firewall configurado. Solución incluida (checklist verificable).

**Verification:** comandos de SSH/ufw/instalación Docker correctos para Ubuntu/Raspberry Pi OS.

## Task 25: Día 24 — `24_Desplegar_App`

**Files:** `24_Desplegar_App/readme.md`, `practica/docker-compose.prod.yml`, `practica/.env.prod.example`, `reto.md`.

**readme.md — secciones:** llevar el proyecto al servidor (git clone vs pull de imagen del registry); diferencias dev vs prod (sin bind mounts de código, `restart: always`, variables seguras); `docker compose -f docker-compose.prod.yml up -d`; usar la imagen multi-arch del registry en la Pi; logs y comprobación post-despliegue.

**practica/:** `docker-compose.prod.yml` (usa imagen del registry, restart always, sin override de dev) y `.env.prod.example`.

**reto.md:** desplegar la app en el servidor usando la imagen publicada y comprobar que responde. Solución incluida.

**Verification:** compose de prod coherente (imagen del registry, restart, env); diferencias dev/prod claras.

## Task 26: Día 25 — `25_Dominio_Y_HTTPS`

**Files:** `25_Dominio_Y_HTTPS/readme.md`, `practica/traefik/docker-compose.yml`, `practica/traefik/traefik.yml`, `reto.md`.

**readme.md — secciones:** DNS básico y cómo apuntar un dominio a tu IP; **dominio dinámico gratis con DuckDNS** (para IP doméstica cambiante de la Pi); abrir puertos 80/443 en el router (port forwarding); reverse proxy de producción: **Traefik** (o mención a Nginx Proxy Manager como alternativa con UI); certificados **Let's Encrypt** automáticos; etiquetas de Traefik en los servicios; forzar HTTPS.

**practica/traefik/:** compose con Traefik + la app, con labels para routing y TLS automático; `traefik.yml` con el resolver ACME.

**reto.md:** publicar la app con un subdominio DuckDNS y HTTPS válido. Solución incluida.

**Verification:** labels de Traefik y config ACME correctas; pasos de DuckDNS/port forwarding correctos.

## Task 27: Día 26 — `26_Backups_Y_Mantenimiento`

**Files:** `26_Backups_Y_Mantenimiento/readme.md`, `practica/backup.sh`, `practica/docker-compose.watchtower.yml`, `reto.md`.

**readme.md — secciones:** qué hay que respaldar (volúmenes y base de datos); backup de un volumen con un contenedor auxiliar; backup de Postgres con `pg_dump`; restaurar un backup; automatizar con cron; actualizar contenedores (pull nueva imagen + recreate) y minimizar downtime; **Watchtower** para auto-actualización; limpieza con `docker system prune`.

**practica/:** `backup.sh` (pg_dump + tar del volumen); compose de Watchtower.

**reto.md:** crear un backup de la base de datos, borrarla y restaurarla. Solución incluida.

**Verification:** comandos de `pg_dump`/restore y del backup de volumen correctos; script válido.

## Task 28: Día 27 — `27_Docker_Swarm`

**Files:** `27_Docker_Swarm/readme.md`, `practica/docker-stack.yml`, `practica/comandos.md`, `reto.md`.

**readme.md — secciones:** qué es la orquestación y por qué; Swarm vs Compose; `docker swarm init`/`join`; nodos manager/worker (varias Pis o nodos); servicios y réplicas (`docker service`); `docker stack deploy` con un compose; rolling updates; redes overlay; cuándo Swarm es suficiente frente a Kubernetes.

**practica/:** `docker-stack.yml` (el stack de la app con `deploy: replicas`); `comandos.md` con init/deploy/scale.

**reto.md:** desplegar la app como stack en Swarm con 2 réplicas y escalarla. Solución incluida.

**Verification:** sintaxis `deploy`/stack correcta; flujo swarm coherente.

## Task 29: Día 28 — `28_Kubernetes`

**Files:** `28_Kubernetes/readme.md`, `practica/k8s/deployment.yaml`, `practica/k8s/service.yaml`, `practica/k8s/postgres.yaml`, `reto.md`.

**readme.md — secciones:** qué es Kubernetes y por qué (frente a Swarm); conceptos: pod, deployment, service, namespace, configmap/secret, persistent volume; cluster local: **k3s (ideal para Raspberry Pi)** o minikube; `kubectl` básico (`apply`, `get`, `describe`, `logs`); desplegar la app + Postgres con manifiestos; exponer con un Service; este es solo el primer contacto (fuera de alcance: Helm/operators).

**practica/k8s/:** manifiestos `deployment.yaml`, `service.yaml`, `postgres.yaml` de la app.

**reto.md:** desplegar la app en k3s/minikube y acceder a ella. Solución incluida.

**Verification:** YAML de Kubernetes válido (apiVersion/kind/spec correctos); referencias entre Service y Deployment coherentes.

## Task 30: Día 29 — `29_Monitorizacion`

**Files:** `29_Monitorizacion/readme.md`, `practica/docker-compose.monitoring.yml`, `practica/prometheus/prometheus.yml`, `reto.md`.

**readme.md — secciones:** por qué monitorizar; **Prometheus** (recogida de métricas) + **Grafana** (dashboards) + **cAdvisor** (métricas de contenedores) + **node-exporter** (métricas del host); cómo se conectan; configurar `prometheus.yml` con los targets; importar un dashboard en Grafana; alertas (visión general); añadir la monitorización al servidor.

**practica/:** compose con Prometheus + Grafana + cAdvisor + node-exporter; `prometheus.yml` con scrape configs.

**reto.md:** levantar el stack de monitorización y ver las métricas de los contenedores de la app en Grafana. Solución incluida.

**Verification:** YAML válido; `prometheus.yml` con targets correctos; puertos coherentes.

## Task 31: Día 30 — `30_Proyecto_Final`

**Files:** `30_Proyecto_Final/readme.md`, `practica/solucion/` (despliegue completo de referencia: compose de prod + Traefik + monitorización + script de backup), `reto.md`.

**readme.md — secciones:** recapitulación del viaje (de `hello-world` a producción); enunciado del proyecto final: desplegar la app Flask + PostgreSQL completa en tu servidor (Pi/PC viejo/VPS) con: imagen multi-arch desde tu registry, reverse proxy + HTTPS (dominio DuckDNS), backups automáticos y monitorización (Prometheus + Grafana); criterios de "hecho" (checklist); ideas de ampliación; cierre y siguientes pasos (enlace al Curso de Python y a aprender más).

**practica/solucion/:** despliegue de referencia que integra todo lo de las fases 5 y 6.

**reto.md:** el proyecto final con su checklist de aceptación y la solución de referencia.

**Verification:** la solución integra coherentemente prod + Traefik + monitorización + backup; el checklist es verificable; todos los enlaces del curso resuelven.

---

## Self-Review

**1. Cobertura del spec:**
- Fundamentos (1–6) → Tasks 2–7 ✔
- Datos/redes/multi-contenedor (7–13) → Tasks 8–14 ✔
- App real / optimización (14–19) → Tasks 15–20 ✔
- Distribución/automatización (20–22): registries (público+privado), multi-arch, CI/CD → Tasks 21–23 ✔
- Despliegue real (23–26): servidor, deploy, dominio+HTTPS, backups → Tasks 24–27 ✔
- Orquestación/monitorización/final (27–30): Swarm, Kubernetes, monitorización, proyecto final → Tasks 28–31 ✔
- Archivos raíz (README, INSTALACION, COMANDOS, recursos) + git → Task 1 ✔
- Instalación VM/consola/Desktop → Task 1 (INSTALACION.md) + Task 3 (Día 02) ✔
- Hilo conductor Flask+Postgres → nace Task 7 (Día 06), consolida Task 15 (Día 14), culmina Task 31 ✔
- Enfoque Raspberry Pi/ARM → Tasks 22 (multi-arch), 24 (servidor), 26 (DuckDNS), 29 (k3s) ✔

**2. Placeholders:** sin "TBD/TODO"; cada tarea lista archivos concretos y secciones concretas de readme. (El contenido en prosa se redacta en ejecución; el plan fija estructura, artefactos y verificación, que es la altitud correcta para un curso.)

**3. Consistencia:** nombres de carpeta idénticos entre File Structure, tareas y el índice del README (Task 1). El stack Flask+Postgres y los nombres de servicio (`app`, `db`, `nginx`) se mantienen coherentes entre Tasks 13, 15, 18, 25–31.

Sin huecos detectados.
