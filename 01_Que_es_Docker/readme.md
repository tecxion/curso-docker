# Día 01 — ¿Qué es Docker?

Bienvenido al primer día del curso. Hoy no vas a escribir ni un solo comando; el objetivo es entender **por qué existe Docker** y qué problema resuelve antes de tocar nada. Si terminas este día con esas ideas claras, los 29 días siguientes tendrán mucho más sentido.

---

## El problema: "en mi máquina funciona"

Imagina la siguiente situación: desarrollas una aplicación web en tu portátil con Windows, con Python 3.10, una versión concreta de una librería y una configuración específica de base de datos. Todo funciona perfecto. Luego la subes al servidor de producción (Linux, Python 3.8, versiones diferentes) y… no arranca. El clásico "en mi máquina funciona".

Este problema existe porque una aplicación no solo necesita su propio código: también depende de:

- La versión del lenguaje de programación instalado (Python, Node, Java…).
- Las librerías y sus versiones exactas.
- Las variables de entorno del sistema.
- El sistema operativo y sus herramientas.
- Archivos de configuración específicos.

Si cualquiera de esas piezas difiere entre tu máquina y el servidor, la aplicación puede fallar de formas impredecibles.

**Docker resuelve este problema empaquetando la aplicación junto con todo lo que necesita para funcionar** — el código, las dependencias, la configuración — en una unidad portable y reproducible llamada **contenedor**.

Con Docker, si funciona en tu máquina, funciona en cualquier otro lugar que tenga Docker instalado. El "en mi máquina funciona" deja de ser una excusa y se convierte en la garantía.

---

## ¿Qué es un contenedor?

Piensa en un contenedor de barco: es una caja estándar que puede contener cualquier tipo de mercancía y que funciona igual en un camión, en un tren o en un buque. No importa qué haya dentro ni en qué vehículo viaje — el contenedor siempre tiene el mismo tamaño y los mismos enganches.

Un **contenedor de Docker** es exactamente eso, pero para software:

> Un contenedor es una **caja aislada** que contiene tu aplicación y todo lo que necesita para funcionar (librerías, configuración, herramientas del sistema), y que puede ejecutarse de la misma forma en cualquier máquina que tenga Docker.

Cada contenedor:

- Es **aislado** del resto del sistema: no interfiere con otras aplicaciones ni con el propio sistema operativo del host.
- Es **ligero**: comparte el kernel del sistema operativo del host, por lo que no necesita cargar un SO completo.
- Es **efímero por defecto**: puedes crearlo, usarlo y destruirlo en segundos; nada persiste a menos que tú lo indiques expresamente.
- Es **reproducible**: si lo funciona hoy, funcionará igual mañana y en cualquier otro ordenador.

---

## Contenedores vs máquinas virtuales

Antes de Docker, la solución más común al problema de los entornos era la **máquina virtual (VM)**. Las VMs también aíslan aplicaciones, pero de una forma muy diferente.

### Cómo funciona una máquina virtual

Una VM simula un ordenador completo. Sobre tu sistema operativo (el **host**) instalas un **hipervisor** (como VirtualBox o VMware) que crea uno o varios ordenadores virtuales. Cada VM tiene su propio sistema operativo completo (el **guest**), sus propios drivers virtuales y su propia asignación de RAM y CPU. Es como tener un ordenador dentro de tu ordenador.

### Cómo funciona un contenedor Docker

Un contenedor no virtualiza hardware. En cambio, usa características del kernel de Linux (namespaces y cgroups) para aislar procesos. Varios contenedores comparten el mismo kernel del host, pero cada uno ve su propio sistema de archivos, sus propias redes y sus propios procesos, como si estuviera solo.

### Diagrama comparativo

```text
╔═══════════════════════════════════════╗   ╔═══════════════════════════════════════╗
║          MÁQUINAS VIRTUALES           ║   ║            CONTENEDORES               ║
╠═══════════════════════════════════════╣   ╠═══════════════════════════════════════╣
║  App A  │  App B  │  App C            ║   ║  App A  │  App B  │  App C            ║
╠═════════╪═════════╪═══════════════════╣   ╠═════════╪═════════╪═══════════════════╣
║  SO     │  SO     │  SO               ║   ║ libs A  │ libs B  │ libs C            ║
║  guest  │  guest  │  guest            ║   ╠═════════╧═════════╧═══════════════════╣
╠═════════╧═════════╧═══════════════════╣   ║            Docker Engine              ║
║              Hipervisor               ║   ╠═══════════════════════════════════════╣
╠═══════════════════════════════════════╣   ║       Sistema Operativo Host          ║
║       Sistema Operativo Host          ║   ╠═══════════════════════════════════════╣
╠═══════════════════════════════════════╣   ║               Hardware                ║
║               Hardware                ║   ╚═══════════════════════════════════════╝
╚═══════════════════════════════════════╝
```

