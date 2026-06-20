# Día 08 — Redes

Ayer aprendiste a persistir datos con volúmenes. Hoy respondemos otra pregunta clave: **¿cómo se comunican los contenedores entre sí y con el exterior?** Esto es fundamental, porque en el Día 12 tu app Flask necesitará hablar con PostgreSQL. Hoy sentamos las bases de esa conversación.

---

## Cómo funciona la red en Docker

Cuando Docker arranca, crea su propia infraestructura de red virtual dentro de tu máquina. Cada contenedor recibe una dirección IP privada dentro de esa red. Por defecto esa red está aislada: los contenedores no ven el tráfico de tu host ni de Internet a menos que tú lo permitas explícitamente.

```text
  HOST (tu máquina)
  ┌──────────────────────────────────────────────────────────┐
  │                                                          │
  │   ┌──────────────────────────────────────────┐           │
  │   │  Red virtual Docker (bridge)             │           │
  │   │                                          │           │
  │   │  contenedor A   ←──────→   contenedor B  │           │
  │   │  172.17.0.2              172.17.0.3       │           │
  │   └──────────────────────────────────────────┘           │
  │                          │                               │
  │              puerto publicado con -p                     │
  │                          ↕                               │
  │                     localhost:8080                        │
  └──────────────────────────────────────────────────────────┘
```

---

## Drivers de red: bridge, host y none

Docker viene con tres drivers principales. Cada uno define cómo se conecta el contenedor al mundo exterior.

### bridge (el más común)

Es el driver por defecto. Crea una red virtual privada entre el host y los contenedores. Los contenedores de esta red están aislados entre sí a menos que los pongas explícitamente en la misma red.

```bash
# Sin especificar nada, Docker usa el driver bridge
docker run -d nginx
```

Cuándo usarlo: casi siempre. Es el modo estándar para aplicaciones web, bases de datos, APIs.

### host

El contenedor comparte directamente la interfaz de red del host. No hay aislamiento de red: lo que escucha en el puerto 80 del contenedor, lo escucha en el puerto 80 de tu máquina.

```bash
docker run --network host nginx
```

Cuándo usarlo: cuando necesitas el máximo rendimiento de red (monitoring, herramientas de red). En Mac/Windows con Docker Desktop este modo tiene limitaciones porque Docker corre dentro de una VM.

### none

El contenedor no tiene ninguna interfaz de red, solo la interfaz de loopback (`lo`). Completamente aislado.

```bash
docker run --network none ubuntu ip addr
```

Cuándo usarlo: tareas de procesamiento que no necesitan red (procesar ficheros, hacer cálculos). Máximo aislamiento de seguridad.

### Resumen visual

```text
  Driver   │  Comunicación con host  │  Comunicación entre contenedores  │  Caso de uso
  ─────────┼─────────────────────────┼───────────────────────────────────┼──────────────────
  bridge   │  Solo con -p            │  Solo en la misma red             │  Aplicaciones web
  host     │  Directa (mismo iface)  │  Mismo que host                   │  Alto rendimiento
  none     │  Ninguna                │  Ninguna                          │  Aislamiento total
```

---

## Red bridge por defecto vs redes personalizadas

Esta es la distinción más importante del día. Entiéndela bien: la necesitarás en el Día 12.

### Red bridge por defecto (`bridge`)

Cuando arrancas un contenedor sin especificar red, Docker lo conecta a la red bridge por defecto. Los contenedores en esta red se ven por IP, pero **no pueden resolverse entre sí por nombre**. El DNS interno de Docker no funciona en la red bridge por defecto.

```bash
# Dos contenedores en la red por defecto
docker run -d --name contenedor_a nginx
docker run -d --name contenedor_b nginx

# Desde contenedor_b, intentar hacer ping a contenedor_a por nombre — FALLA
docker exec contenedor_b ping contenedor_a
# ping: bad address 'contenedor_a'   ← no resuelve por nombre
```

### Redes personalizadas (la forma correcta)

