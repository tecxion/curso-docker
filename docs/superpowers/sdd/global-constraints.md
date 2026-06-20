# Global Constraints (vinculan a TODAS las tareas)

- **Idioma:** español; términos técnicos en inglés.
- **Tono:** principiante y paso a paso al inicio; dificultad creciente día a día.
- **Nombres de carpeta de día:** `NN_Nombre_Del_Tema`, dos dígitos, `snake_case` con mayúscula inicial por palabra. Ej.: `01_Que_es_Docker`.
- **Archivo de teoría:** siempre `readme.md` en minúsculas dentro de cada día.
- **Cada día contiene:** `readme.md` + (salvo días conceptuales) carpeta `practica/` con archivos reales + `reto.md` con enunciado **y solución incluida**.
- **Hilo conductor:** app web **Flask + PostgreSQL**; nace en Día 06 y evoluciona hasta el Día 30. Reutilizar y ampliar, no reintroducir el stack desde cero cada día.
- **Imagen base de la app:** `python:3.12-slim` (se enseñan `alpine`/`distroless` en Día 16).
- **Enfoque de despliegue:** self-hosting (Raspberry Pi / PC viejo, ARM64) + VPS cloud. Peso a multi-arquitectura, DuckDNS y Let's Encrypt.
- **Enlaces cruzados:** referenciar el Curso de Python (https://github.com/tecxion/Curso-Python) donde aparezca código Python.
- **No enseñar a programar en Python:** el código se entrega hecho y comentado.
- **Docker Desktop:** herramienta recomendada en Windows/Mac. Presentarlo desde el Día 01/02 y enseñar su interfaz gráfica (pestañas Containers, Images, Volumes) en paralelo a la CLI durante los primeros días.
- **git / commits:** el repositorio NO está inicializado (decisión del usuario). NO ejecutar `git init` ni `git commit`. Commits diferidos.
- **Verificación:** Docker Desktop está instalado y corriendo (Docker 29.5.3, Compose v5.1.4). Ejecutar de verdad los ejemplos que corran en este Mac (`docker build`, `docker compose up`, `curl`) y limpiar después (`docker compose down`, `docker rm`). Donde no sea ejecutable localmente (VPS real, cluster de varias Pis, ARM físico), verificar lo que sí corra (k3s/minikube, `swarm init` local, `buildx`).

## Convenciones de estilo del readme.md (coherencia entre días)
- Empezar con un título `# Día NN — Tema` y una frase de introducción.
- Usar bloques de código con su lenguaje (```bash, ```dockerfile, ```yaml, ```python). Los diagramas/arte ASCII van en fences ```text.
- Comentar los ejemplos para un principiante.
- Cerrar con un breve resumen y, cuando aplique, un enlace al día siguiente.
- El `reto.md` lleva enunciado claro y la solución (preferiblemente plegada con <details><summary>Solución</summary> … </details> o al final del archivo). Termina con una línea de navegación: `[Volver al readme del día](readme.md) | [Día NN+1 — Tema](../NN+1_Carpeta/)`.
- **Archivos de `practica/`:** cada uno empieza identificando el día y enlazando de vuelta al readme. En `.md`: un título `# Día NN · Práctica — …` y una línea `> Parte del [Día NN — Tema](../readme.md)`. En Dockerfiles/YAML/scripts: un comentario inicial `# Día NN — Curso de Docker — <para qué sirve este archivo>`. Así el archivo tiene contexto si se abre suelto en GitHub.