### Tabla comparativa

| Característica        | Máquina Virtual                  | Contenedor Docker              |
|-----------------------|----------------------------------|--------------------------------|
| Aislamiento           | Completo (SO propio)             | A nivel de proceso             |
| Peso                  | Pesada (GBs, incluye SO guest)   | Ligero (MBs, solo libs propias)|
| Tiempo de arranque    | Minutos                          | Segundos (o menos)             |
| Uso de RAM            | Alto (SO guest + app)            | Bajo (solo la app + libs)      |
| Portabilidad          | Imagen de VM grande              | Imagen Docker pequeña          |
| Densidad en un host   | Pocas VMs por máquina            | Decenas o cientos de contenedores |
| Aislamiento de kernel | Kernel propio en cada VM         | Kernel compartido del host     |
| Caso de uso típico    | Entornos muy aislados, SO distinto al host | Microservicios, despliegue de apps |

**¿Cuándo usar cada uno?** Los contenedores son ideales para la mayoría de aplicaciones web modernas — son más rápidos, más ligeros y más fáciles de gestionar. Las VMs siguen siendo útiles cuando necesitas un sistema operativo completamente diferente al host (por ejemplo, correr Windows sobre Linux) o cuando el aislamiento total de kernel es un requisito de seguridad estricto.

---

## Conceptos clave

Antes de seguir, es importante que tengas claros estos cinco términos. Los usaremos cada día del curso.

### Docker Engine

Es el **motor** de Docker — el servicio que corre en tu máquina y que hace que los contenedores funcionen. Es el equivalente al motor de un coche: no lo ves directamente, pero todo depende de él. Cuando instalas Docker Desktop, Docker Engine se instala e inicia automáticamente.

### Imagen (Image)

Una imagen es el **molde** o **plantilla** a partir del cual se crean los contenedores. Es un archivo de solo lectura que contiene el sistema de archivos base, las librerías, el código de la aplicación y las instrucciones de arranque.

Analogía: si un contenedor es una casa construida, la imagen es el plano de arquitectura. Puedes construir mil casas idénticas a partir del mismo plano, y el plano en sí no cambia.

Las imágenes se construyen a partir de un archivo llamado **Dockerfile** (lo veremos en el Día 05).

### Contenedor (Container)

Es una **instancia en ejecución** de una imagen. A partir de una imagen puedes crear uno, diez o cien contenedores. Cada contenedor es independiente: tiene su propio sistema de archivos, su propia red interna y su propio proceso.

Analogía: la imagen es el molde de un pastel, el contenedor es el pastel ya horneado. Puedes hornear tantos pasteles como quieras con el mismo molde.

### Registry

Un registry es un **repositorio de imágenes** — un lugar donde se almacenan y distribuyen imágenes Docker. Es el equivalente a un almacén o a una tienda de aplicaciones para imágenes.

### Docker Hub