Cuando creas tu propia red, Docker activa un servidor DNS interno que permite que los contenedores se resuelvan **por su nombre**. Así, tu app Flask puede conectarse a `postgres` (el nombre del contenedor) en lugar de tener que saber su IP (que puede cambiar).

```bash
# Crear una red personalizada
docker network create mi_red

# Arrancar dos contenedores en esa red
docker run -d --name contenedor_a --network mi_red nginx
docker run -d --name contenedor_b --network mi_red nginx

# Desde contenedor_b, hacer ping a contenedor_a por nombre — FUNCIONA
docker exec contenedor_b ping contenedor_a
# PING contenedor_a (172.18.0.2): 56 data bytes
# 64 bytes from 172.18.0.2: seq=0 ttl=64 time=0.123 ms
```

```text
  Red bridge por defecto          Red personalizada
  ┌──────────────────────┐        ┌──────────────────────────────┐
  │  A: 172.17.0.2       │        │  A: 172.18.0.2 → "web"       │
  │  B: 172.17.0.3       │        │  B: 172.18.0.3 → "postgres"  │
  │                      │        │                              │
  │  A no puede pedir    │        │  A puede hacer:              │
  │  a B por nombre ✗    │        │  psql -h postgres ✓          │
  └──────────────────────┘        └──────────────────────────────┘
         sin DNS interno                   DNS interno activo
```

> **Regla práctica:** usa siempre redes personalizadas en proyectos reales. La red bridge por defecto es solo para pruebas rápidas de un único contenedor.

---

## Comandos de red

### Crear una red

```bash
# Crear una red personalizada con driver bridge (por defecto)
docker network create mi_red

# Especificando driver explícitamente (equivalente al anterior)
docker network create --driver bridge mi_red

# Con un rango de IPs personalizado
docker network create --subnet 192.168.100.0/24 mi_red
```

### Listar redes

```bash
docker network ls
```

```text
NETWORK ID     NAME      DRIVER    SCOPE
a1b2c3d4e5f6   bridge    bridge    local   ← red bridge por defecto
b2c3d4e5f6a1   host      host      local   ← red host
c3d4e5f6a1b2   none      null      local   ← sin red
d4e5f6a1b2c3   mi_red    bridge    local   ← tu red personalizada
```

### Inspeccionar una red

```bash
# Ver detalles: qué contenedores están conectados, rangos de IP, configuración
docker network inspect mi_red
```

### Conectar y desconectar contenedores en caliente

No hace falta parar el contenedor para cambiarlo de red.

```bash
# Conectar un contenedor ya arrancado a una red
docker network connect mi_red mi_contenedor

# Desconectar un contenedor de una red
docker network disconnect mi_red mi_contenedor
```

### Borrar una red

```bash
# Borrar una red (solo si no tiene contenedores conectados)
docker network rm mi_red

# Borrar todas las redes que no usa ningún contenedor
docker network prune
```

---

## Publicar puertos: `-p` (acceso desde el exterior)

Para que tráfico de tu host (o de Internet) llegue al contenedor, necesitas publicar puertos con `-p`.

```bash
# Formato: -p puerto_host:puerto_contenedor
docker run -d -p 8080:80 nginx

# Publicar en una IP específica del host (útil en servidores con varias interfaces)
docker run -d -p 127.0.0.1:8080:80 nginx

# Varios puertos a la vez
docker run -d -p 8080:80 -p 8443:443 nginx
```

```text
  Internet / tu navegador
          │
          ↓
    localhost:8080   ← puerto del HOST
          │
    ─── -p 8080:80 ────────────────────
          │
    contenedor:80    ← puerto del CONTENEDOR
```

### Comunicación interna: sin `-p`

Cuando dos contenedores están en la misma red personalizada, se comunican directamente **sin necesidad de publicar puertos**. El puerto solo es necesario para acceso desde fuera de la red Docker.

