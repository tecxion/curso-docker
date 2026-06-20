# Día 09 — Configuración y variables de entorno

Hasta ahora la app Flask tiene el puerto 5000 escrito directamente en el Dockerfile. Eso funciona en local, pero en el mundo real necesitas la misma imagen corriendo en desarrollo, staging y producción con configuraciones distintas: otra base de datos, otro puerto, otra clave de API. La solución es no meter la configuración en la imagen sino pasársela **desde fuera en tiempo de ejecución**. Eso es lo que aprenderás hoy.

---

## El problema: configuración hardcodeada en la imagen

Imagina que tu Dockerfile incluye esto:

```dockerfile
# MAL: la URL de la base de datos está metida en la imagen
ENV DATABASE_URL=postgresql://admin:supersecret@localhost/prod
```

Si quieres cambiar la contraseña tienes que reconstruir la imagen. Si subes ese Dockerfile a GitHub, las credenciales quedan expuestas para siempre en el historial de git. Este es exactamente el tipo de error que ha causado filtraciones de datos en empresas reales.

La alternativa correcta: la imagen define valores por defecto seguros (o vacíos), y cada entorno aporta los valores reales al arrancar el contenedor.

---

## Variables de entorno: `-e` y `--env-file`

### Pasar una variable suelta con `-e`

```bash
# Arrancar la app Flask con PORT=8080 en lugar del valor por defecto
docker run -d \
  -p 8080:8080 \
  -e PORT=8080 \
  --name flask_dev \
  mi_app_flask
```

`-e NOMBRE=valor` inyecta una variable de entorno directamente en el contenedor. El proceso que corre dentro la ve como si hubiera sido definida en el shell.

Puedes pasar varias:

```bash
docker run -d \
  -e PORT=8080 \
  -e FLASK_DEBUG=1 \
  -e DB_HOST=localhost \
  mi_app_flask
```

### Pasar muchas variables con `--env-file`

Cuando las variables son muchas (o secretas), gestionarlas una a una con `-e` es incómodo. La alternativa es un **archivo `.env`**:

```bash
# Usando un archivo con todas las variables
docker run -d \
  -p 8080:8080 \
  --env-file .env \
  --name flask_dev \
  mi_app_flask
```

Docker lee el archivo línea a línea y convierte cada `NOMBRE=valor` en una variable de entorno del contenedor.

---

## Qué es un archivo `.env` y su formato

Un archivo `.env` es un fichero de texto plano donde cada línea define una variable:

```ini
# Comentarios con almohadilla
PORT=5000

# Configuración de la base de datos (para el Día 10)
POSTGRES_USER=admin
POSTGRES_PASSWORD=mi_contraseña_secreta
POSTGRES_DB=curso_docker
```

Reglas del formato:
- Una variable por línea: `NOMBRE=valor`
- Sin espacios alrededor del `=`
- Las líneas que empiezan con `#` son comentarios y se ignoran
- Las líneas en blanco se ignoran

### Por qué el `.env` NO se sube a git

El archivo `.env` contiene contraseñas, claves de API y otros valores sensibles. Si lo subes a GitHub, esos secretos quedan expuestos públicamente y es muy difícil borrarlos del historial de git (aunque elimines el archivo, sigue en los commits anteriores).

La práctica estándar es:

1. Añadir `.env` al `.gitignore` — este curso ya lo hace por defecto.
2. Subir al repositorio un archivo `.env.example` con las variables pero **sin valores reales**, solo con comentarios o valores ficticios. Sirve de plantilla.
3. Cada desarrollador o servidor copia `.env.example` a `.env` y rellena los valores reales.

```bash
# El primer paso al clonar el repositorio:
cp .env.example .env
# Luego editar .env con los valores reales de tu entorno
```

---

## `ENV` en el Dockerfile vs variables de runtime

Hay dos momentos en que se pueden definir variables de entorno y es importante entender la diferencia:

```text
  DOCKERFILE (tiempo de build / imagen)
  ┌──────────────────────────────────────────────────────────┐
  │  ENV PORT=5000                                           │
  │  → Se "hornea" en la imagen                              │
  │  → Todos los contenedores de esta imagen parten de 5000  │
  │  → Cambiarla requiere reconstruir la imagen              │
  └──────────────────────────────────────────────────────────┘
                          │
                          ↓  docker run -e PORT=8080
  RUNTIME (tiempo de ejecución / contenedor)
  ┌──────────────────────────────────────────────────────────┐
  │  -e PORT=8080  /  --env-file .env                        │
  │  → Solo afecta a ESE contenedor                          │
  │  → No modifica la imagen                                 │
  │  → GANA sobre el valor del Dockerfile                    │
  └──────────────────────────────────────────────────────────┘
```

