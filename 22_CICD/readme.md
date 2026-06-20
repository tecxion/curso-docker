# Día 22 — CI/CD con Docker y GitHub Actions

En los días anteriores construimos imágenes a mano: `docker build`, `docker
login`, `docker push`. Funciona, pero es manual, propenso a errores y depende de
que te acuerdes de hacerlo en el orden correcto. En este día automatizamos todo
ese proceso con **CI/CD**: cada vez que hagas `git push`, una máquina en la nube
probará tu código, construirá la imagen multi-arch del [Día 21](../21_Multiarquitectura/)
y la subirá al registry del [Día 20](../20_Registries/), sin que toques nada.

---

## 1. ¿Qué es CI/CD?

CI/CD son dos siglas que casi siempre van juntas:

- **CI — Continuous Integration** (integración continua): cada cambio que subes
  al repositorio se **prueba y construye automáticamente**. La idea es detectar
  los errores cuanto antes, en lugar de descubrirlos en producción.
- **CD — Continuous Delivery / Deployment** (entrega / despliegue continuo): si
  las pruebas pasan, la imagen se **publica** (y, en su forma más avanzada, se
  **despliega**) de forma automática.

Aplicado a Docker, el flujo típico es una cadena:

```text
git push  →  test  →  build  →  push al registry  →  (deploy)
```

### Por qué importa

| Sin CI/CD                                   | Con CI/CD                                      |
|---------------------------------------------|-----------------------------------------------|
| Construyes la imagen a mano en tu portátil  | La construye un runner en la nube             |
| "En mi máquina funciona"                    | Se construye siempre en el mismo entorno limpio |
| Te puedes olvidar de pasar los tests        | Los tests se ejecutan en cada push, sin excepción |
| El build depende de tu arquitectura local   | El build es reproducible y multi-arch         |
| Subes la imagen manualmente                  | Se sube sola si todo pasa                      |

La clave es que el proceso deja de depender de la memoria y la disciplina de una
persona. Es **reproducible**: el mismo código produce siempre el mismo
resultado, lo lance quien lo lance.

---

## 2. GitHub Actions: conceptos

**GitHub Actions** es el sistema de CI/CD integrado en GitHub. No necesitas
instalar ningún servidor: GitHub te presta máquinas (los *runners*) para ejecutar
tus tareas.

Toda la configuración vive en ficheros YAML dentro de tu repositorio, en la
carpeta `.github/workflows/`:

```text
mi-repo/
├── .github/
│   └── workflows/
│       └── docker.yml     ← aquí defines el pipeline
├── app/
│   ├── app.py
│   └── Dockerfile
└── ...
```

El vocabulario básico:

| Término   | Qué es                                                                 |
|-----------|-----------------------------------------------------------------------|
| **workflow** | Un fichero `.yml` que describe un proceso automatizado completo.    |
| **trigger** (`on:`) | El evento que dispara el workflow: `push`, `pull_request`, etc. |
| **job**   | Un bloque de trabajo que se ejecuta en su propio runner.              |
| **step**  | Cada paso individual dentro de un job.                                |
| **runner** (`runs-on:`) | La máquina que ejecuta el job, p. ej. `ubuntu-latest`. |
| **action** | Un paso reutilizable y publicado (p. ej. `actions/checkout`).        |

Una `action` es código empaquetado que alguien ya escribió para una tarea común
(hacer checkout del repo, instalar Docker buildx, etc.). Se referencia con
`uses:` y una versión fijada con `@`.

### Ejemplo mínimo

```yaml
name: Hola CI                 # nombre que verás en la pestaña Actions

on: push                      # se ejecuta en cada git push

jobs:
  saludo:                     # un job llamado "saludo"
    runs-on: ubuntu-latest    # se ejecuta en una máquina Ubuntu de GitHub
    steps:
      - name: Decir hola
        run: echo "Hola desde GitHub Actions"
```

Si subes ese fichero como `.github/workflows/hola.yml`, GitHub ejecutará el
`echo` en cada push y verás el resultado en la pestaña **Actions** del repo.

---

## 3. Secretos del repositorio

Para subir una imagen al registry, el workflow necesita autenticarse. Pero
**nunca** debes escribir tu usuario y contraseña directamente en el fichero YAML:
ese fichero está en el repositorio, visible para cualquiera que tenga acceso (y
para siempre en el historial de git).

La solución son los **secretos** (*secrets*): variables cifradas que GitHub
guarda fuera del código y solo expone a los workflows en tiempo de ejecución.

### Cómo añadir un secreto

En tu repositorio de GitHub:

```text
Settings  →  Secrets and variables  →  Actions  →  New repository secret
```

Para este día crearemos dos:

- `DOCKERHUB_USERNAME` — tu nombre de usuario de Docker Hub.
- `DOCKERHUB_TOKEN` — un **access token** de Docker Hub (¡no tu contraseña!).

