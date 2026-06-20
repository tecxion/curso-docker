## Task 4: Día 03 — `03_Primeros_Comandos`

**Files:** `03_Primeros_Comandos/readme.md`, `practica/comandos.md` (lista de comandos para copiar/pegar), `reto.md`.

**readme.md — secciones:** ciclo de vida de un contenedor (created→running→stopped→removed); `docker run` y flags `-d`, `-it`, `-p`, `--name`, `-e`, `--rm`; `ps` / `ps -a`; `stop`/`start`/`restart`; `rm`; `logs` (y `-f`); `exec -it` para entrar a un contenedor; ejemplo guiado levantando `nginx` y viéndolo en el navegador; **paralelismo con Docker Desktop**: hacer lo mismo desde la GUI (ver el contenedor en Containers, abrir sus logs, su terminal y el botón de borrar) para asociar cada comando con su equivalente visual.

**practica/comandos.md:** secuencia comentada que levanta nginx, lo inspecciona, entra con exec y lo borra.

**reto.md:** levantar un contenedor `nginx` con nombre propio en el puerto 8080, ver logs, entrar con exec, pararlo y borrarlo. Solución incluida.

**Verification:** flags correctos; el ejemplo de nginx publica puerto bien; (si hay Docker) la secuencia funciona.

