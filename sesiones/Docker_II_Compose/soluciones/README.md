# Soluciones · Volúmenes, redes y Docker Compose

> Consulta las soluciones **después** de haberlo intentado. Si tu solución es distinta pero `comprobar_compose.py` da todas las comprobaciones correctas, también es válida.

Esta solución recorre la guía paso a paso: las preguntas de repaso, los retos de cada capítulo y la práctica final completa, con la salida que deberías ver y la explicación de cada decisión.

| Archivo | Qué es |
|---|---|
| [`compose.yaml`](compose.yaml) | El `compose.yaml` final de la práctica, con comentarios |
| [`Dockerfile`](Dockerfile) | La imagen del cargador |
| [`dockerignore`](dockerignore) | Aquí se llama `dockerignore` para que se vea; en tu carpeta tiene que llamarse `.dockerignore`, con el punto delante |
| [`gitignore`](gitignore) | Igual: en tu carpeta, `.gitignore` |

Con estos cuatro archivos y un `.env` con la contraseña cambiada, `comprobar_compose.py` da **18 de 19** tras el primer `docker compose up -d` y **19 de 19** después de `docker compose down` y `docker compose up -d`.

**Cómo leer los comandos.** Las líneas que empiezan por `$` se escriben en la terminal de tu ordenador (sin el `$`). Cuando un comando es distinto en PowerShell, aparece también en un bloque aparte, con `>`. Las salidas son las que da la solución; los identificadores, las fechas y las direcciones IP serán distintos en tu ordenador.

---

## Índice