> **Por qué un token y no la contraseña**: en Docker Hub puedes generar tokens
> de acceso (en *Account Settings → Security → New Access Token*) con permisos
> limitados (p. ej. solo lectura/escritura de repos) y revocables en cualquier
> momento sin tener que cambiar tu contraseña. Si el token se filtra, lo revocas
> y listo. Esto lo vimos al hablar de autenticación en el [Día 20](../20_Registries/).

### Cómo se usan en el workflow

Dentro del YAML se referencian con la sintaxis `${{ secrets.NOMBRE }}`:

```yaml
- name: Login en Docker Hub
  uses: docker/login-action@v3
  with:
    username: ${{ secrets.DOCKERHUB_USERNAME }}
    password: ${{ secrets.DOCKERHUB_TOKEN }}
```

GitHub sustituye esos valores en tiempo de ejecución y los **enmascara** en los
logs: si el token aparece por accidente en la salida, se muestra como `***`.

---

## 4. Workflow básico: build y push

Empecemos con lo esencial: un workflow que, en cada push a `main`, construye la
imagen y la sube a Docker Hub. Aún sin tests ni multi-arch — eso lo añadimos
después.

```yaml
name: Build y push

on:
  push:
    branches: [main]      # solo cuando se empuja a main

jobs:
  build-push:
    runs-on: ubuntu-latest
    steps:
      # 1) Traer el código del repositorio al runner
      - name: Checkout
        uses: actions/checkout@v4

      # 2) Autenticarse en Docker Hub usando los secretos
      - name: Login en Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}

      # 3) Preparar buildx (el motor de build avanzado del Día 21)
      - name: Configurar Buildx
        uses: docker/setup-buildx-action@v3

      # 4) Construir y subir la imagen
      - name: Build y push
        uses: docker/build-push-action@v6
        with:
          context: ./app          # carpeta donde está el Dockerfile
          push: true              # subirla al registry tras construir
          tags: tu-usuario/cursodocker-app:latest
```

Paso a paso:

1. **`actions/checkout@v4`** — el runner arranca vacío. Este paso clona tu repo
   dentro del runner para que el resto de pasos vean tu código.
2. **`docker/login-action@v3`** — hace el `docker login` contra Docker Hub usando
   los secretos. Equivale al login manual del [Día 20](../20_Registries/).
3. **`docker/setup-buildx-action@v3`** — instala y activa **buildx**, el builder
   extendido que vimos en el [Día 21](../21_Multiarquitectura/). Es necesario
   para el push directo y para multi-arch.
4. **`docker/build-push-action@v6`** — hace el `docker build` y, con `push:
   true`, el `docker push` en un solo paso. `context` apunta a la carpeta del
   Dockerfile.

Con esto, cada push a `main` deja una imagen nueva en Docker Hub. Pero todavía
sube **aunque el código esté roto**. Lo arreglamos en el siguiente apartado.

---

## 5. Añadir tests antes del push

No queremos publicar una imagen que no funciona. La solución es dividir el
workflow en **dos jobs** y encadenarlos: primero `test`, y solo si pasa, `build`.

La pieza clave es `needs:`. Un job con `needs: test` **no arranca** hasta que el
job `test` termine con éxito. Si los tests fallan, el build ni se intenta.

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Configurar Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Instalar dependencias
        run: pip install -r app/requirements.txt

      # Test de humo (smoke test): comprueba que la app importa sin errores.
      # Es lo mínimo: si hay un error de sintaxis o un import roto, falla aquí.
      - name: Smoke test
        run: |
          cd app
          python -c "import app; print('La app importa correctamente')"

  build-push:
    needs: test                 # ← solo se ejecuta si "test" pasó
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      # ... (login, buildx, build-push como en el apartado 4)
```

Un *smoke test* es la prueba más básica posible: comprobar que el programa
"enciende" sin estallar. Para algo más serio usarías **pytest**:

```yaml
      - name: Ejecutar pytest
        run: |
          pip install pytest
          pytest
```

> En el [reto de hoy](reto.md) irás más allá: levantarás un PostgreSQL real como
> *service* dentro del runner para probar la app contra una base de datos de
> verdad antes de construir la imagen.

---

## 6. Etiquetado de imágenes

Hasta ahora etiquetábamos a mano con `:latest`. Eso es frágil: `latest` se
sobrescribe en cada push y no sabes qué versión de código contiene realmente.

La action **`docker/metadata-action`** genera tags automáticamente a partir de la
información de git (rama, commit, tags semver). Así cada imagen queda trazable
hasta el commit exacto que la produjo.

```yaml
      - name: Generar metadatos (tags)
        id: meta                          # le damos un id para leer su salida
        uses: docker/metadata-action@v5
        with:
          images: tu-usuario/cursodocker-app    # repo base de la imagen
          tags: |
            type=ref,event=branch         # nombre de la rama: main, dev...
            type=sha                      # SHA corto del commit: sha-a1b2c3d
            type=semver,pattern={{version}}  # de tags git v1.2.3 → 1.2.3
            type=raw,value=latest,enable={{is_default_branch}}  # latest solo en main

      - name: Build y push
        uses: docker/build-push-action@v6
        with:
          context: ./app
          push: true
          tags: ${{ steps.meta.outputs.tags }}      # usa los tags generados
          labels: ${{ steps.meta.outputs.labels }}  # y las labels OCI
