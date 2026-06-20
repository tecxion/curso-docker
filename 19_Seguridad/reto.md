# Día 19 · Reto — Endurece el Dockerfile

> Parte del [Día 19 — Seguridad de contenedores](readme.md)

---

## Enunciado

Toma el Dockerfile original del [Día 14](../14_App_Python_Completa/practica/proyecto/app/Dockerfile), que ejecuta la app como **root**, y endurécelo aplicando las prácticas del Día 19.

Tu tarea:

1. **Añadir un usuario no-root** con `useradd` (uid 1001, shell nologin) y cambiar la propiedad de `/app` a ese usuario.
2. **Ejecutar el contenedor** con `--read-only --tmpfs /tmp` para impedir escritura en el sistema de ficheros.
3. **Escanear la imagen** resultante con Docker Scout o Trivy para ver si tiene vulnerabilidades conocidas.
4. **Verificar** que `whoami` dentro del contenedor devuelve `appuser` y no `root`.

### Pistas

- El Dockerfile original del Día 14 no tiene instrucción `USER`. Todo corre como root.
- Recuerda que `chown` debe ir antes de `USER` (necesitas root para cambiar propietarios).
- Flask escucha en el puerto 5000 (> 1024), así que no necesitas la capability `NET_BIND_SERVICE`.

---

<details>
<summary>Solución</summary>

### Dockerfile endurecido

```dockerfile
# Día 19 — Curso de Docker — Dockerfile seguro (usuario no-root)
FROM python:3.12-slim

WORKDIR /app

# Dependencias primero (aprovechar caché de capas)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código fuente
COPY . .

# Crear usuario no-root y asignar permisos
RUN useradd --create-home --uid 1001 --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

# Cambiar a usuario sin privilegios
USER appuser

EXPOSE 5000
CMD ["python", "app.py"]
```

### Construir la imagen

```bash
docker build -t mi-app-segura -f Dockerfile.seguro .
```

### Verificar usuario

```bash
docker run --rm mi-app-segura whoami
# appuser

docker run --rm mi-app-segura id
# uid=1001(appuser) gid=1001(appuser) groups=1001(appuser)
```

### Ejecutar con opciones de seguridad

```bash
docker run -d \
  --name app-segura \
  --read-only \
  --tmpfs /tmp \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  -p 5001:5000 \
  mi-app-segura
```

### Escanear con Docker Scout

```bash
docker scout quickview mi-app-segura
```

### Escanear con Trivy

```bash
trivy image mi-app-segura
```

### Buscar secretos en las capas

```bash
docker history --no-trunc mi-app-segura
```

</details>

---

[Volver al readme del día](readme.md) | [Día 20 — Registries](../20_Registries/)
