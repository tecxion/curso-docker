# Día 28 · Reto — Despliega la app en Kubernetes

> Parte del [Día 28 — Kubernetes (primer contacto)](readme.md)

## Enunciado

Vas a desplegar la app del curso (Flask + PostgreSQL) en un clúster de Kubernetes local y acceder a ella desde fuera.

### Lo que tienes que hacer

1. Arranca un clúster local: **k3s** (en una Raspberry Pi), **minikube** o el **Kubernetes de Docker Desktop**.
2. Publica la imagen de la app en un registry accesible por el clúster (Docker Hub o tu registry privado del Día 20) y pon su nombre en [`practica/k8s/deployment.yaml`](practica/k8s/deployment.yaml).
3. Aplica los tres manifiestos **en orden** (primero la BD).
4. Comprueba que los pods están en `Running`.
5. Accede a la app por el **NodePort** y verifica que `/salud` responde y `/tareas` devuelve las 6 tareas.
6. Limpia el clúster.

### Pistas

- Valida los manifiestos antes de aplicarlos: `kubectl apply --dry-run=client -f practica/k8s/`.
- Si un pod no arranca, `kubectl describe pod <nombre>` y `kubectl logs <nombre>` te dicen por qué.
- En minikube, la IP del nodo es `minikube ip`. En Docker Desktop, es `localhost`.
- La app encuentra la BD por el nombre del Service `postgres` (no por IP).
- Recuerda: la tabla `tareas` se crea sola solo si añades el `init.sql` (este reto usa la imagen tal cual; si tu BD arranca vacía, créala con `kubectl exec` o monta el init como ConfigMap — ver solución).

---

<details>
<summary>Solución</summary>

### 1. Arrancar el clúster (ejemplo con minikube)

```bash
minikube start
kubectl get nodes      # el nodo debe estar Ready
```

### 2. Imagen de la app

```bash
# Construir, etiquetar y publicar (cambia "usuario" por el tuyo)
docker build -t usuario/cursodocker-app:1.0 ../14_App_Python_Completa/practica/proyecto/app
docker push usuario/cursodocker-app:1.0
```

Edita `deployment.yaml` y pon `image: usuario/cursodocker-app:1.0`.

### 3. Aplicar los manifiestos en orden

```bash
kubectl apply -f practica/k8s/postgres.yaml
kubectl apply -f practica/k8s/deployment.yaml
kubectl apply -f practica/k8s/service.yaml
```

### 4. Comprobar los pods

```bash
kubectl get pods
```

```text
NAME                        READY   STATUS    RESTARTS   AGE
app-7d9c8f5b6c-abcde        1/1     Running   0          40s
app-7d9c8f5b6c-fghij        1/1     Running   0          40s
postgres-6b4d7c8f9d-klmno   1/1     Running   0          60s
```

### 5. Acceder por NodePort

```bash
# minikube:
curl http://$(minikube ip):30080/salud
# {"status":"ok"}

curl http://$(minikube ip):30080/tareas
# {"tareas":[...],"total":6}
```

> Si `/tareas` da error de "relation tareas does not exist", la BD arrancó sin el esquema. Crea la tabla con el init.sql del Día 14 montándolo como ConfigMap, o ejecútalo a mano:
> ```bash
> kubectl exec -it deployment/postgres -- psql -U alumno -d cursodocker -c "CREATE TABLE IF NOT EXISTS tareas (id SERIAL PRIMARY KEY, titulo VARCHAR(200) NOT NULL, completada BOOLEAN DEFAULT FALSE, creada_en TIMESTAMP DEFAULT NOW());"
> ```

### 6. Limpieza

```bash
kubectl delete -f practica/k8s/
minikube stop      # o: minikube delete
```

</details>

---

[Volver al readme del día](readme.md) | [Día 29 — Monitorización](../29_Monitorizacion/)
