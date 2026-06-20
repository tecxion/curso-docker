# Reto — Día 03

## Enunciado

Pon en práctica todo lo que has aprendido hoy con esta secuencia:

1. Arranca un contenedor `nginx` en **segundo plano** (`-d`), con:
   - Nombre: `mi_servidor` (o el que quieras, pero ponle uno explícito con `--name`)
   - Puerto publicado: `8080` en tu máquina apuntando al `80` del contenedor
2. Comprueba que aparece en `docker ps`.
3. Ve sus logs con `docker logs`.
4. Entra al contenedor con `docker exec -it` y ejecuta `ls /usr/share/nginx/html` para ver los archivos que sirve.
5. Sale del contenedor (escribe `exit` o `Ctrl + D`).
6. Para el contenedor con `docker stop`.
7. Bórralo con `docker rm`.
8. Confirma con `docker ps -a` que ya no existe.

**Bonus:** repite el ejercicio añadiendo el flag `--rm` al `docker run`. Comprueba qué pasa cuando haces `docker stop` esta vez (pista: `docker ps -a` no mostrará el contenedor).

---

<details>
<summary>Solución</summary>

### Paso 1 — Arrancar nginx

```bash
docker run -d --name mi_servidor -p 8080:80 nginx
```

Verás un ID largo como respuesta. Eso significa que el contenedor arrancó correctamente.

### Paso 2 — Verificar con `docker ps`

```bash
docker ps
```

Salida esperada:

```text
CONTAINER ID   IMAGE   COMMAND                  CREATED        STATUS        PORTS                  NAMES
abc123def456   nginx   "/docker-entrypoint.…"   3 seconds ago  Up 2 seconds  0.0.0.0:8080->80/tcp   mi_servidor
```

### Paso 3 — Ver los logs

```bash
docker logs mi_servidor
```

Verás las trazas de arranque de nginx (configuración y procesos worker).

### Paso 4 — Entrar al contenedor

```bash
docker exec -it mi_servidor bash
```

Ya estás dentro. Ejecuta:

```bash
ls /usr/share/nginx/html
```

Salida esperada:

```text
50x.html
index.html
```

### Paso 5 — Salir del contenedor

```bash
exit
```

### Paso 6 — Parar el contenedor

```bash
docker stop mi_servidor
```

### Paso 7 — Borrar el contenedor

```bash
docker rm mi_servidor
```

### Paso 8 — Confirmar que ya no existe

```bash
docker ps -a
```

`mi_servidor` no debe aparecer en la lista.

---

### Bonus — con `--rm`

```bash
docker run -d --name mi_servidor_tmp --rm -p 8080:80 nginx
docker stop mi_servidor_tmp
docker ps -a   # ya no aparece: --rm lo borró automáticamente al pararse
```

El flag `--rm` es muy útil para pruebas rápidas: no tienes que acordarte de hacer `docker rm` después.

</details>