```bash
# Flask (en la misma red que postgres) puede conectarse a postgres:5432
# sin que postgres publique ningún puerto al host
docker run -d --name postgres --network mi_red postgres:16

# Flask puede conectarse internamente a postgres:5432
# El exterior (tu navegador) NO puede acceder a postgres directamente
docker run -d --name flask --network mi_red -p 5000:5000 mi_app_flask
```

```text
  HOST
  ┌──────────────────────────────────────────────────────┐
  │                                                      │
  │   ┌──────────────────────────────────────────────┐   │
  │   │  Red personalizada "mi_red"                  │   │
  │   │                                              │   │
  │   │  [flask]  ──→  postgres:5432  ←── [postgres] │   │
  │   │    ↑                                         │   │
  │   │    │ -p 5000:5000                            │   │
  │   └────┼─────────────────────────────────────────┘   │
  │        │                                             │
  │   localhost:5000 (accesible desde el host)           │
  │   postgres NO es accesible desde el host ✓           │
  └──────────────────────────────────────────────────────┘
```

> **Patrón clave para el Día 12:** Flask publica su puerto al host (`-p 5000:5000`) para que el navegador llegue a ella. PostgreSQL no publica nada, solo está en la red interna. Flask accede a Postgres por nombre de servicio: `postgresql://postgres:5432/midb`.

---

## Ejemplo guiado: dos contenedores que se hablan por nombre

Este ejemplo demuestra el DNS interno de las redes personalizadas de un extremo al otro.

```bash
# Paso 1 — Crear una red personalizada
docker network create dia08_demo

# Paso 2 — Arrancar nginx (simula un servicio web)
# Solo en la red interna, sin publicar puertos al host
docker run -d --name web --network dia08_demo nginx

# Paso 3 — Desde otro contenedor en la misma red,
# hacer curl a "web" por nombre (sin conocer su IP)
docker run --rm --network dia08_demo curlimages/curl \
  curl -s http://web

# Salida esperada: el HTML por defecto de nginx
# <!DOCTYPE html>
# <html>
# <head>
# <title>Welcome to nginx!</title>
# ...
```

El contenedor `curlimages/curl` encontró a `web` solo por su nombre. No se especificó ninguna IP. Eso es el DNS interno de Docker en acción.

### Contraste: la misma prueba en la red bridge por defecto (falla)

```bash
# Arrancar dos contenedores SIN especificar red (usan bridge por defecto)
docker run -d --name web_default nginx
docker run --rm curlimages/curl curl -s http://web_default

# Salida: error de resolución
# curl: (6) Could not resolve host: web_default
```

El nombre `web_default` no se resuelve porque la red bridge por defecto no tiene DNS interno.

### Limpieza del ejemplo

```bash
docker rm -f web web_default
docker network rm dia08_demo
```

---

## Docker Desktop: pestaña Networks

Si usas Docker Desktop (recomendado en Mac/Windows):

1. Abre Docker Desktop.
2. Ve a la pestaña **Containers** y selecciona un contenedor.
3. En la pestaña **Inspect** del contenedor verás la sección **Networks** con las redes a las que está conectado y su IP.
4. También puedes ver las redes en el panel izquierdo bajo la sección **Networks** (disponible en versiones recientes de Docker Desktop).

---

## Resumen

- Docker ofrece tres drivers principales: **bridge** (el habitual), **host** (sin aislamiento) y **none** (sin red).
- La red bridge **por defecto** no tiene DNS interno: los contenedores no se ven por nombre.
- Las redes **personalizadas** tienen DNS interno activado: los contenedores se resuelven por nombre. Úsalas siempre en proyectos reales.
- Usa **`-p`** solo cuando quieras que el tráfico llegue desde fuera de la red Docker. La comunicación interna entre contenedores de la misma red no necesita `-p`.
- `docker network create/ls/inspect/connect/disconnect/rm` es tu kit de herramientas.

En el Día 12 verás esto en producción: Flask y PostgreSQL en la misma red, hablando por nombre de servicio con Docker Compose.

---

[Día 09 — Configuración y variables de entorno](../09_Configuracion_Y_Variables/)
