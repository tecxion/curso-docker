# Task 2 Report — Día 01 — ¿Qué es Docker?

**Fecha:** 2026-06-19
**Status:** DONE

---

## Archivo editado

| Archivo | Acción |
|---------|--------|
| `01_Que_es_Docker/readme.md` | Sustituido el placeholder "En construcción" por el contenido completo del día |

---

## Secciones incluidas (todas las del brief)

1. **Introducción** — frase de contexto; este día es 100 % conceptual, sin práctica.
2. **El problema: "en mi máquina funciona"** — qué piezas del entorno hacen que una app falle al moverse entre máquinas; Docker como solución que empaqueta app + entorno.
3. **¿Qué es un contenedor?** — analogía del contenedor de barco; propiedades: aislado, ligero, efímero, reproducible.
4. **Contenedores vs máquinas virtuales** — explicación de cómo funciona cada modelo; diagrama ASCII de capas lado a lado; tabla comparativa con 8 características.
5. **Conceptos clave** — Docker Engine, imagen (con analogía molde/plantilla), contenedor (con analogía pastel), registry, Docker Hub.
6. **Docker Desktop** — qué incluye (Engine + CLI + Compose + Scout + GUI); descripción de las pestañas principales de la GUI (Containers, Images, Volumes); nota sobre Linux.
7. **Flujo Dockerfile → imagen → contenedor** — diagrama ASCII del ciclo de vida con `docker build`, `docker push`, `docker run`; descripción de cada paso.
8. **Qué construiremos** — presenta el proyecto Flask + PostgreSQL; objetivo de despliegue (servidor casero o VPS); menciona HTTPS, DuckDNS, backups y monitorización como hitos finales; enlace al Curso de Python.
9. **Resumen** — bullets con los puntos clave del día.
10. **Enlace al Día 02** — `[Día 02 — Instalación](../02_Instalacion/)` al final del archivo.

---

## Decisiones tomadas

- **Diagrama ASCII de VM vs contenedor:** se optó por un diagrama de capas lado a lado (no solo una tabla) porque hace más visual la diferencia arquitectónica entre hipervisor + SO guest vs kernel compartido. La tabla complementa con datos comparativos concretos.
- **Diagrama del flujo mental:** se incluyó un diagrama ASCII Dockerfile → Imagen → Contenedor → Registry porque el brief lo pide como "flujo mental" y una ilustración visual refuerza la comprensión en un día sin práctica.
- **Docker Desktop:** se describen las pestañas principales de la GUI (Containers, Images, Volumes) para que el alumno ya sepa dónde mirar cuando instale en el Día 02. Se añade nota sobre Linux (sin GUI nativa).
- **Nivel de detalle del proyecto:** se presenta el stack completo (Flask + PostgreSQL + Nginx + HTTPS + DuckDNS + backups + monitorización) para motivar al alumno, pero sin entrar en implementación.
- **Enlace al Curso de Python:** incluido en la sección del proyecto, tal como exige la global-constraint.
- **Sin practica/ ni reto.md:** día conceptual; el README.md raíz ya avisa de ello.

---

## Verificación

- **Todas las secciones del brief presentes:** sí — problema/"funciona en mi máquina", contenedor, VM vs contenedor (tabla + diagrama), conceptos clave (los 5), Docker Desktop (Engine + GUI + Compose + CLI), flujo Dockerfile→imagen→contenedor, proyecto Flask+PostgreSQL, resumen, enlace Día 02.
- **Analogía VM vs contenedor correcta:** los contenedores comparten el kernel del host; las VMs cargan un SO guest completo vía hipervisor. Representado correctamente en texto, diagrama y tabla.
- **Enlace al Día 02:** `[Día 02 — Instalación](../02_Instalacion/)` — la carpeta `02_Instalacion/` existe en el repositorio (creada en Task 1).
- **Markdown válido:** sin sintaxis rota; bloques de código con etiqueta de lenguaje vacía (diagramas ASCII en bloque sin lenguaje declarado); tablas bien formadas.
- **Título correcto:** `# Día 01 — ¿Qué es Docker?` (con signos de interrogación).

---

## Concerns

Ninguno. El brief se ha cumplido en su totalidad sin ambigüedades.
