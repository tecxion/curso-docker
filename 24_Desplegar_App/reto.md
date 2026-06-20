# Día 24 · Reto — Despliega y comprueba

> Parte del [Día 24 — Desplegar la app en el servidor](readme.md)

## El reto

Despliega la app en el servidor usando la **imagen publicada en el registry** y
el **compose de producción**, y luego comprueba que responde.

1. En el servidor, copia el `docker-compose.prod.yml` y el `init.sql`.
2. Crea el `.env.prod` a partir de la plantilla, con `IMAGE` apuntando a tu
   imagen del registry y una `POSTGRES_PASSWORD` fuerte.
3. Haz `pull` de la imagen y arranca el stack con `up -d`.
4. Verifica:
   - `docker compose ps` → ambos servicios **healthy**.
   - `curl localhost:5001/salud` → `{"status":"ok"}`.
   - `curl localhost:5001/tareas` → devuelve **6 tareas**.

**¿No tienes servidor todavía?** Simúlalo en local: construye la imagen del
proyecto del Día 14, etiquétala con el nombre que pondrás en `IMAGE`, y arranca
el compose de producción apuntando a esa imagen local (sin pasar por el
registry). El resultado es el mismo flujo de producción, en tu máquina.

---

<details>
<summary>Solución</summary>

### Opción A — En el servidor (con imagen ya publicada en el registry)

```bash
# 1. Sitúate en el directorio del proyecto (clonado o copiado con scp)
cd ~/cursodocker/24_Desplegar_App/practica

# 2. Crea el fichero de variables de producción
cp .env.prod.example .env.prod
nano .env.prod
#   IMAGE=tu_usuario_dockerhub/cursodocker-app:1.0
#   POSTGRES_PASSWORD=<clave generada con: openssl rand -base64 24>

# 3. Login en el registry (solo si la imagen es privada)
docker login

# 4. Descarga la imagen y arranca el stack
#    --env-file .env.prod: imprescindible para resolver ${IMAGE} y las variables
#    del healthcheck (Compose solo carga ".env" por defecto, no ".env.prod").
docker compose --env-file .env.prod -f docker-compose.prod.yml pull
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d

# 5. Verificación
docker compose --env-file .env.prod -f docker-compose.prod.yml ps
#   NAME                STATUS
#   practica-app-1      Up (healthy)
#   practica-db-1       Up (healthy)

curl localhost:5001/salud
#   {"status":"ok"}

curl localhost:5001/tareas
#   {"tareas":[ ...6 elementos... ],"total":6}
```

### Opción B — Simulación local (sin servidor, sin registry)

La idea: construir la imagen del Día 14, etiquetarla con el nombre que pondremos
en `IMAGE`, y arrancar el compose de producción usando esa imagen LOCAL. Como la
imagen ya existe en tu Docker local, el `up` no necesita descargarla del registry.

```bash
# 1. Construye la imagen desde el proyecto del Día 14 y etiquétala
cd ../../14_App_Python_Completa/practica/proyecto
docker build -t miusuario/cursodocker-app:1.0 ./app

# 2. Vuelve a la práctica del Día 24
cd ../../../24_Desplegar_App/practica

# 3. Necesitamos el init.sql donde el compose lo espera (./db/init.sql)
mkdir -p db
cp ../../14_App_Python_Completa/practica/proyecto/db/init.sql ./db/init.sql

# 4. Crea el .env.prod apuntando a la imagen LOCAL
cp .env.prod.example .env.prod
#   Edita .env.prod:
#   IMAGE=miusuario/cursodocker-app:1.0
#   POSTGRES_PASSWORD=una_clave_de_prueba_local

# 5. Arranca el compose de producción (no hace falta 'pull': la imagen es local).
#    --env-file .env.prod resuelve ${IMAGE} y las variables del healthcheck.
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d

# 6. Verificación
docker compose --env-file .env.prod -f docker-compose.prod.yml ps    # ambos healthy
curl localhost:5001/salud                                            # {"status":"ok"}
curl localhost:5001/tareas                                           # 6 tareas, "total":6

# 7. Limpieza (¡-v borra el volumen, está bien en una prueba local!)
docker compose --env-file .env.prod -f docker-compose.prod.yml down -v
```

### Resultado esperado de `/tareas`

La respuesta debe contener las 6 tareas oficiales del curso y `"total":6`:

```json
{
  "tareas": [
    {"id":1,"titulo":"Instalar Docker y Docker Desktop","completada":true,"creada_en":"..."},
    {"id":2,"titulo":"Entender imágenes y contenedores","completada":true,"creada_en":"..."},
    {"id":3,"titulo":"Escribir el primer Dockerfile","completada":true,"creada_en":"..."},
    {"id":4,"titulo":"Conectar Flask con PostgreSQL","completada":true,"creada_en":"..."},
    {"id":5,"titulo":"Usar volúmenes y redes en Compose","completada":true,"creada_en":"..."},
    {"id":6,"titulo":"Añadir healthchecks al Compose","completada":false,"creada_en":"..."}
  ],
  "total": 6
}
```

Si `/salud` responde pero `/tareas` da error 500, revisa que la
`POSTGRES_PASSWORD` del `.env.prod` coincide con la que usó la BD al crear el
volumen. Si la cambiaste después, recrea el volumen con `down -v` y vuelve a
`up -d`.

</details>

---

[Volver al readme del día](readme.md) | [Día 25 — Dominio y HTTPS](../25_Dominio_Y_HTTPS/)
