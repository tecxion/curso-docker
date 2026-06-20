# Día 14 · Reto — Añadir el endpoint `POST /tareas`

> Parte del [Día 14 — La app Python completa](readme.md).

---

## Enunciado

La app actual solo permite **leer** tareas. Tu misión es añadir la capacidad de **crear** nuevas tareas desde la API.

Implementa un endpoint `POST /tareas` que:

1. Reciba un cuerpo JSON con el campo `titulo` (string obligatorio).
2. Inserte una nueva fila en la tabla `tareas` de PostgreSQL.
3. Devuelva la tarea recién creada (con su `id` y `creada_en` asignados por la BD) con código HTTP `201 Created`.
4. Si el campo `titulo` no viene en el cuerpo o viene vacío, devuelva un error `400 Bad Request` con un mensaje descriptivo.

### Ejemplo de uso

```bash
# Crear una nueva tarea
curl -X POST http://localhost:5001/tareas \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Aprender multi-stage builds"}'
```

Respuesta esperada (HTTP 201):

```json
{
  "tarea": {
    "id": 7,
    "titulo": "Aprender multi-stage builds",
    "completada": false,
    "creada_en": "2026-06-19 10:30:00.123456"
  }
}
```

### Pistas

- Flask lee el cuerpo JSON con `request.get_json()`.
- Para insertar y recuperar la fila en una sola consulta, usa `INSERT ... RETURNING id, titulo, completada, creada_en::text`.
- Recuerda hacer `conn.commit()` después del `INSERT`.
- El import que necesitas añadir: `from flask import Flask, jsonify, request`.

---

<details>
<summary><strong>Solución</strong> — despliega cuando lo hayas intentado</summary>

### Código del endpoint

Añade este bloque a `app/app.py`, justo después del endpoint `/tareas` existente y antes del bloque de arranque:

```python
from flask import Flask, jsonify, request   # añade 'request' al import existente

@app.route("/tareas", methods=["POST"])
def crear_tarea():
    """
    Crea una nueva tarea a partir del JSON recibido en el cuerpo.

    Cuerpo esperado:
      { "titulo": "texto de la tarea" }

    Respuesta exitosa (HTTP 201):
      { "tarea": { "id": ..., "titulo": ..., "completada": ..., "creada_en": ... } }
    """
    datos = request.get_json()

    # Validación: el campo 'titulo' es obligatorio y no puede estar vacío
    if not datos or not datos.get("titulo", "").strip():
        return jsonify({"error": "El campo 'titulo' es obligatorio y no puede estar vacío"}), 400

    titulo = datos["titulo"].strip()

    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        # INSERT ... RETURNING: inserta y recupera la fila en una sola consulta
        cur.execute(
            """
            INSERT INTO tareas (titulo)
            VALUES (%s)
            RETURNING id, titulo, completada, creada_en::text;
            """,
            (titulo,),
        )
        nueva = cur.fetchone()
        conn.commit()          # confirma la transacción — sin esto el INSERT no se persiste
        cur.close()
        conn.close()
        return jsonify({"tarea": dict(nueva)}), 201   # 201 Created
    except Exception as e:
        return jsonify({"error": str(e)}), 500
```

### Cómo probar

Con el stack levantado (`docker compose up -d --build` desde `practica/proyecto/`):

```bash
# Crear una tarea nueva
curl -X POST http://localhost:5001/tareas \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Aprender multi-stage builds"}'

# Verificar que aparece en la lista
curl http://localhost:5001/tareas

# Probar la validación (titulo vacío → 400)
curl -X POST http://localhost:5001/tareas \
  -H "Content-Type: application/json" \
  -d '{"titulo": ""}'

# Probar la validación (sin titulo → 400)
curl -X POST http://localhost:5001/tareas \
  -H "Content-Type: application/json" \
  -d '{}'
```

Respuesta esperada para el caso de error:

```json
{"error": "El campo 'titulo' es obligatorio y no puede estar vacío"}
```

### Por qué `RETURNING`

Podríamos insertar con `INSERT INTO tareas (titulo) VALUES (%s)` y luego hacer un `SELECT` por separado para obtener el `id` asignado. Pero `RETURNING` lo hace en una sola roundtrip a la base de datos: más eficiente y sin riesgo de condición de carrera si hubiera inserciones concurrentes.

</details>

---

[Volver al readme del día](readme.md) | [Día 15 — Multi-stage builds](../15_Multistage_Builds/)
