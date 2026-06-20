# Curso de Docker — Documento de diseño

Fecha: 2026-06-19
Autor: kikomonteroplata@gmail.com (tecxion)

## 1. Objetivo

Crear un curso de Docker en español, alojado en GitHub, que cualquier persona
pueda seguir de forma autodidacta. El curso va de lo más básico (qué es un
contenedor) hasta un nivel avanzado, con el objetivo final de que el alumno sea
capaz de **desplegar aplicaciones reales**, con especial foco en el
**autohospedaje** (Raspberry Pi, ordenador viejo) y también en un **VPS cloud**.

Es un curso hermano del [Curso de Python](https://github.com/tecxion/Curso-Python)
del mismo autor, y comparte su filosofía y formato.

## 2. Público objetivo y requisitos previos

- Personas con conocimientos básicos de informática y línea de comandos.
- Idealmente (pero no obligatorio) que hayan hecho el Curso de Python o sepan
  algo de programación. La app de ejemplo es en Python, pero el curso enseña
  Docker, no Python: el código se da hecho y explicado.
- No se asume ningún conocimiento previo de Docker, Linux avanzado ni redes.

## 3. Filosofía pedagógica

- **30 días numerados**, progresión lineal de lo fácil a lo avanzado.
- Al principio muy sencillo y explicado paso a paso; la dificultad sube poco a poco.
- **Un único proyecto que evoluciona** como hilo conductor: una app web Python
  con **Flask** + base de datos PostgreSQL. Empieza como un script trivial y
  termina desplegada con reverse proxy, HTTPS, backups y monitorización en el
  servidor del alumno.
- Mucho **hands-on**: cada día tiene archivos reales que el alumno ejecuta y un
  reto para aplicar lo aprendido.
- Idioma: **español**, con los términos técnicos en inglés (igual que el curso
  de Python).

## 4. Stack y enfoque de despliegue

- **App de ejemplo:** web Python con Flask + PostgreSQL + Nginx (y Traefik en
  producción).
- **Despliegue:** orientado sobre todo a un "VPS casero" — Raspberry Pi u
  ordenador viejo con Linux que tenga el alumno — y también a un VPS cloud real
  (DigitalOcean, Hetzner, etc.). Por eso se da peso a:
  - Imágenes multi-arquitectura (ARM64 para Raspberry Pi).
  - Acceso desde internet con dominio dinámico (DuckDNS) y HTTPS (Let's Encrypt).
  - Backups, actualizaciones y mantenimiento de un servidor real.
- **Instalación del entorno** cubierta en detalle para los tres caminos:
  Docker Desktop (Windows/Mac), instalación nativa en Linux por consola, y
  máquina virtual (VirtualBox + Linux) para quien quiera un entorno limpio.
- **Docker Desktop** es la herramienta recomendada en Windows/Mac y se presenta
  desde los primeros días: se enseña su interfaz gráfica (pestañas Containers,
  Images, Volumes) en paralelo a la CLI para que el principiante vea visualmente
  lo que hace cada comando.

## 5. Estructura del repositorio

```
Curso-Docker/
├── README.md           → portada: presentación, objetivos, índice de los 30 días,
│                          requisitos, cómo seguir el curso, enlace al Curso de Python
├── INSTALACION.md      → guía detallada de instalación: Docker Desktop (Win/Mac),
│                          Linux por consola y máquina virtual (VirtualBox + Linux)
├── COMANDOS.md         → chuleta / referencia rápida de comandos Docker y Compose
├── recursos/           → imágenes, diagramas y material de apoyo del curso
├── 01_Que_es_Docker/
├── 02_Instalacion/
├── ...
└── 30_Proyecto_Final/
```

### Estructura de cada carpeta de día

```
NN_Nombre_Del_Tema/
├── readme.md      → teoría del día + ejemplos comentados
├── practica/      → archivos reales del día (Dockerfile, docker-compose.yml,
│                    código de la app, configs...) listos para ejecutar
└── reto.md        → ejercicio del día para aplicar lo aprendido, con solución
```

Notas de convención:
- Carpetas numeradas con dos dígitos y nombre en `snake_case` con mayúscula
  inicial por palabra (estilo del curso de Python: `01_Que_es_Docker`).
- `readme.md` en minúsculas (como en el curso de Python).
- La carpeta `practica/` puede no existir en días puramente conceptuales (p. ej.
  Día 01), en cuyo caso se indica en el readme.
- El reto siempre incluye su solución (plegada o al final del archivo) para
  autocorrección.

## 6. Currículo: los 30 días

### Fase 1 — Fundamentos (Días 1–6)

- **01_Que_es_Docker** — Qué es Docker y para qué sirve. Contenedores vs
  máquinas virtuales. Por qué usarlo. Conceptos clave: imagen, contenedor,
  registry, Docker Engine. (Día conceptual, sin `practica/`.)
- **02_Instalacion** — Instalar el entorno: Docker Desktop (Windows/Mac),
  instalación nativa en Linux por consola, y máquina virtual (VirtualBox +
  Linux). Verificación con `docker run hello-world`. Reto: dejar el entorno
  funcionando y ejecutar el primer contenedor.
- **03_Primeros_Comandos** — Ciclo de vida de un contenedor: `run`, `ps`,
  `stop`, `start`, `rm`, `logs`, `exec`. Modo interactivo vs detached. Flags
  básicos (`-d`, `-it`, `-p`, `--name`, `-e`).
- **04_Imagenes** — Imágenes y Docker Hub: `pull`, `images`, tags, `rmi`. Qué
  son las capas (layers) y cómo se componen las imágenes.
- **05_Primer_Dockerfile** — Crear tu primera imagen: `docker build`,
  instrucciones `FROM`, `RUN`, `CMD`, `COPY`. Construir y ejecutar un mini
  script.
- **06_Dockerfile_A_Fondo** — `WORKDIR`, `ENV`, `ARG`, `EXPOSE`, `ENTRYPOINT`
  vs `CMD`, `.dockerignore`. Se dockeriza una app Python sencilla (enlace al
  curso de Python). Aquí nace el proyecto hilo conductor.

### Fase 2 — Datos, redes y multi-contenedor (Días 7–13)

- **07_Volumenes_Y_Persistencia** — Por qué se pierden los datos. Bind mounts
  vs named volumes vs tmpfs. Persistir datos.
- **08_Redes** — Redes en Docker: `bridge`, `host`, `none`, redes
  personalizadas, DNS interno, comunicación entre contenedores, publicar puertos.
- **09_Configuracion_Y_Variables** — Configuración de contenedores: variables de
  entorno, `--env-file`, archivos `.env`, nociones de secretos.
- **10_Bases_De_Datos** — Levantar PostgreSQL en un contenedor: conectarse,
  persistencia con volúmenes, scripts de inicialización.
- **11_Docker_Compose_Intro** — Qué es y por qué Compose. `docker-compose.yml`,
  `up`/`down`, definir servicios. Convertir comandos `run` en Compose.
- **12_Compose_Multicontenedor** — App Python + PostgreSQL juntos con Compose:
  `depends_on`, redes, volúmenes, variables. El proyecto pasa a multi-contenedor.
- **13_Compose_Avanzado** — Healthchecks, restart policies, perfiles, ficheros
  override, escalado básico, orden de arranque.

### Fase 3 — La app real: construir y optimizar (Días 14–19)

- **14_App_Python_Completa** — Estructura de proyecto real: app Flask + Postgres
  bien organizada. Consolida el proyecto que se desplegará.
- **15_Multistage_Builds** — Multi-stage builds: separar build de runtime,
  reducir tamaño, ejemplo con dependencias de compilación de Python.
- **16_Optimizacion_Imagenes** — Imágenes base (`alpine`, `slim`, `distroless`),
  orden de capas y caché, reducir tamaño, buenas prácticas de Dockerfile.
- **17_Nginx_Reverse_Proxy** — Nginx como reverse proxy delante de la app:
  servir estáticos, enrutado, añadirlo al Compose.
- **18_Logs_Y_Debugging** — Observabilidad y troubleshooting: `logs`, `inspect`,
  `stats`, `exec` para depurar, problemas comunes y cómo resolverlos.
- **19_Seguridad** — Seguridad de contenedores: usuario no-root, mínimo
  privilegio, secrets, escaneo de vulnerabilidades (Trivy / Docker Scout),
  imágenes confiables, capabilities.

### Fase 4 — Distribución y automatización (Días 20–22)

- **20_Registries** — Registries de imágenes: Docker Hub a fondo (publicar,
  tags, versionado semántico) y montar un **registry privado** propio con
  autenticación (push/pull privado).
- **21_Multiarquitectura** — Imágenes multi-arquitectura con `docker buildx`
  (amd64/arm64). Por qué es clave para Raspberry Pi. Construir y publicar para
  varias plataformas.
- **22_CICD** — CI/CD con GitHub Actions: pipeline que construye, testea y
  publica la imagen automáticamente al hacer push.

### Fase 5 — Despliegue real: VPS local (Pi/PC viejo) y cloud (Días 23–26)

- **23_Preparar_Servidor** — Preparar el servidor: Raspberry Pi / PC viejo con
  Linux o VPS cloud. Instalar SO, Docker, acceso SSH, usuario, firewall básico.
- **24_Desplegar_App** — Desplegar la app en el servidor: subir el proyecto,
  Compose en producción, diferencias dev vs prod, variables seguras, reinicio
  automático.
- **25_Dominio_Y_HTTPS** — Dominio + HTTPS: reverse proxy de producción (Traefik
  o Nginx Proxy Manager), certificados Let's Encrypt automáticos, dominio
  dinámico (DuckDNS) para acceder a la Pi desde internet.
- **26_Backups_Y_Mantenimiento** — Backups de volúmenes y base de datos,
  actualizar contenedores sin downtime, Watchtower, estrategia de mantenimiento.

### Fase 6 — Orquestación, monitorización y proyecto final (Días 27–30)

- **27_Docker_Swarm** — Orquestación con Docker Swarm: `init`, servicios,
  réplicas, despliegue en cluster (varias Pis o nodos). Camino sencillo a la
  orquestación antes de Kubernetes.
- **28_Kubernetes** — Introducción a Kubernetes: conceptos (pods, deployments,
  services), cluster local con k3s (ideal para Raspberry Pi) o minikube,
  desplegar la app en Kubernetes básico.
- **29_Monitorizacion** — Monitorización y observabilidad: Prometheus + Grafana
  + cAdvisor/node-exporter, dashboards para vigilar contenedores y servidor.
- **30_Proyecto_Final** — Proyecto final integrador (capstone): desplegar la app
  completa (Python + PostgreSQL + reverse proxy + HTTPS + backups +
  monitorización) en el servidor del alumno, juntando todo lo aprendido. Incluye
  enunciado, criterios de "hecho" y una solución de referencia.

## 7. Contenido de los archivos raíz

- **README.md**: portada del repo. Presentación del curso y del autor, objetivos
  de aprendizaje, requisitos previos, cómo seguir el curso (orden, cómo usar cada
  carpeta), índice con enlaces a los 30 días, enlace al Curso de Python, y
  licencia/contribución.
- **INSTALACION.md**: guía paso a paso de instalación para los tres caminos
  (Docker Desktop en Win/Mac, Linux por consola, máquina virtual con VirtualBox),
  con verificación. Es la referencia que amplía el Día 02.
- **COMANDOS.md**: chuleta de referencia rápida con los comandos de Docker y
  Docker Compose más usados, agrupados por categoría.

## 8. Fuera de alcance (YAGNI)

- No se enseña a programar en Python (se da el código hecho y explicado).
- No se profundiza en Kubernetes a nivel producción avanzada (Helm, operators,
  service mesh): solo una introducción práctica con k3s.
- No se cubren clouds gestionados de pago en profundidad (EKS/GKE/AKS); el foco
  es self-hosted + VPS sencillo.
- No hay sección de frontend SPA (React/Vue); la app de ejemplo es web Python.

## 9. Orden de implementación sugerido

1. Estructura base: `README.md`, `INSTALACION.md`, `COMANDOS.md`, carpeta
   `recursos/` y las 30 carpetas vacías con su `readme.md` mínimo.
2. Rellenar día a día en orden (1 → 30), creando en paralelo el código del
   proyecto hilo conductor según evoluciona.
3. Revisión final de coherencia del hilo conductor y de los enlaces del índice.
