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

