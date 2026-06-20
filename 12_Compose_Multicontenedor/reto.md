# Día 12 · Reto — Endpoint para contar tareas

## Enunciado

La práctica de hoy ya tiene el endpoint `GET /tareas` que devuelve todas las filas.
Tu reto es añadir un endpoint nuevo:

```
GET /tareas/contar
```

Debe devolver en JSON **solo el número de filas** de la tabla `tareas`, sin listar su contenido:

```json
{"total": 7}
```

### Pistas

- La query SQL que necesitas es: `SELECT COUNT(*) FROM tareas;`
- `COUNT(*)` devuelve una sola fila con una sola columna.
- Puedes reutilizar la función `get_conn()` que ya existe en `app.py`.
- El endpoint nuevo va en `practica/app/app.py`.
- Después de modificar el código, necesitas reconstruir la imagen con `--build`.

---

<details>
<summary>Solución</summary>

### 1. Añade el endpoint en `practica/app/app.py`

Inserta esta función después del endpoint `/tareas`:

```python
@app.route("/tareas/contar")
def tareas_contar():
    """
    Devuelve el número total de tareas en la BD.
    Usa SELECT COUNT(*) en lugar de traer todas las filas — más eficiente.
    """
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM tareas;")
        total = cur.fetchone()[0]   # fetchone() devuelve una tupla; [0] es el COUNT
        cur.close()
        conn.close()
        return jsonify({"total": total})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
```

### 2. Reconstruye y levanta

```bash
# Desde practica/
docker compose up -d --build
```

El flag `--build` fuerza que Compose reconstruya la imagen de la app con el código nuevo.

### 3. Verifica

```bash
curl localhost:5001/tareas/contar
```

Respuesta esperada:

```json
{"total":7}
```

### 4. Verificación adicional: añadir una tarea y volver a contar

Puedes conectarte a la BD y añadir una fila para comprobar que el contador se actualiza:

```bash
# Abrir una shell en el contenedor de Postgres
docker compose exec db psql -U alumno -d cursodocker

# Dentro del prompt de psql:
INSERT INTO tareas (titulo) VALUES ('Reto del Día 12 completado');
SELECT COUNT(*) FROM tareas;
\q
```

Después:

```bash
curl localhost:5001/tareas/contar
# → {"total":8}
```

</details>

---

[Volver al readme del día](readme.md) | [Día 13 — Compose avanzado](../13_Compose_Avanzado/)