**Regla práctica:** usa `ENV` en el Dockerfile para valores por defecto razonables (como `PORT=5000`). Usa `-e` o `--env-file` para sobreescribir esos valores en cada entorno. La variable de runtime siempre gana sobre la del Dockerfile.

La app Flask del curso ya sigue este patrón:

```python
# app.py — lee PORT del entorno, con 5000 como valor por defecto
port = int(os.environ.get("PORT", 5000))
```

---

## Nociones de secretos: por qué `-e` no es suficiente para datos muy sensibles

Pasar variables con `-e` o `--env-file` es mucho mejor que hardcodear valores en la imagen, pero tiene una limitación: **las variables son visibles en texto plano** si alguien tiene acceso al host Docker.

```bash
# Cualquiera con acceso a Docker puede ver las variables de entorno
docker inspect flask_dev
```

En la salida JSON verás algo así:

```json
"Env": [
    "PORT=8080",
    "POSTGRES_PASSWORD=mi_contraseña_secreta",
    ...
]
```

También quedan en el historial del shell si las escribiste directamente en la terminal.

Para secretos reales (claves de producción, tokens OAuth, certificados), existen soluciones más robustas:

- **Docker Secrets** (modo Swarm): los secretos se almacenan cifrados y se montan como ficheros dentro del contenedor, nunca como variables de entorno.
- **Herramientas externas**: HashiCorp Vault, AWS Secrets Manager, Azure Key Vault.

En el **Día 19** (Seguridad) exploraremos estas opciones en detalle. Por ahora, `--env-file` es perfectamente válido para entornos de desarrollo y proyectos personales, siempre que el `.env` no salga del servidor y esté protegido con permisos de sistema de ficheros.

---

## Buenas prácticas: la filosofía 12-factor

La [metodología 12-factor](https://12factor.net/es/) es un conjunto de principios para construir aplicaciones modernas. Su tercer factor dice:

> **"Guarda la configuración en el entorno"** — todo lo que varía entre despliegues (URLs de bases de datos, credenciales, URLs de servicios externos) debe ir en variables de entorno, no en el código.

Aplicado a Docker, esto significa:

| Qué va en la imagen | Qué va en variables de entorno |
|---------------------|-------------------------------|
| El código de la app | Contraseñas y credenciales |
| Las dependencias (pip, npm) | URLs de bases de datos |
| Los archivos estáticos | Puertos y modos de ejecución |
| El comando de arranque | Claves de API externas |

La imagen resultante es **portable**: la misma imagen en desarrollo usa una base de datos local; en producción usa la base de datos real, sin modificar una sola línea de código.

---

## Ejemplo completo: app Flask con variables de entorno

```bash
# 1. Construir la imagen (igual que siempre, desde la carpeta del Día 06)
docker build -t mi_app_flask:v1 .

# 2. Crear un archivo .env con la configuración
#    (recuerda: este archivo NO se sube a git)
cat > .env << 'EOF'
PORT=8080
FLASK_DEBUG=1
EOF

# 3. Arrancar el contenedor usando el archivo .env
docker run -d \
  -p 8080:8080 \
  --env-file .env \
  --name flask_config \
  mi_app_flask:v1

# 4. Verificar que el contenedor arrancó bien
docker ps

# 5. Comprobar que la app responde en el puerto nuevo
curl localhost:8080

# 6. Ver las variables de entorno que ve el contenedor
docker exec flask_config env

# 7. Limpieza
docker rm -f flask_config
rm .env
```

---

## Resumen

- Usa **`-e NOMBRE=valor`** para inyectar variables de entorno sueltas al arrancar un contenedor.
- Usa **`--env-file .env`** cuando tengas varias variables o valores sensibles.
- El archivo **`.env`** es de texto plano con formato `NOMBRE=valor`; nunca lo subas a git.
- Sube siempre un **`.env.example`** como plantilla sin valores reales.
- **`ENV` en el Dockerfile** hornea un valor por defecto en la imagen; las variables de runtime lo sobreescriben.
- Las variables pasadas con `-e` son visibles en `docker inspect`; para secretos de verdad, usa Docker Secrets (Día 19).
- La filosofía **12-factor** dice que toda configuración que varía entre entornos debe ir en variables de entorno, no en el código.

Mañana levantarás tu primera base de datos PostgreSQL en un contenedor. Toda su configuración (usuario, contraseña, nombre de la base de datos) se pasa exactamente así: con variables de entorno.

---

[Día 10 — Bases de datos en contenedores](../10_Bases_De_Datos/)