```

Si haces push a `main` con el commit `a1b2c3d`, `metadata-action` produce algo
como:

```text
tu-usuario/cursodocker-app:main
tu-usuario/cursodocker-app:sha-a1b2c3d
tu-usuario/cursodocker-app:latest
```

Y si etiquetas una versión con `git tag v1.4.0` y la subes, además generará
`tu-usuario/cursodocker-app:1.4.0`. La salida de la action se lee con
`${{ steps.meta.outputs.tags }}`, donde `meta` es el `id:` que le pusiste.

---

## 7. Build multi-arch en CI

Aquí conectamos con el [Día 21](../21_Multiarquitectura/). Como nos
autohospedamos, necesitamos la imagen para **dos arquitecturas**:

- `linux/amd64` para el **VPS** (Hetzner, DigitalOcean, etc.).
- `linux/arm64` para la **Raspberry Pi**.

Construir multi-arch en CI es tan sencillo como añadir la línea `platforms:` a la
action de build. El runner de GitHub es amd64, así que para construir la variante
arm64 necesita **emulación con QEMU**, que se activa con
`docker/setup-qemu-action`:

```yaml
      - name: Configurar QEMU
        uses: docker/setup-qemu-action@v3      # emulación para arm64

      - name: Configurar Buildx
        uses: docker/setup-buildx-action@v3

      - name: Build y push multi-arch
        uses: docker/build-push-action@v6
        with:
          context: ./app
          platforms: linux/amd64,linux/arm64   # ← las dos arquitecturas
          push: true
          tags: ${{ steps.meta.outputs.tags }}
```

Con `platforms: linux/amd64,linux/arm64`, `build-push-action` construye ambas
variantes y las publica bajo un **único tag multi-arch** (un *manifest list*,
como vimos en el Día 21). Cuando tu VPS haga `docker pull`, recibirá la variante
amd64; cuando tu Raspberry Pi lo haga, recibirá la arm64. El mismo tag, sin
cambiar nada.

> La variante arm64 se construye por emulación QEMU sobre un runner amd64, así
> que será más lenta. Es normal. Para builds muy pesados existen *runners arm64
> nativos*, pero para este proyecto la emulación es suficiente.

---

## 8. Cómo encaja con el despliegue

Llegados aquí, el pipeline deja la imagen multi-arch publicada en el registry.
Pero **publicar no es desplegar**. El servidor todavía tiene que bajar y arrancar
esa imagen:

```bash
# En el servidor (de momento, a mano):
docker compose pull       # baja la imagen nueva del registry
docker compose up -d      # reinicia los contenedores con la imagen actualizada
```

Eso es la mitad de "CD": el *Continuous Delivery* (la imagen siempre lista en el
registry) ya está cubierto. El *Continuous Deployment* (que el servidor se
actualice solo) es el siguiente nivel y hay varias formas de conseguirlo:

- **Webhook**: el registry o GitHub avisa al servidor, que ejecuta el `pull` +
  `up`.
- **Watchtower**: un contenedor que vigila el registry y reinicia
  automáticamente tus servicios cuando detecta una imagen nueva.

No los montamos hoy. El despliegue completo —preparar el servidor, subir la app y
ponerle dominio con HTTPS— es el tema de los **días 23 a 25**.

---

## 9. Resumen

| Concepto                     | Action / técnica                                       |
|------------------------------|--------------------------------------------------------|
| Definir un workflow          | Fichero en `.github/workflows/*.yml`                   |
| Disparador                   | `on: push` / `on: pull_request`                        |
| Máquina de ejecución         | `runs-on: ubuntu-latest`                               |
| Clonar el repo               | `actions/checkout@v4`                                  |
| Login en el registry         | `docker/login-action@v3`                               |
| Activar buildx               | `docker/setup-buildx-action@v3`                        |
| Emulación para arm64         | `docker/setup-qemu-action@v3`                          |
| Build + push                 | `docker/build-push-action@v6` (`push: true`)           |
| Tags automáticos             | `docker/metadata-action@v5`                            |
| Multi-arch                   | `platforms: linux/amd64,linux/arm64`                   |
| Encadenar jobs               | `needs: test`                                          |
| Credenciales seguras         | `${{ secrets.DOCKERHUB_TOKEN }}`                       |

---

[Día 23 — Preparar el servidor](../23_Preparar_Servidor/readme.md)
