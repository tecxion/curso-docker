# Día 03 · Práctica — Secuencia de comandos comentada

> Parte del [Día 03 — Primeros comandos](../readme.md) del Curso de Docker.

Copia y pega cada bloque en tu terminal. Lee el comentario antes de ejecutar para saber qué va a pasar.

---

## 1. Arrancar nginx en segundo plano

```bash
# -d          → segundo plano (detached), tu terminal queda libre
# --name      → le damos el nombre "practica_nginx" para identificarlo fácil
# -p 8080:80  → el puerto 8080 de tu Mac apunta al puerto 80 del contenedor
# nginx       → la imagen que vamos a usar (se descarga sola si no la tienes)
docker run -d --name practica_nginx -p 8080:80 nginx
```

Deberías ver un ID largo (el ID del contenedor recién creado). Si ves un error de puerto ocupado, cambia 8080 por otro número, por ejemplo 8081.

---

## 2. Confirmar que está corriendo

```bash
# Muestra solo los contenedores en ejecución en este momento
docker ps
```

Salida esperada:

```text
CONTAINER ID   IMAGE   COMMAND                  CREATED        STATUS        PORTS                  NAMES
fc476aa6d509   nginx   "/docker-entrypoint.…"   5 seconds ago  Up 4 seconds  0.0.0.0:8080->80/tcp   practica_nginx
```

---

## 3. Probar que nginx responde

```bash
# curl hace una petición HTTP y muestra la respuesta en la terminal
# Deberías ver el HTML de la página de bienvenida de nginx
curl localhost:8080
```

O abre **http://localhost:8080** en tu navegador.

---

## 4. Ver los logs del contenedor

```bash
# Muestra todo lo que nginx ha escrito en su salida desde que arrancó
docker logs practica_nginx
```

```bash
# --tail 5  → solo las últimas 5 líneas
# -f        → sigue mostrando en tiempo real (Ctrl+C para salir)
docker logs --tail 5 -f practica_nginx
```

Pulsa `Ctrl + C` para salir del modo "seguir logs".

---

## 5. Ejecutar un comando puntual dentro del contenedor

```bash
# Ejecuta "ls" dentro del contenedor sin abrir una shell interactiva
# Muestra los archivos que sirve nginx por defecto
docker exec practica_nginx ls /usr/share/nginx/html
```

Salida esperada:

```text
50x.html
index.html
```

---

## 6. Entrar al contenedor con una shell interactiva

```bash
# -it  → modo interactivo con terminal
# bash → el comando que ejecutamos (abre una shell bash)
docker exec -it practica_nginx bash
```

Ahora estás dentro del contenedor. Puedes explorar:

```bash
# Ver la versión de nginx instalada
nginx -v

# Ver la configuración principal
cat /etc/nginx/nginx.conf

# Salir de la shell del contenedor
exit
```

---

## 7. Parar el contenedor

```bash
# Envía SIGTERM al proceso principal y espera que se detenga limpiamente
docker stop practica_nginx
```

El contenedor ya no está corriendo, pero todavía existe en disco.

---

## 8. Comprobar que está parado (no borrado)

```bash
# -a muestra TODOS los contenedores, incluidos los parados
docker ps -a
```

Salida esperada:

```text
CONTAINER ID   IMAGE   COMMAND                  CREATED         STATUS                    NAMES
fc476aa6d509   nginx   "/docker-entrypoint.…"   2 minutes ago   Exited (0) 5 seconds ago   practica_nginx
```

`Exited (0)` significa que se detuvo correctamente.

---

## 9. Borrar el contenedor

```bash
# rm borra el contenedor (tiene que estar parado; si no, usa rm -f)
docker rm practica_nginx
```

---

## 10. Verificar que ya no existe

```bash
# No debe aparecer practica_nginx en la lista
docker ps -a
```

---

## Secuencia completa de un vistazo

```bash
docker run -d --name practica_nginx -p 8080:80 nginx
docker ps
curl localhost:8080
docker logs practica_nginx
docker exec practica_nginx ls /usr/share/nginx/html
docker exec -it practica_nginx bash
# (dentro) exit
docker stop practica_nginx
docker ps -a
docker rm practica_nginx
docker ps -a
```
