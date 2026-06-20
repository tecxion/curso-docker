# Curso de Docker en Español

Aprende Docker desde cero hasta desplegar aplicaciones reales en tu propio servidor.

> Curso hermano del [Curso de Python](https://github.com/tecxion/Curso-Python) — misma filosofía, mismo formato.

---

## ¿A quién va dirigido?

Este curso está pensado para personas con conocimientos básicos de informática y línea de comandos que quieren aprender Docker de forma autodidacta. No necesitas experiencia previa con Docker, Linux avanzado ni redes.

Si has hecho el [Curso de Python](https://github.com/tecxion/Curso-Python) o sabes algo de programación, mejor — pero no es obligatorio. La app de ejemplo es en Python, pero el curso enseña Docker: el código se da hecho y explicado.

### Requisitos previos

- Ordenador con Windows, macOS o Linux.
- Conocimientos básicos de línea de comandos (abrir una terminal, moverse entre carpetas).
- Ganas de aprender. Nada más.

---

## Qué necesitas instalar

La herramienta recomendada para Windows y macOS es **Docker Desktop**:

- **Windows/Mac:** descarga Docker Desktop desde [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)
- **Linux:** instalación nativa por consola (guía detallada en [`INSTALACION.md`](INSTALACION.md))

Consulta la guía completa en [`INSTALACION.md`](INSTALACION.md) — cubre Docker Desktop en Windows y macOS, instalación en Linux por consola y también con máquina virtual (VirtualBox + Ubuntu).

---

## Qué aprenderás

Al terminar este curso serás capaz de:

- Entender qué es Docker y por qué se usa en el mundo real.
- Crear imágenes Docker propias con Dockerfile.
- Gestionar contenedores, volúmenes y redes desde la línea de comandos y desde Docker Desktop.
- Orquestar aplicaciones multi-contenedor con Docker Compose.
- Optimizar imágenes con multi-stage builds y buenas prácticas.
- Configurar Nginx como reverse proxy delante de tu aplicación.
- Desplegar aplicaciones en un servidor propio (Raspberry Pi, PC viejo) o en un VPS cloud.
- Obtener HTTPS con Let's Encrypt y dominio dinámico con DuckDNS.
- Hacer backups de volúmenes y bases de datos.
- Dar tus primeros pasos en orquestación con Docker Swarm y Kubernetes (k3s).
- Monitorizar tus contenedores con Prometheus y Grafana.

---

## Cómo seguir el curso

1. Sigue los días **en orden**, del 01 al 30. Cada día construye sobre el anterior.
2. Dentro de cada carpeta encontrarás:
   - `readme.md` — teoría del día con ejemplos comentados.
   - `practica/` — archivos reales listos para ejecutar (Dockerfile, `docker-compose.yml`, código...).
   - `reto.md` — ejercicio para aplicar lo aprendido, con solución incluida.
3. Ejecuta los ejemplos en tu máquina mientras lees. Docker Desktop te permite ver visualmente lo que ocurre en las pestañas **Containers**, **Images** y **Volumes**.
4. Intenta el reto antes de mirar la solución.

> Los días puramente conceptuales (como el Día 01) no tienen carpeta `practica/` — se indica en su `readme.md`.

---

## Índice de los 30 días

### Fase 1 — Fundamentos (Días 1–6)

| Día | Tema |
|-----|------|
| [Día 01 — Qué es Docker](01_Que_es_Docker/) | Qué es Docker y para qué sirve. Contenedores vs máquinas virtuales. Conceptos clave. |
| [Día 02 — Instalación](02_Instalacion/) | Docker Desktop (Win/Mac), Linux por consola, VirtualBox + Ubuntu. Verificación con `hello-world`. |
| [Día 03 — Primeros Comandos](03_Primeros_Comandos/) | Ciclo de vida: `run`, `ps`, `stop`, `start`, `rm`, `logs`, `exec`. Modo interactivo vs detached. |
| [Día 04 — Imágenes](04_Imagenes/) | Docker Hub, `pull`, `images`, tags, `rmi`. Qué son las capas (layers). |
| [Día 05 — Primer Dockerfile](05_Primer_Dockerfile/) | `docker build`, instrucciones `FROM`, `RUN`, `CMD`, `COPY`. Tu primera imagen propia. |
| [Día 06 — Dockerfile a Fondo](06_Dockerfile_A_Fondo/) | `WORKDIR`, `ENV`, `ARG`, `EXPOSE`, `ENTRYPOINT` vs `CMD`, `.dockerignore`. Nace el proyecto hilo conductor. |

### Fase 2 — Datos, redes y multi-contenedor (Días 7–13)

| Día | Tema |
|-----|------|
| [Día 07 — Volúmenes y Persistencia](07_Volumenes_Y_Persistencia/) | Bind mounts, named volumes, tmpfs. Cómo persistir datos entre reinicios. |
| [Día 08 — Redes](08_Redes/) | Redes bridge, host, none. DNS interno, comunicación entre contenedores, publicar puertos. |
| [Día 09 — Configuración y Variables](09_Configuracion_Y_Variables/) | Variables de entorno, `--env-file`, archivos `.env`, nociones de secretos. |
| [Día 10 — Bases de Datos](10_Bases_De_Datos/) | PostgreSQL en un contenedor: conexión, persistencia, scripts de inicialización. |
| [Día 11 — Docker Compose: Introducción](11_Docker_Compose_Intro/) | Qué es Compose, `docker-compose.yml`, `up`/`down`, definir servicios. |
| [Día 12 — Compose Multicontenedor](12_Compose_Multicontenedor/) | App Python + PostgreSQL con Compose: `depends_on`, redes, volúmenes, variables. |
| [Día 13 — Compose Avanzado](13_Compose_Avanzado/) | Healthchecks, restart policies, perfiles, ficheros override, escalado básico. |

### Fase 3 — La app real: construir y optimizar (Días 14–19)

| Día | Tema |
|-----|------|
| [Día 14 — App Python Completa](14_App_Python_Completa/) | Estructura de proyecto real: Flask + PostgreSQL bien organizado. |
| [Día 15 — Multistage Builds](15_Multistage_Builds/) | Multi-stage builds: separar build de runtime, reducir tamaño de imagen. |
| [Día 16 — Optimización de Imágenes](16_Optimizacion_Imagenes/) | Imágenes `alpine`, `slim`, `distroless`. Orden de capas y caché. Buenas prácticas. |
| [Día 17 — Nginx Reverse Proxy](17_Nginx_Reverse_Proxy/) | Nginx delante de la app: servir estáticos, enrutado, integrarlo en Compose. |
| [Día 18 — Logs y Debugging](18_Logs_Y_Debugging/) | `logs`, `inspect`, `stats`, `exec` para depurar. Problemas comunes y soluciones. |
| [Día 19 — Seguridad](19_Seguridad/) | Usuario no-root, mínimo privilegio, secrets, escaneo con Trivy/Docker Scout. |

### Fase 4 — Distribución y automatización (Días 20–22)

| Día | Tema |
|-----|------|
| [Día 20 — Registries](20_Registries/) | Docker Hub a fondo: publicar, tags, versionado semántico. Registry privado propio. |
| [Día 21 — Multiarquitectura](21_Multiarquitectura/) | `docker buildx`: imágenes para amd64 y arm64. Clave para Raspberry Pi. |
| [Día 22 — CI/CD](22_CICD/) | GitHub Actions: pipeline que construye, testea y publica la imagen automáticamente. |

### Fase 5 — Despliegue real: servidor propio y cloud (Días 23–26)

| Día | Tema |
|-----|------|
| [Día 23 — Preparar el Servidor](23_Preparar_Servidor/) | Raspberry Pi / PC viejo con Linux o VPS cloud: SO, Docker, SSH, usuario, firewall. |
| [Día 24 — Desplegar la App](24_Desplegar_App/) | Subir el proyecto al servidor, Compose en producción, variables seguras, reinicio automático. |
| [Día 25 — Dominio y HTTPS](25_Dominio_Y_HTTPS/) | Traefik / Nginx Proxy Manager, Let's Encrypt, DuckDNS para acceder desde internet. |
| [Día 26 — Backups y Mantenimiento](26_Backups_Y_Mantenimiento/) | Backups de volúmenes y PostgreSQL, actualizaciones sin downtime, Watchtower. |

### Fase 6 — Orquestación, monitorización y proyecto final (Días 27–30)

| Día | Tema |
|-----|------|
| [Día 27 — Docker Swarm](27_Docker_Swarm/) | `swarm init`, servicios, réplicas, despliegue en cluster (varias Pis o nodos). |
| [Día 28 — Kubernetes](28_Kubernetes/) | Pods, deployments, services. Cluster local con k3s (ideal para Raspberry Pi) o minikube. |
| [Día 29 — Monitorización](29_Monitorizacion/) | Prometheus + Grafana + cAdvisor. Dashboards para vigilar contenedores y servidor. |
| [Día 30 — Proyecto Final](30_Proyecto_Final/) | Capstone: desplegar la app completa (Flask + PostgreSQL + Nginx + HTTPS + backups + monitorización). |

---

## Curso hermano

Este curso es compañero del **[Curso de Python](https://github.com/tecxion/Curso-Python)** del mismo autor.
Si no tienes experiencia con Python, te recomendamos empezar por allí — aunque no es obligatorio para seguir este curso, ya que el código Python se entrega hecho y explicado.

---

## Licencia y contribución

Este curso se publica bajo licencia [MIT](LICENSE). Puedes usarlo, compartirlo y mejorarlo libremente.

Si encuentras un error, tienes una sugerencia o quieres contribuir con mejoras, abre un _issue_ o un _pull request_ en GitHub. Toda ayuda es bienvenida.

---

*Creado por [tecxion](https://github.com/tecxion)*
