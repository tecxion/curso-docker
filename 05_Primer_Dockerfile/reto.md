# Día 05 — Reto: variables de entorno en tu imagen

## Enunciado

En el Día 05 has creado una imagen que siempre imprime el mismo mensaje. El reto de hoy es hacer ese mensaje **dinámico**: que salude a quien tú quieras sin tener que modificar el código cada vez.

### Lo que tienes que lograr

1. Modifica `practica/app.py` para que lea una variable de entorno llamada `NOMBRE`.
   - Si la variable está definida, el script saluda a ese nombre.
   - Si no está definida, saluda a `"mundo"` por defecto.

2. Reconstruye la imagen:
   ```bash
   docker build -t dia05-demo .
   ```

3. Ejecuta el contenedor pasando la variable de entorno con `-e`:
   ```bash
   docker run --rm -e NOMBRE=Kiko dia05-demo
   ```

4. Verifica que la salida cambia según el nombre que pases.

### Pistas

- En Python, `os.environ.get("NOMBRE", "mundo")` devuelve el valor de la variable `NOMBRE` si existe, o `"mundo"` si no.
- No necesitas tocar el `Dockerfile` para este reto. El cambio es solo en `app.py`.
- Prueba también sin `-e` para confirmar que el valor por defecto funciona:
  ```bash
  docker run --rm dia05-demo
  ```

---

<details>
<summary>Solución</summary>

### `app.py` modificado

```python
# Día 05 — Curso de Docker — script de ejemplo para nuestra primera imagen
# Parte del readme: ../readme.md

import os  # Importamos el módulo estándar para acceder a variables de entorno

# os.environ.get("NOMBRE", "mundo") devuelve el valor de NOMBRE si existe,
# o la cadena "mundo" si no está definida.
nombre = os.environ.get("NOMBRE", "mundo")

print(f"¡Hola, {nombre}, desde dentro de un contenedor Docker!")
print("Imagen construida con python:3.12-slim")
print("Curso de Docker — Día 05")
```

### Reconstruir la imagen

Desde la carpeta `practica/`:

```bash
docker build -t dia05-demo .
```

### Ejecutar con un nombre personalizado

```bash
docker run --rm -e NOMBRE=Kiko dia05-demo
```

Salida:

```text
¡Hola, Kiko, desde dentro de un contenedor Docker!
Imagen construida con python:3.12-slim
Curso de Docker — Día 05
```

### Ejecutar sin la variable (valor por defecto)

```bash
docker run --rm dia05-demo
```

Salida:

```text
¡Hola, mundo, desde dentro de un contenedor Docker!
Imagen construida con python:3.12-slim
Curso de Docker — Día 05
```

### ¿Por qué no hay que cambiar el Dockerfile?

Porque la imagen ya contiene el script. Al reconstruirla con `docker build`, Docker copia la versión nueva de `app.py`. La instrucción `CMD` no cambia: sigue siendo `python app.py`. El contenido dinámico llega en tiempo de ejecución a través de la variable de entorno, no en tiempo de construcción.

> En el Día 06 aprenderás la instrucción `ENV` del Dockerfile, que permite definir variables de entorno con un valor por defecto directamente en la imagen.

</details>

---

[Volver al readme del día](readme.md) | [Día 06 — Dockerfile a fondo](../06_Dockerfile_A_Fondo/)