Es el registry **oficial y público** de Docker, disponible en [hub.docker.com](https://hub.docker.com). Es gratuito para imágenes públicas y contiene miles de imágenes oficiales listas para usar: Python, PostgreSQL, Nginx, Redis, Ubuntu…

Cuando hagas `docker pull python`, Docker descargará la imagen oficial de Python directamente desde Docker Hub.

---

## Docker Desktop: el punto de entrada para Windows y Mac

Si usas Windows o macOS, la herramienta recomendada es **Docker Desktop**. No es solo Docker Engine — es un paquete completo que incluye:

- **Docker Engine** — el motor que ejecuta los contenedores.
- **Docker CLI** — la interfaz de línea de comandos (`docker`, el comando que escribirás en la terminal).
- **Docker Compose** — herramienta para definir y gestionar aplicaciones multi-contenedor (la estudiaremos en profundidad a partir del Día 11).
- **Docker Scout** — análisis de seguridad de imágenes.
- **Una interfaz gráfica** — un dashboard visual donde puedes ver, arrancar, detener e inspeccionar contenedores, imágenes y volúmenes sin tocar la terminal.

### La GUI de Docker Desktop

La interfaz gráfica tiene varias pestañas principales:

- **Containers** — lista todos tus contenedores (activos y parados). Puedes ver sus logs, abrirles una terminal, detenerlos o eliminarlos con un clic.
- **Images** — lista todas las imágenes descargadas en tu máquina. Puedes ver su tamaño, sus capas y eliminarlas.
- **Volumes** — lista los volúmenes (espacios de almacenamiento persistente que usarán tus contenedores).
- **Dev Environments y Extensions** — funcionalidades avanzadas que no usaremos en este curso.

### ¿CLI o GUI?

A lo largo del curso aprenderás **ambas**: los comandos de terminal para entender qué ocurre por debajo, y la GUI de Docker Desktop para visualizar el estado de tus contenedores de un vistazo. En los primeros días usarás mucho la GUI para ver en tiempo real el efecto de cada comando que ejecutas.

> En Linux no existe Docker Desktop (como aplicación GUI nativa). En Linux se instala Docker Engine directamente por consola. Si estás en Linux, todo lo que hagas por CLI funcionará igual; solo te perderás la interfaz gráfica.

---

## El flujo mental: Dockerfile → Imagen → Contenedor

Este es el ciclo de vida básico que usarás cada día del curso:

```text
┌─────────────┐    docker build    ┌─────────────┐    docker run    ┌─────────────┐
│             │ ───────────────►  │             │ ──────────────► │             │
│ Dockerfile  │                   │   Imagen    │                  │ Contenedor  │
│  (receta)   │                   │  (molde)    │                  │ (en marcha) │
│             │                   │             │                  │             │
└─────────────┘                   └─────────────┘                  └─────────────┘
                                        │
                                        │  docker push
                                        ▼
                                  ┌─────────────┐
                                  │  Registry   │
                                  │ (Docker Hub │
                                  │  u otro)    │
                                  └─────────────┘
```

1. **Dockerfile** — es un archivo de texto con instrucciones para construir una imagen. Lo escribes tú. Es como una receta de cocina: "parte de esta imagen base, copia este código, instala estas dependencias, arranca con este comando".

2. **`docker build`** — lee el Dockerfile y construye la imagen. Solo necesitas hacerlo cuando cambias el Dockerfile o el código de la app.

3. **Imagen** — el resultado del build. Es inmutable (de solo lectura). Puedes compartirla subiéndola a un registry con `docker push`.

4. **`docker run`** — crea un contenedor a partir de la imagen y lo arranca. Aquí es donde tu aplicación empieza a ejecutarse.

5. **Contenedor** — el proceso vivo. Puedes pararlo, reiniciarlo, inspeccionarlo o eliminarlo.

Una vez que tengas una imagen publicada en Docker Hub, cualquiera puede hacer `docker pull` para descargarla y `docker run` para ejecutarla — sin instalar nada más que Docker.

---

## Qué construiremos en este curso

A lo largo de los 30 días construiremos una aplicación web real y la desplegaremos en un servidor. No es un ejemplo de juguete: es el tipo de proyecto que encontrarás en el mundo real.

### El proyecto: Flask + PostgreSQL

A partir del **Día 06** empezaremos a construir una aplicación web con:

- **Flask** — un framework web ligero de Python para servir páginas y APIs. Si quieres repasar Python antes de empezar, consulta el [Curso de Python](https://github.com/tecxion/Curso-Python).
- **PostgreSQL** — una base de datos relacional robusta y de código abierto, muy usada en producción.
- **Nginx** — un servidor web que actuará como reverse proxy delante de Flask.

El código Python se entrega hecho y comentado — este es un curso de Docker, no de programación.

### El objetivo: desplegar en tu propio servidor

La aplicación no se quedará solo en tu máquina. La desplegaremos en:

- **Un servidor casero** — una Raspberry Pi, un PC viejo o cualquier ordenador con Linux. Ideal si quieres tener tu propio servidor en casa a coste cero.
- **Un VPS cloud** — un servidor virtual en la nube (DigitalOcean, Hetzner, Linode…) para quien prefiera no montar hardware.

Al final del curso tendrás la aplicación funcionando con:
- HTTPS real con certificado de Let's Encrypt.
- Dominio accesible desde internet (aunque sea dinámico, con DuckDNS).
- Backups automatizados de la base de datos.
- Monitorización con Prometheus y Grafana.

---

## Resumen

En este primer día conceptual has aprendido:

- **El problema** que resuelve Docker: el entorno de una aplicación es parte de la aplicación, y Docker lo empaqueta todo junto.
- **Qué es un contenedor**: una caja aislada y portable que contiene la app y todo lo que necesita.
- **Contenedores vs VMs**: los contenedores son más ligeros y rápidos porque comparten el kernel del host en lugar de cargar un SO completo.
- **Los conceptos clave**: Docker Engine, imagen, contenedor, registry y Docker Hub.
- **Docker Desktop**: el paquete todo-en-uno recomendado para Windows y Mac, que incluye Engine, CLI, Compose y una GUI.
- **El flujo Dockerfile → imagen → contenedor**: la cadena de producción de cualquier aplicación Docker.
- **El proyecto del curso**: una app Flask + PostgreSQL que desplegaremos en un servidor real.

Mañana instalarás Docker en tu máquina y ejecutarás tu primer contenedor.

---

[Día 02 — Instalación](../02_Instalacion/)