1. [Punto de partida: preguntas de repaso](#1--punto-de-partida-preguntas-de-repaso)
2. [Volúmenes: retos](#2--volúmenes-retos)
3. [Redes: retos](#3--redes-retos)
4. [Docker Compose: retos](#4--docker-compose-retos)
5. [Práctica final, paso a paso](#5--práctica-final-paso-a-paso)
6. [Práctica final: retos extra](#6--práctica-final-retos-extra)
7. [Si algo no funciona](#7--si-algo-no-funciona)

---

## 1 · Punto de partida: preguntas de repaso

**1. ¿Qué diferencia hay entre `docker stop` y `docker rm`? ¿Cuál de los dos borra lo que el contenedor ha escrito?**

`docker stop` **para** el proceso del contenedor, pero el contenedor sigue existiendo (lo ves con `docker ps -a`) y conserva su capa de escritura: si lo vuelves a arrancar con `docker start`, todo lo que había escrito sigue ahí.

`docker rm` **borra** el contenedor, y con él su capa de escritura. Lo que había escrito dentro, y que no estuviera en un volumen o en un *bind mount*, se pierde. Es lo que te pasó con la tabla de PostgreSQL al borrar su contenedor.

**2. En `-p 5433:5432`, ¿cuál es el puerto de tu ordenador y cuál el del contenedor?**

La regla es **fuera:dentro**. El 5433 es el de tu ordenador: es al que te conectas desde fuera, con `localhost:5433`. El 5432 es el del contenedor: es en el que escucha PostgreSQL dentro.

**3. ¿Por qué no conviene meter PostgreSQL y `cargar_canciones.py` en el mismo contenedor?**

Porque la regla en Docker es **un proceso por contenedor**, y aquí hay tres buenas razones para cumplirla:

- **Ciclos de vida distintos.** La base de datos tiene que estar siempre en marcha; el cargador se ejecuta, termina y se para. En un mismo contenedor, ¿cuándo termina el contenedor?
- **Se actualizan por separado.** Si cambias el código del cargador, reconstruyes su imagen sin tocar la base de datos ni arriesgar sus datos.
- **No reinventas nada.** La imagen oficial `postgres:17-alpine` ya está hecha, probada y mantenida. Meter PostgreSQL en tu propia imagen sería instalarlo y configurarlo tú.

---

## 2 · Volúmenes: retos

### Reto 1 · Un volumen compartido

Crea el volumen, escribe en él desde un contenedor y léelo desde **otro**:

```bash
$ docker volume create notas
notas
$ docker run --rm -v notas:/datos alpine sh -c 'echo hola > /datos/saludo.txt'
$ docker run --rm -v notas:/datos alpine cat /datos/saludo.txt
hola
```

```powershell
> docker volume create notas
> docker run --rm -v notas:/datos alpine sh -c "echo hola > /datos/saludo.txt"
> docker run --rm -v notas:/datos alpine cat /datos/saludo.txt
```

Qué ha pasado:

- `-v notas:/datos` monta el volumen `notas` en la carpeta `/datos` de cada contenedor. Como el origen es un **nombre** y no una ruta, Docker sabe que es un volumen y no un *bind mount*.
- El primer contenedor escribe `saludo.txt` en `/datos`, es decir, **en el volumen**, no en su capa de escritura.
- `--rm` borra cada contenedor al terminar. Aun así, el segundo contenedor, que es otro distinto, encuentra el archivo: el volumen no pertenece a ningún contenedor.
- `sh -c '...'` hace falta en el primero porque `>` es una redirección de la *shell*: sin `sh -c`, la interpretaría la terminal de tu ordenador y no el contenedor.

Bórralo al terminar:

```bash
$ docker volume rm notas
notas
```

### Reto 2 · La contraseña ignorada

Repite el apartado 2.3, pero el segundo contenedor lleva **otra** contraseña:

```bash
$ docker volume create musica-pg
$ docker run -d --name db -e POSTGRES_PASSWORD=master \
    -v musica-pg:/var/lib/postgresql/data postgres:17-alpine
$ docker exec db pg_isready -U postgres
$ docker exec db psql -U postgres -c "CREATE TABLE favoritas (titulo text)"
$ docker exec db psql -U postgres -c "INSERT INTO favoritas VALUES ('Noches de verano')"
$ docker rm -f db
$ docker run -d --name db -e POSTGRES_PASSWORD=otra \
    -v musica-pg:/var/lib/postgresql/data postgres:17-alpine
$ docker exec db pg_isready -U postgres
$ docker exec db psql -U postgres -c "SELECT * FROM favoritas"
      titulo
------------------
 Noches de verano
(1 row)
```

**Sí, `psql` sigue funcionando y la tabla sigue ahí.** Mira los mensajes del contenedor:

```bash
$ docker logs db
...
PostgreSQL Database directory appears to contain a database; Skipping initialization
...
```

La explicación tiene dos partes:

1. **Las variables `POSTGRES_*` solo se usan la primera vez.** Al arrancar, la imagen mira si la carpeta de datos está vacía. Si lo está, crea la base de datos con `POSTGRES_PASSWORD`, `POSTGRES_USER` y `POSTGRES_DB`. Si ya tiene una base de datos (porque el volumen viene de antes), se **salta la inicialización** (*Skipping initialization*) y la variable se ignora. La contraseña válida sigue siendo `master`.
2. **Dentro del contenedor, `psql` no pide contraseña.** `docker exec db psql` se conecta por un canal local del propio contenedor (un *socket*), y la imagen oficial permite esas conexiones sin contraseña. Por eso no notas nada.

Un programa que se conecte **por la red** sí la necesita, y ahí se ve el problema. Puedes comprobarlo con un segundo contenedor en una red común (lo verás en el capítulo 3):

```bash
$ docker network create prueba-red
$ docker network connect prueba-red db
$ docker run --rm --network prueba-red -e PGPASSWORD=otra postgres:17-alpine \
    psql -h db -U postgres -c "SELECT 1"
psql: error: connection to server at "db" (172.18.0.2), port 5432 failed: FATAL:  password authentication failed for user "postgres"
$ docker run --rm --network prueba-red -e PGPASSWORD=master postgres:17-alpine \
    psql -h db -U postgres -c "SELECT * FROM favoritas"
      titulo
------------------
 Noches de verano
(1 row)
```

Con `otra` falla y con `master` funciona. Es exactamente el *password authentication failed* que verás en la práctica final si cambias la contraseña del `.env` después de haber creado el volumen.

Limpia:

```bash
$ docker rm -f db
$ docker network rm prueba-red
$ docker volume rm musica-pg
```

### Reto 3 · Los anónimos

Los volúmenes anónimos se reconocen por el nombre: 64 caracteres hexadecimales (números y letras de la `a` a la `f`).

```bash
$ docker volume ls
DRIVER    VOLUME NAME
local     3f9a1c0e6b...d27e
local     8b02f4a91c...a5f0
```

Para contarlos:

```bash
$ docker volume ls -q | grep -cE '^[0-9a-f]{64}$'
```

```powershell
> (docker volume ls -q | Select-String '^[0-9a-f]{64}$').Count
```

`-q` (*quiet*) muestra solo los nombres, uno por línea; `grep -c` cuenta las líneas que encajan con el patrón. Deberías tener uno por cada `docker run` de PostgreSQL **sin** `-v` que hayas hecho (en el apartado 2.2, dos), salvo que los borraras con `docker rm -v`.

Para ver cuándo se creó uno, copia su nombre:

```bash
$ docker volume inspect 3f9a1c0e6b...d27e
[
    {
        "CreatedAt": "2026-...T18:42:10Z",
        "Driver": "local",
        "Mountpoint": "/var/lib/docker/volumes/3f9a1c0e6b...d27e/_data",
        ...
    }
]
```

*CreatedAt* coincide con la hora de tus pruebas (en hora UTC). Esos volúmenes ya no los usa nadie: guardan los datos de contenedores que borraste. Puedes borrarlos uno a uno con `docker volume rm <nombre>`. Si usas `docker volume prune`, lee antes la advertencia del apartado 2.4: puede borrar datos de otros proyectos.

---

## 3 · Redes: retos

Para los tres retos necesitas la red `musica-red` y la base de datos en ella. Si ya la limpiaste, vuelve a crearlas:

```bash
$ docker network create musica-red
$ docker run -d --name db --network musica-red -e POSTGRES_PASSWORD=master postgres:17-alpine
```

### Reto 1 · Ping por nombre

```bash
$ docker run --rm --network musica-red alpine ping -c 2 db
PING db (172.18.0.2): 56 data bytes
64 bytes from 172.18.0.2: seq=0 ttl=64 time=0.049 ms
64 bytes from 172.18.0.2: seq=1 ttl=64 time=0.200 ms

--- db ping statistics ---
2 packets transmitted, 2 packets received, 0% packet loss
```

El contenedor `alpine` pregunta al **DNS interno** de `musica-red` qué dirección tiene `db`, y recibe la de la base de datos. Compárala:

```bash
$ docker network inspect musica-red
...
        "Containers": {
            "...": {
                "Name": "db",
                "IPv4Address": "172.18.0.2/16",
...
```

Es la misma dirección. El `/16` indica el tamaño de la red, no forma parte de la dirección. El contenedor `alpine` no aparece en el `inspect` porque, con `--rm`, ya terminó y se borró.

Esa es la utilidad del DNS: tu código escribe `db`, y Docker lo traduce a la dirección que tenga el contenedor **en ese momento**, aunque cambie al recrearlo.

### Reto 2 · Un contenedor en dos redes

Crea otra red y arranca en ella un contenedor que se quede esperando (`sleep 300`, cinco minutos), para poder entrar en él:

```bash
$ docker network create otra-red
$ docker run -d --name suelto --network otra-red alpine sleep 300
$ docker exec suelto ping -c 1 -W 2 db
ping: bad address 'db'
```

*bad address*: en `otra-red` no hay ningún contenedor que se llame `db`. Las redes **aíslan**: cada una tiene su propio DNS y solo conoce a sus contenedores.

Conéctalo también a `musica-red`, sin pararlo, y repite:

```bash
$ docker network connect musica-red suelto
$ docker exec suelto ping -c 1 db
PING db (172.18.0.2): 56 data bytes
64 bytes from 172.18.0.2: seq=0 ttl=64 time=0.054 ms
```

Ahora sí. Mira sus redes:

```bash
$ docker inspect suelto --format '{{range $red, $datos := .NetworkSettings.Networks}}{{$red}} {{$datos.IPAddress}}{{"\n"}}{{end}}'
otra-red 192.168.0.2
musica-red 172.18.0.3
```

Un contenedor puede estar en **varias redes a la vez**, con una dirección en cada una, como un ordenador con dos tarjetas de red. Así se construyen arquitecturas en las que, por ejemplo, una API ve a la base de datos y a la web, pero la web no ve a la base de datos.

Limpia:

```bash
$ docker rm -f suelto
$ docker network rm otra-red
```

### Reto 3 · Publicar la base de datos

Recrea `db` en la misma red y **con** el puerto publicado:

```bash
$ docker rm -f -v db
$ docker run -d --name db --network musica-red -p 5433:5432 \
    -e POSTGRES_PASSWORD=master postgres:17-alpine
```

```powershell
> docker rm -f -v db
> docker run -d --name db --network musica-red -p 5433:5432 `
    -e POSTGRES_PASSWORD=master postgres:17-alpine
```

Conéctate desde tu ordenador con DBeaver o con la extensión de PostgreSQL de VS Code, creando una conexión nueva con estos datos:

| Campo | Valor |
|---|---|
| Host | `localhost` |
| Puerto | `5433` |
| Usuario | `postgres` |
| Contraseña | `master` |
| Base de datos | `postgres` |

**¿Por qué 5433 desde tu ordenador y 5432 desde Adminer?** Porque son dos caminos distintos hasta el mismo PostgreSQL:

- **Tu ordenador no está en la red `musica-red`.** Solo puede entrar por la "puerta" que has publicado con `-p`: el 5433 de tu ordenador, que Docker reenvía al 5432 del contenedor.
- **Adminer sí está en `musica-red`.** Habla directamente con el contenedor, por su nombre (`db`) y por el puerto en el que escucha PostgreSQL de verdad, el 5432. No pasa por la puerta publicada.

```text
Tu ordenador ── localhost:5433 ──▶ [-p 5433:5432] ──▶ db:5432
Adminer ─────────── db:5432 ─────────────────────────▶ db:5432   (red musica-red)
```

Se usa el 5433, y no el 5432, para no chocar con un PostgreSQL que puedas tener instalado en tu ordenador, que ocuparía el 5432.

Limpia lo del capítulo:

```bash
$ docker rm -f -v db
$ docker rm -f adminer
$ docker network rm musica-red
```

---

## 4 · Docker Compose: retos

Estos retos parten del `compose.yaml` del apartado 4.4 (solo `db` y `adminer`) en marcha, en `~/proyectos/master/musica-streaming`.

### Reto 1 · Cambia el puerto de Adminer

Cambia en `compose.yaml` la línea de Adminer:

```yaml
    ports:
      - "8082:8080"
```

Y vuelve a levantar:

```bash
$ docker compose up -d
 ✔ Container musica-streaming-db-1       Running
 ✔ Container musica-streaming-adminer-1  Recreated
```

Compose compara lo que hay en marcha con lo que dice el archivo:

- `db` no ha cambiado: sigue **Running**, sin tocarlo. Tu base de datos no se ha reiniciado.
- `adminer` ha cambiado (sus puertos): lo **recrea**. Borra el contenedor viejo y crea uno nuevo con el puerto 8082. Ahora está en <http://localhost:8082>, y el 8081 ya no responde.

Por eso puedes editar `compose.yaml` y repetir `docker compose up -d` sin miedo: solo toca lo que cambia. Recrear Adminer no pierde nada, porque no guarda datos.

Déjalo como estaba (`"8081:8080"`) y vuelve a hacer `docker compose up -d`.

> Si haces este reto con el `compose.yaml` de la práctica final, verás además que el cargador se vuelve a ejecutar. Es normal: `up -d` arranca todos los servicios que estén parados, y el cargador estaba parado porque había terminado.

### Reto 2 · Busca tu contraseña

```bash
$ docker compose config
name: musica-streaming
services:
  adminer:
    ...
  db:
    environment:
      POSTGRES_DB: streaming
      POSTGRES_PASSWORD: tu-contraseña
      POSTGRES_USER: musica
    ...
```

`docker compose config` muestra el archivo **tal como lo entiende Compose**: con el `env_file` ya leído y las variables `${...}` ya sustituidas. Tu contraseña aparece en claro.

**¿Por qué no debe ir `.env` a Git?** Porque todo lo que guardas en un repositorio se queda en su historial **para siempre**, aunque luego borres el archivo, y cualquiera con acceso al repositorio (o todo el mundo, si es público) podría leer la contraseña. Por eso:

- la contraseña vive solo en `.env`, que está en el `.gitignore`;
- `compose.yaml` no la contiene: solo dice `env_file: .env` o `${POSTGRES_PASSWORD}`, y sí va a Git;
- `.env.ejemplo` dice **qué** variables hacen falta, con un valor de ejemplo, y también va a Git.

Por la misma razón, no pegues la salida de `docker compose config` en un foro ni en un chat.

### Reto 3 · Los datos sobreviven a `down`

```bash
$ docker compose exec db psql -U musica -d streaming -c "CREATE TABLE prueba (x int)"
CREATE TABLE
$ docker compose down
 ✔ Container musica-streaming-adminer-1  Removed
 ✔ Container musica-streaming-db-1       Removed
 ✔ Network musica-streaming_default      Removed
$ docker compose up -d
$ docker compose exec db psql -U musica -d streaming -c "\dt"
         List of relations
 Schema |  Name  | Type  | Owner
--------+--------+-------+--------
 public | prueba | table | musica
(1 row)
$ docker compose exec db psql -U musica -d streaming -c "DROP TABLE prueba"
DROP TABLE
```

`down` borró los contenedores y la red, pero en su salida **no aparece el volumen**: `musica-streaming_datos-pg` sigue ahí (compruébalo con `docker volume ls`). El nuevo contenedor de `db` monta el mismo volumen y encuentra la tabla. Solo `docker compose down -v` borraría el volumen, y con él los datos.

> En Windows con PowerShell, si `"\dt"` da problemas, entra en `psql` con `docker compose exec db psql -U musica -d streaming` y escribe `\dt` dentro.

---

## 5 · Práctica final, paso a paso

Todo se hace en la carpeta del proyecto:

```bash
$ cd ~/proyectos/master/musica-streaming
```

Antes de empezar, tienes que tener el `.env` con tu contraseña (apartado 4.4) y el `compose.yaml` con `db` y `adminer`.

### 5.1 · La imagen del cargador

Crea un archivo llamado exactamente `Dockerfile` (con D mayúscula y sin extensión) en la carpeta del proyecto:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

# Primero las dependencias: esta capa se reutiliza mientras requirements.txt no cambie
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Después el código. Los datos NO se copian: se montan desde compose.yaml
COPY cargar_canciones.py .

CMD ["python", "cargar_canciones.py"]
```

Línea a línea:

| Línea | Qué hace | Por qué así |
|---|---|---|
| `FROM python:3.13-slim` | Parte de una imagen con Python 3.13 ya instalado | `slim` es la versión reducida: pesa mucho menos que `python:3.13` y trae lo necesario |
| `WORKDIR /app` | Crea la carpeta `/app` y trabaja dentro | Las rutas relativas de las líneas siguientes (el `.`) se refieren a `/app` |
| `COPY requirements.txt .` | Copia solo la lista de dependencias | Ver la explicación de la caché, justo debajo |
| `RUN pip install --no-cache-dir -r requirements.txt` | Instala `psycopg` dentro de la imagen | `--no-cache-dir` evita guardar en la imagen los archivos descargados por `pip`, que no sirven para nada después |
| `COPY cargar_canciones.py .` | Copia el código | Solo el código: los datos se montan al ejecutar |
| `CMD ["python", "cargar_canciones.py"]` | La orden que se ejecuta al arrancar el contenedor | Forma de lista (*exec*): Python recibe directamente las señales de Docker, como la de parar |

**Por qué las dependencias van antes que el código.** Docker construye la imagen por capas, una por instrucción, y guarda cada capa en caché. Al reconstruir, reutiliza todas las capas hasta la primera que cambia. Si cambias `cargar_canciones.py`:

- con este orden, se reutilizan `FROM`, `WORKDIR`, `COPY requirements.txt` y `RUN pip install`, y solo se repite el último `COPY`: la reconstrucción tarda un segundo;
- si copiaras todo con `COPY . .` antes del `pip install`, cualquier cambio en el código obligaría a reinstalar las dependencias cada vez.

**Por qué los datos no van en la imagen.** La imagen es el **programa**; los datos son la **entrada**. Si los metieras en la imagen, cada vez que cambiaran los CSV tendrías que reconstruirla, y la imagen pesaría más. Montándolos al ejecutar (con el *bind mount* del apartado 5.2), la misma imagen sirve para cualquier versión de los datos.

Ahora el `.dockerignore`, en la misma carpeta, con el punto delante:

```text
.env
.git/
.venv/
__pycache__/
datos/
```

El `.dockerignore` decide qué **no** se envía a Docker al construir. Cuando ejecutas una construcción, Docker recibe la carpeta del proyecto entera (el **contexto de construcción**, el `.` de `build: .`), salvo lo que excluya este archivo:

- `.env`: tiene tu contraseña. Aunque este `Dockerfile` no lo copia, si algún día alguien escribe `COPY . .`, la contraseña acabaría dentro de la imagen, y cualquiera que tenga la imagen podría leerla.
- `datos/`: no se usa al construir. Excluirlo hace la construcción más rápida.
- `.git/`, `.venv/` y `__pycache__/`: el historial de Git, el entorno virtual de tu ordenador y la caché de Python no pintan nada en la imagen. El `.venv` además es de **tu** sistema operativo y no funcionaría dentro del contenedor.

### 5.2 · El cargador como servicio

Añade el servicio `cargador` a `compose.yaml`, al mismo nivel que `db` y `adminer` (dos espacios de sangría delante de `cargador:`), y **antes** del bloque `volumes:` final:

```yaml
  cargador:
    build: .
    environment:
      PGHOST: db
      PGPORT: 5432
      PGUSER: ${POSTGRES_USER}
      PGPASSWORD: ${POSTGRES_PASSWORD}
      PGDATABASE: ${POSTGRES_DB}
    volumes:
      - ./datos:/app/datos:ro
    depends_on:
      - db
```

Clave a clave:

- **`build: .`** En vez de descargar una imagen (`image:`), Compose la **construye** con el `Dockerfile` de la carpeta `.` (la del `compose.yaml`). Es el equivalente a `docker build` seguido del `docker run`. La imagen se llamará `musica-streaming-cargador`.
- **`PGHOST: db`** El cargador está en la red del proyecto, que Compose crea sola. Ahí, la base de datos se llama como su **servicio**: `db`. Con `localhost`, el cargador se buscaría a sí mismo.
- **`PGPORT: 5432`** El puerto **interno**, en el que escucha PostgreSQL dentro de la red. El 5433 es solo la puerta para tu ordenador.
- **`PGUSER: ${POSTGRES_USER}`** y las dos siguientes. `cargar_canciones.py` usa `psycopg`, que lee las variables estándar del cliente de PostgreSQL: `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD` y `PGDATABASE`. La imagen de `postgres`, en cambio, usa `POSTGRES_USER`, `POSTGRES_PASSWORD` y `POSTGRES_DB`. Son **nombres distintos para los mismos valores**, así que hay que traducirlos. `${POSTGRES_USER}` lo sustituye **Compose**, al leer el archivo, con el valor del `.env`. Por eso la contraseña no queda escrita en `compose.yaml`.
- **`./datos:/app/datos:ro`** Un *bind mount*: tu carpeta `datos` aparece dentro del contenedor en `/app/datos`, justo donde la busca `cargar_canciones.py` (en la carpeta `datos` junto al script). `:ro` (*read only*) la monta en solo lectura: el cargador solo necesita leer, y así no puede estropear tus CSV por error. En Compose las rutas relativas se refieren a la carpeta del `compose.yaml`: no hace falta `$(pwd)`.
- **`depends_on: - db`** Compose arranca `db` antes que el cargador. Ya verás que esto no basta.

> **¿Por qué no `env_file: .env` también en el cargador?** Le pasaría `POSTGRES_USER`, `POSTGRES_PASSWORD` y `POSTGRES_DB`, pero `psycopg` no las lee: busca las `PG*`. Se conectaría con los valores por defecto y fallaría.

### 5.3 · El problema de arranque

```bash
$ docker compose down -v
$ docker compose up -d --build
```

- `down -v` borra el volumen: así PostgreSQL tiene que crear la base de datos desde cero, que es lo más lento. Aún no tienes datos que perder.
- `--build` construye la imagen del cargador antes de arrancar. Sin él, Compose solo la construye si no existe; si ya existe, usa la vieja aunque hayas cambiado el código.

```bash
$ docker compose ps -a
NAME                          SERVICE    STATUS
musica-streaming-adminer-1    adminer    Up 8 seconds
musica-streaming-cargador-1   cargador   Exited (1) 8 seconds ago
musica-streaming-db-1         db         Up 8 seconds
$ docker compose logs cargador
cargador-1  | Conectando con PostgreSQL en db:5432...
cargador-1  | ERROR: no puedo conectar con la base de datos en db:5432.
cargador-1  | connection failed: connection to server at "172.31.0.2", port 5432 failed: Connection refused
cargador-1  | 	Is the server running on that host and accepting TCP/IP connections?
```

`-a` hace falta para ver también los contenedores **parados**, como el cargador.

**Qué ha pasado.** Fíjate en que el cargador **sí encontró** la base de datos: tradujo `db` a su dirección (`172.31.0.2`). El problema es que en ese momento PostgreSQL aún no escuchaba (*Connection refused*: la dirección existe, pero nadie atiende en ese puerto).

`depends_on` solo garantiza el **orden de arranque de los contenedores**: arranca `db` y, en cuanto el contenedor está en marcha, arranca el cargador. Pero que el contenedor esté en marcha no significa que PostgreSQL esté **listo**: la primera vez tarda unos segundos en crear la base de datos. El cargador llega antes, falla y termina con código 1.

Si a ti te funcionó, tu ordenador ganó la carrera. Es un error intermitente, el peor tipo: hoy funciona y mañana, en otro ordenador, no.

### 5.4 · Esperar a que la base de datos esté sana

**Paso 1: un `healthcheck` en `db`.** Añádelo dentro del servicio `db`, al mismo nivel que `image` o `ports`:

```yaml
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 5s
      timeout: 3s
      retries: 10
```

| Clave | Qué significa |
|---|---|
| `test` | La orden que Docker ejecuta **dentro** del contenedor para saber si está sano. Si termina con código 0, está sano |
| `CMD-SHELL` | Ejecuta la orden con una *shell* (`sh`), que es la que sustituye `$POSTGRES_USER` por su valor |
| `pg_isready -U ... -d ...` | Pregunta a PostgreSQL si acepta conexiones para ese usuario y esa base de datos |
| `interval: 5s` | Lo comprueba cada 5 segundos |
| `timeout: 3s` | Si la orden tarda más de 3 segundos, cuenta como fallo |
| `retries: 10` | Tras 10 fallos seguidos, el contenedor pasa a *unhealthy* |

**El doble `$$`.** En `compose.yaml`, `${...}` lo sustituye Compose al leer el archivo. Aquí no queremos eso: queremos que llegue el texto `$POSTGRES_USER` tal cual al contenedor, y que lo sustituya la *shell* de dentro, que tiene esa variable gracias a `env_file`. `$$` es la forma de escribir un `$` literal en Compose. Con un solo `$` también funcionaría en este caso, pero `$$` deja claro quién sustituye qué, y evita sorpresas si una variable no existe en tu `.env`.

**Paso 2: el cargador espera a que `db` esté sana.** Cambia su `depends_on` por la forma larga:

```yaml
    depends_on:
      db:
        condition: service_healthy
```

Ahora Compose no arranca el cargador hasta que el `healthcheck` de `db` dé su primer resultado correcto.

Vuelve a empezar de cero:

```bash
$ docker compose down -v
$ docker compose up -d
 ✔ Network musica-streaming_default        Created
 ✔ Volume musica-streaming_datos-pg        Created
 ✔ Container musica-streaming-db-1         Healthy
 ✔ Container musica-streaming-adminer-1    Started
 ✔ Container musica-streaming-cargador-1   Started
$ docker compose ps -a
NAME                          SERVICE    STATUS
musica-streaming-adminer-1    adminer    Up 36 seconds
musica-streaming-cargador-1   cargador   Exited (0) 30 seconds ago
musica-streaming-db-1         db         Up 36 seconds (healthy)
$ docker compose logs cargador
cargador-1  | Conectando con PostgreSQL en db:5432...
cargador-1  | Nuevas: 400 artistas, 882 álbumes y 5229 canciones (18 canciones descartadas por datos imposibles).
cargador-1  | En la base de datos: 400 artistas, 882 álbumes y 5229 canciones.
```

Mientras se levanta verás `db` en *Waiting* y luego *Healthy*: Compose está esperando. Después arranca el cargador, que esta vez encuentra PostgreSQL listo.

**Las 18 canciones descartadas.** `canciones.csv` tiene 5255 filas, y no todas son válidas (son datos simulados con errores a propósito, como los reales):

- 12 tienen una duración de 0 segundos o negativa;
- 6 tienen un género que no existe en el catálogo (`desconocido`, `n/a` o `Pop ` con un espacio al final);
- 8 repiten el `id` de otra canción. Esas no cuentan como descartadas: las descarta la base de datos con `ON CONFLICT (id) DO NOTHING`, que se queda con la primera.

5255 − 18 − 8 = **5229**.

`Exited (0)` significa que el cargador terminó **bien** (código 0). No es un servicio que se quede en marcha, como `db` o `adminer`, sino un trabajo que hace su tarea y acaba.

Para volver a ejecutarlo:

```bash
$ docker compose run --rm cargador
Conectando con PostgreSQL en db:5432...
Nuevas: 0 artistas, 0 álbumes y 0 canciones (18 canciones descartadas por datos imposibles).
En la base de datos: 400 artistas, 882 álbumes y 5229 canciones.
```

`run` crea un contenedor nuevo del servicio, y `--rm` lo borra al terminar. **Nuevas: 0** porque todo estaba ya cargado: el script es **idempotente**, es decir, ejecutarlo varias veces deja el mismo resultado que ejecutarlo una. Lo consigue con `CREATE TABLE IF NOT EXISTS` (no crea las tablas si ya existen) y `ON CONFLICT (id) DO NOTHING` (no inserta lo que ya está). Por eso tampoco duplica nada cada vez que haces `docker compose up -d`, que también vuelve a ejecutar el cargador.

### El `compose.yaml` completo

Así queda el archivo al final de la práctica (es el mismo que [`compose.yaml`](compose.yaml), con comentarios):

```yaml
services:
  db:
    image: postgres:17-alpine
    env_file: .env                      # POSTGRES_USER, POSTGRES_PASSWORD y POSTGRES_DB
    ports:
      - "5433:5432"                     # para conectarte desde tu ordenador
    volumes:
      - datos-pg:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 5s
      timeout: 3s
      retries: 10

  adminer:
    image: adminer:5.4.1
    ports:
      - "8081:8080"
    depends_on:
      - db

  cargador:
    build: .
    environment:
      PGHOST: db                        # el nombre del servicio, no localhost
      PGPORT: 5432                      # el puerto de dentro de la red, no el publicado
      PGUSER: ${POSTGRES_USER}
      PGPASSWORD: ${POSTGRES_PASSWORD}
      PGDATABASE: ${POSTGRES_DB}
    volumes:
      - ./datos:/app/datos:ro
    depends_on:
      db:
        condition: service_healthy

volumes:
  datos-pg:
```

Lo que **no** hace falta escribir:

- **La red.** Compose crea `musica-streaming_default` y conecta a ella los tres servicios, con DNS por nombre de servicio. Solo se declaran redes cuando quieres algo distinto, como separar servicios en varias redes.
- **`container_name`.** Compose pone los nombres (`musica-streaming-db-1`), y tú usas siempre el nombre del servicio: `docker compose logs db`, `docker compose exec db ...`.

Y lo que **sí** hay que declarar es el volumen con nombre, en el bloque `volumes:` del final. Compose le añade el nombre del proyecto delante: `musica-streaming_datos-pg`.

En resumen, los tres servicios hacen cosas muy distintas:

| Servicio | Qué es | Cuánto vive | Datos |
|---|---|---|---|
| `db` | La base de datos | Siempre en marcha | En el volumen `datos-pg` |
| `adminer` | Una web para consultar la base de datos | Siempre en marcha | Ninguno: solo muestra lo que hay en `db` |
| `cargador` | Tu programa de carga | Se ejecuta y termina | Lee `./datos`, escribe en `db` |

### 5.5 · Explora el catálogo

En Adminer (<http://localhost:8081>), con *Sistema* PostgreSQL, *Servidor* `db`, *Usuario* `musica`, tu contraseña y *Base de datos* `streaming`, abre **Orden SQL** y ejecuta:

```sql
SELECT genero, count(*) AS canciones
FROM canciones
GROUP BY genero
ORDER BY canciones DESC;
```

```text
   genero    | canciones
-------------+-----------
 pop         |       944
 reggaeton   |       605
 rock        |       565
 indie       |       515
 hiphop      |       477
 rnb         |       380
 electronica |       374
 flamenco    |       372
 metal       |       348
 folk        |       309
 clasica     |       202
 jazz        |       138
(12 rows)
```

Doce géneros, ninguno raro: los `desconocido`, `n/a` y `Pop ` se quedaron fuera al cargar. Desde la terminal:

```bash
$ docker compose exec db psql -U musica -d streaming -c "SELECT count(*) FROM canciones"
 count
-------
  5229
(1 row)
```

**De dónde salen `musica` y `streaming`.** Son los valores de `POSTGRES_USER` y `POSTGRES_DB` en tu `.env`. La imagen de PostgreSQL los usó al crear el volumen: creó el usuario `musica` y una base de datos vacía llamada `streaming`. En `psql`, `-U` es el usuario y `-d` la base de datos. Sin `-d`, `psql` intentaría conectarse a una base de datos con el nombre del usuario (`musica`), que no existe.

### 5.6 · El proyecto en Git

Crea el `.gitignore`, con el punto delante:

```gitignore
.env
.venv/
__pycache__/
*.sql
```

- `.env`: tu contraseña.
- `.venv/` y `__pycache__/`: se regeneran solos y dependen de tu ordenador.
- `*.sql`: las copias de seguridad de la base de datos (reto extra 1). Son **datos**, no código: pueden ser grandes o contener información personal.

```bash
$ git init
$ git status
No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.dockerignore
	.env.ejemplo
	.gitignore
	Dockerfile
	cargar_canciones.py
	compose.yaml
	comprobar_compose.py
	datos/
	requirements.txt
```

Comprueba **antes** del `git add` que `.env` no aparece y que sí aparecen `.env.ejemplo`, `compose.yaml`, `Dockerfile`, `.dockerignore` y `.gitignore`. Si `.env` aparece, revisa que el archivo se llame exactamente `.gitignore` (VS Code a veces añade `.txt` si lo creas desde fuera).

```bash
$ git add .
$ git commit -m "Crea la infraestructura con Docker Compose"
```

Para comprobar que Git ignora el `.env` por la razón correcta:

```bash
$ git check-ignore -v .env
.gitignore:1:.env	.env
```

Te dice qué línea de qué archivo lo ignora. Si no sale nada, `.env` **no** está ignorado.

Si lo subes a GitHub, hazlo **privado**:

```bash
$ gh repo create musica-streaming --private --source . --push
```

### 5.7 · Comprueba la práctica

```bash
$ python3 comprobar_compose.py
```

```text
El Dockerfile del cargador
  [OK] Hay un Dockerfile que parte de python:3.13-slim
  [OK] Instala las dependencias antes de copiar el código
  [OK] El .dockerignore deja fuera los datos y el .env

El compose.yaml
  [OK] Existe compose.yaml y docker compose config lo da por válido
  [OK] Declara los servicios db, adminer y cargador
  [OK] db usa postgres:17 y guarda sus datos en un volumen con nombre
  [OK] db tiene un healthcheck
  [OK] adminer publica su puerto 8080
  [OK] cargador se construye con tu Dockerfile y se conecta a db por la red interna
  [OK] cargador espera a que db esté sana
  [OK] cargador monta la carpeta datos en /app/datos en solo lectura
  [OK] La contraseña viene del .env: no está escrita en compose.yaml ni es la del ejemplo

Git
  [OK] musica-streaming es un repositorio con al menos un commit
  [OK] El .env está ignorado y el resto de archivos del proyecto, guardados

En marcha
  [OK] db está en marcha y sana
  [OK] Adminer responde en el navegador
  [OK] El cargador terminó sin errores
  [OK] La base de datos tiene 400 artistas, 882 álbumes y 5229 canciones
  [  ] Los datos han sobrevivido a borrar y crear de nuevo el contenedor de db
         Pista: haz docker compose down (sin -v) y docker compose up -d: las canciones deben seguir ahí

18 de 19 comprobaciones correctas.
```

La última no puede pasar todavía: comprueba que el contenedor de `db` se ha **recreado** sin perder los datos, y aún no lo has hecho. Hazlo:

```bash
$ docker compose down
$ docker compose up -d
$ python3 comprobar_compose.py
...
  [OK] Los datos han sobrevivido a borrar y crear de nuevo el contenedor de db

19 de 19 comprobaciones correctas.
La infraestructura de la plataforma está lista.
```

Tras el `up -d`, el cargador vuelve a ejecutarse y dice *Nuevas: 0... En la base de datos: 400 artistas, 882 álbumes y 5229 canciones*: el contenedor de `db` es nuevo, pero los datos estaban en el volumen.

---

## 6 · Práctica final: retos extra

### Reto 1 · Copia de seguridad

```bash
$ docker compose exec db pg_dump -U musica -d streaming -f /tmp/copia.sql
$ docker compose cp db:/tmp/copia.sql .
 musica-streaming-db-1 Copied musica-streaming-db-1:/tmp/copia.sql to .
```

1. `pg_dump` escribe la base de datos entera como **órdenes SQL** (`CREATE TABLE`, `COPY` con los datos...) en un archivo **dentro del contenedor**, en `/tmp/copia.sql`.
2. `docker compose cp` copia ese archivo del contenedor a tu carpeta (el `.`). Funciona como `cp`: origen y destino, con `servicio:ruta` para el lado del contenedor.

Ábrelo en VS Code: verás las tres tablas y sus filas. Para restaurarlo en una base de datos vacía, bastaría con ejecutarlo con `psql`.

> **¿Por qué no `pg_dump ... > copia.sql`?** Funcionaría en bash, pero en PowerShell 5 la redirección `>` guarda el archivo en UTF-16, y `psql` no sabría leerlo. Con `-f` y `cp` sale igual en todos los sistemas.

**¿Por qué el `.gitignore` deja fuera los `.sql`?** Porque una copia de seguridad son **datos**, no código:

- puede pesar mucho (aquí son unos 280 KB, pero en una base de datos real, gigas), y Git guarda cada versión para siempre;
- puede contener información personal o privada (usuarios, correos...);
- se puede regenerar en cualquier momento con `pg_dump`.

Compruébalo: `git status` no muestra `copia.sql`. El comprobador sí la detecta:

```text
  [++] Reto extra: tienes una copia de seguridad (copia.sql)
```

### Reto 2 · Adminer solo cuando haga falta

```yaml
  adminer:
    image: adminer:5.4.1
    profiles: ["herramientas"]
    ports:
      - "8081:8080"
    depends_on:
      - db
```

Un **perfil** marca un servicio como opcional: solo arranca si activas su perfil. Los servicios sin `profiles` arrancan siempre.

Ojo: si Adminer ya está en marcha, añadir el perfil **no lo para**. Para ver el efecto, para todo (con el perfil activado, para que `down` también se lleve a Adminer) y vuelve a levantar:

```bash
$ docker compose --profile herramientas down
$ docker compose up -d
$ docker compose ps
SERVICE   STATUS
db        Up 9 seconds (healthy)
```

Solo `db` (y el cargador, que se ejecuta y termina). Para usar Adminer:

```bash
$ docker compose --profile herramientas up -d
$ docker compose ps
SERVICE   STATUS
adminer   Up 10 seconds
db        Up 10 seconds (healthy)
```

> Con un `docker compose down` **sin** `--profile herramientas`, Adminer se queda en marcha, y la red no se puede borrar porque Adminer la sigue usando (*Resource is still in use*). Cuando uses perfiles, añade `--profile herramientas` también al `down`.

Sirve para no tener en marcha herramientas que solo usas a veces. En proyectos reales se usa igual para herramientas de depuración, *tests* o servicios de prueba. El comprobador lo reconoce:

```text
  [++] Reto extra: Adminer solo arranca con el perfil herramientas
```

### Reto 3 · Reinicio automático

```yaml
  db:
    image: postgres:17-alpine
    restart: unless-stopped
    ...
```

Aplica el cambio con `docker compose up -d` (recrea `db`, sin perder datos) y reinicia Docker Desktop (menú de la ballena → *Restart*).

Al volver, **solo `db` está en marcha**:

- **`db`** vuelve sola: `unless-stopped` le dice a Docker que la arranque siempre, también cuando se reinicia Docker, **salvo** que la hayas parado tú a mano con `docker compose stop`.
- **`adminer`** no vuelve: no tiene política de reinicio, y la de por defecto es `no` (no reiniciar nunca). Si quieres que vuelva, añádele también `restart: unless-stopped`.
- **`cargador`** no vuelve, y no debe: ya terminó su trabajo. A un trabajo que se ejecuta una vez **no** se le pone `restart: unless-stopped`, porque Docker lo relanzaría cada vez que terminara, sin parar.

| Política | Cuándo reinicia |
|---|---|
| `no` (por defecto) | Nunca |
| `on-failure` | Solo si termina con error (código distinto de 0) |
| `always` | Siempre, incluso si lo paraste tú, al reiniciar Docker |
| `unless-stopped` | Siempre, salvo si lo paraste tú |

### Reto 4 · Mira por dentro

```bash
$ docker network inspect musica-streaming_default
```

Busca el bloque `"Containers"`. Para verlo más corto:

```bash
$ docker network inspect musica-streaming_default --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{"\n"}}{{end}}'
musica-streaming-db-1 172.31.0.2/16
musica-streaming-adminer-1 172.31.0.3/16
```

```powershell
> docker network inspect musica-streaming_default --format "{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}"
```

**El cargador no aparece.** Un contenedor parado no tiene conexión de red: al terminar, Docker lo desconecta y libera su dirección. Si lo lanzas con `docker compose run --rm cargador` y repites el `inspect` mientras se ejecuta, lo verás durante unos segundos.

Esto explica también por qué, en el código, nunca se escriben direcciones IP: cambian cada vez que se crea un contenedor. Lo estable es el **nombre del servicio**.

---

## 7 · Si algo no funciona

| Síntoma | Causa | Solución |
|---|---|---|
| El cargador dice *Connection refused* | Llegó antes de que PostgreSQL estuviera listo | `healthcheck` en `db` y `condition: service_healthy` en el cargador (apartado 5.4) |
| *password authentication failed* | Cambiaste la contraseña del `.env` después de crear el volumen: PostgreSQL sigue con la primera | Vuelve a poner la contraseña anterior, o borra los datos con `docker compose down -v` y levanta de nuevo |
| *could not translate host name* | `PGHOST` tiene un nombre que no es el del servicio | `PGHOST: db` |
| *Connection refused* con `localhost` | `PGHOST: localhost`: el cargador se busca a sí mismo | `PGHOST: db` |
| `invalid interpolation format` | Un `$` que Compose no entiende | En el `healthcheck`, `$$` |
| *The "POSTGRES_USER" variable is not set* y *env file .../.env not found* | No hay `.env` en la carpeta del `compose.yaml`, o tiene otro nombre (por ejemplo, `.env.txt`) | `cp .env.ejemplo .env` y revisa con `docker compose config` |
| *No such file or directory: '/app/datos/artistas.csv'* | Falta el *bind mount* de `datos` o la ruta está mal | `./datos:/app/datos:ro` |
| Cambias `cargar_canciones.py` y no cambia nada | La imagen tiene una **copia** del código | `docker compose up -d --build` |
| `yaml: line N: did not find expected key` | Sangría incorrecta o tabuladores | Dos espacios por nivel; `cargador:` al mismo nivel que `db:` |
| *Bind for 0.0.0.0:8081 failed: port is already allocated* | Otro programa usa ese puerto | Cambia el de fuera: `"8082:8080"` |
| `.env` aparece en `git status` | No está en el `.gitignore`, o el archivo se llama distinto | `git check-ignore -v .env` y revisa el nombre exacto: `.gitignore` |

Cuando dudes de qué está pasando, estos cuatro comandos te dan casi siempre la respuesta:

```bash
$ docker compose ps -a          # qué servicios hay y en qué estado (también los parados)
$ docker compose logs cargador  # qué ha dicho el servicio que falla
$ docker compose config         # cómo entiende Compose tu archivo, con las variables sustituidas
$ docker volume ls              # si el volumen sigue ahí
```
