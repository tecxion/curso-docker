# Día 22 · Reto — Añade tests al pipeline

> Parte del [Día 22 — CI/CD con Docker y GitHub Actions](readme.md)

---

## Enunciado

Partes de un workflow que **solo construye y sube** la imagen a Docker Hub, sin
probar nada antes:

```yaml
name: CI/CD Docker

on:
  push:
    branches: [main]

jobs:
  build-push:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-qemu-action@v3
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          context: ./app
          platforms: linux/amd64,linux/arm64
          push: true
          tags: ${{ secrets.DOCKERHUB_USERNAME }}/cursodocker-app:latest
```

El problema es evidente: si alguien rompe el código y hace push, la imagen rota
se publica igual. Tu tarea es **poner una barrera de tests por delante del
build**.

Modifica el workflow para que:

1. Tenga un job `test` que se ejecute **antes** del build, y que el build dependa
   de él con `needs: test`.
2. El job `test` levante un **PostgreSQL real** como *service* del runner y
   pruebe la app contra esa base de datos (o, como alternativa más simple,
   ejecute un smoke test que compruebe que la app importa y responde).
3. El build **solo se ejecute si los tests pasan**.

### Pistas

- En GitHub Actions, un `services:` dentro de un job arranca un contenedor
  auxiliar (aquí, `postgres:16`) accesible desde los pasos del job en
  `localhost`.
- Pásale a la app las mismas variables de entorno que usa el [Día 14](../14_App_Python_Completa/)
  (`POSTGRES_HOST`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`).
- Para probar un endpoint real puedes arrancar la app en segundo plano y hacer
  `curl http://localhost:5000/salud`.
- El `healthcheck` del service de Postgres (`pg_isready`) evita que los tests
  arranquen antes de que la BD esté lista.

---

<details>
<summary>Solución</summary>

La idea es dividir el workflow en dos jobs encadenados. El job `test` levanta
`postgres:16` como service, instala las dependencias, arranca la app contra esa
BD y comprueba el endpoint `/salud`. El job `build-push` añade `needs: test`, así
que solo corre si los tests han pasado.

```yaml
# Día 22 — Reto — Workflow con tests por delante del build
name: CI/CD Docker

on:
  push:
    branches: [main]
  pull_request:

jobs:
  # ───────────────────────────────────────────────────────────────────────────
  # Job de tests con PostgreSQL real como service.
  # ───────────────────────────────────────────────────────────────────────────
  test:
    runs-on: ubuntu-latest

    # Contenedor auxiliar: una base de datos Postgres accesible en localhost:5432
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_USER: alumno
          POSTGRES_PASSWORD: secreto
          POSTGRES_DB: cursodocker
        ports:
          - 5432:5432
        # Espera a que Postgres acepte conexiones antes de seguir.
        options: >-
          --health-cmd "pg_isready -U alumno"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    # Variables que la app del Día 14 lee del entorno.
    env:
      POSTGRES_HOST: localhost
      POSTGRES_PORT: "5432"
      POSTGRES_USER: alumno
      POSTGRES_PASSWORD: secreto
      POSTGRES_DB: cursodocker

    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Configurar Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Instalar dependencias
        run: pip install -r app/requirements.txt

      # Smoke test rápido: la app debe importar sin errores.
      - name: Smoke test (import)
        run: |
          cd app
          python -c "import app; print('OK: la app importa')"

      # Test de integración: arranca la app contra el Postgres del service
      # y comprueba que el endpoint /salud responde 200.
      - name: Arrancar la app y probar /salud
        run: |
          cd app
          python app.py &          # arranca Flask en segundo plano
          sleep 5                   # dale tiempo a levantar y conectar a la BD
          curl --fail http://localhost:5000/salud
          echo "OK: /salud responde correctamente"

  # ───────────────────────────────────────────────────────────────────────────
  # Build y push: solo si "test" pasó y solo en push a main.
  # ───────────────────────────────────────────────────────────────────────────
  build-push:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Configurar QEMU
        uses: docker/setup-qemu-action@v3

      - name: Configurar Buildx
        uses: docker/setup-buildx-action@v3

      - name: Login en Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}

      - name: Build y push multi-arch
        uses: docker/build-push-action@v6
        with:
          context: ./app
          file: ./app/Dockerfile
          platforms: linux/amd64,linux/arm64
          push: true
          tags: ${{ secrets.DOCKERHUB_USERNAME }}/cursodocker-app:latest
```

### Alternativa con pytest

Si tu proyecto tiene tests escritos con **pytest**, el paso de prueba se
simplifica (y sigue beneficiándose del service de Postgres):

```yaml
      - name: Ejecutar pytest
        run: |
          pip install pytest requests
          pytest -v
```

Lo importante es siempre lo mismo: el job `build-push` lleva `needs: test`, así
que **si cualquier test falla, la imagen no se construye ni se publica**.

</details>

---

[Volver al readme del día](readme.md) | [Día 23 — Preparar el servidor](../23_Preparar_Servidor/)
