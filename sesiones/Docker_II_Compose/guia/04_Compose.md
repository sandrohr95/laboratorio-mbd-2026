# 4 · Docker Compose: toda la aplicación en un archivo

Anterior: [3 · Redes](03_Redes.md) · [Índice](../GUIA.md) · Siguiente: [5 · Práctica final](05_Practica_final.md)

Ya sabes guardar los datos en un volumen y conectar contenedores en una red. Ahora vas a describir todo eso en un archivo, para levantarlo y pararlo con un solo comando.

---

## 4.1 El problema

Para tener la base de datos y Adminer en marcha, en los capítulos anteriores has escrito todo esto:

```bash
$ docker network create musica-red
$ docker volume create musica-pg
$ docker run -d --name db --network musica-red -e POSTGRES_PASSWORD=master \
    -v musica-pg:/var/lib/postgresql/data postgres:17-alpine
$ docker run -d --name adminer --network musica-red -p 8081:8080 adminer:5.4.1
```

Y para pararlo, otros tres comandos. Ahora imagina una aplicación con cinco servicios, cada uno con sus variables, puertos y volúmenes, y un compañero que tiene que levantarla en su ordenador. Hace falta una forma de **describir** la aplicación, guardarla junto al código y levantarla siempre igual.

---

## 4.2 Qué es Docker Compose

**Docker Compose** lee un archivo, `compose.yaml`, que describe los **servicios** de una aplicación (cada uno, un contenedor), sus volúmenes y su configuración. Con `docker compose up` crea todo lo necesario, en orden; con `docker compose down`, lo quita.

- Viene incluido en Docker Desktop. Se escribe **`docker compose`**, con espacio. La versión antigua, `docker-compose` con guion, ya no se usa.
- Cada carpeta con un `compose.yaml` es un **proyecto**, que se llama como la carpeta: el tuyo será `musica-streaming`.
- Compose crea automáticamente **una red para el proyecto**, con su DNS: cada servicio se puede alcanzar **por el nombre del servicio**. No tienes que crear la red tú.
- Los comandos de Compose se ejecutan **en la carpeta del `compose.yaml`**.

> También verás archivos llamados `docker-compose.yml`. Es el nombre antiguo; Compose los sigue leyendo, pero el recomendado hoy es `compose.yaml`.

---

## 4.3 Lo esencial de YAML

`compose.yaml` está escrito en **YAML**, un formato de texto para datos, como JSON pero pensado para leerlo y escribirlo a mano:

```yaml
clave: valor                 # un par clave: valor (después de los dos puntos, un espacio)
servicio:                    # un bloque: lo que va dentro, sangrado
  imagen: postgres
  puertos:                   # una lista: cada elemento empieza por "- "
    - "5433:5432"            # entre comillas, porque lleva dos puntos
```

Las tres reglas que más errores evitan:

1. La **sangría** marca qué va dentro de qué. Usa siempre **espacios** (dos por nivel), **nunca tabuladores**. VS Code lo hace solo en archivos `.yaml`.
2. Después de `clave:` va **un espacio**.
3. Pon entre comillas los valores con dos puntos, como los puertos.

---

## 4.4 Tu primer `compose.yaml`

Trabaja en la carpeta del proyecto:

```bash
$ cd ~/proyectos/master/musica-streaming
```

**Primero, la contraseña.** Copia `.env.ejemplo` como `.env` y **cambia la contraseña ahora**, antes de arrancar nada. Recuerda: PostgreSQL solo la lee la primera vez que crea su volumen.

```bash
$ cp .env.ejemplo .env
```

```powershell
> cp .env.ejemplo .env
```

Abre `.env` en VS Code y cambia `cambia-esta-clave` por una contraseña tuya. Las otras dos variables déjalas como están: el usuario será `musica` y la base de datos, `streaming`.

Ahora crea en la misma carpeta el archivo `compose.yaml` con este contenido:

```yaml
services:
  db:
    image: postgres:17-alpine
    env_file: .env
    ports:
      - "5433:5432"
    volumes:
      - datos-pg:/var/lib/postgresql/data

  adminer:
    image: adminer:5.4.1
    ports:
      - "8081:8080"
    depends_on:
      - db

volumes:
  datos-pg:
```

![Anatomía de compose.yaml](../img/anatomia-compose.svg)

| Clave | Qué hace | Equivale en `docker run` a |
|---|---|---|
| `services:` | Lista de servicios. El nombre de cada uno (`db`, `adminer`) es también su **nombre en la red** | `--name` y el DNS de una red propia |
| `image:` | La imagen de la que se crea el contenedor | El último argumento |
| `env_file: .env` | Pasa al contenedor todas las variables del archivo `.env` | Un `-e` por variable |
| `ports:` | Puertos publicados, `"fuera:dentro"` | `-p` |
| `volumes:` (en un servicio) | Volúmenes y *bind mounts*, `origen:destino` | `-v` |
| `depends_on:` | Arranca antes los servicios de la lista | Ordenar tú los `docker run` |
| `volumes:` (al final) | Declara los volúmenes con nombre del proyecto | `docker volume create` |

La base de datos se publica en el **5433** de tu ordenador (y no en el 5432) para no chocar con un PostgreSQL que tengas instalado. Así podrás conectarte a ella desde tu ordenador con cualquier programa, en `localhost:5433`.

Compáralo con los `docker run` del apartado 4.1:

![docker run frente a compose.yaml](../img/run-vs-compose.svg)

---

## 4.5 Levántalo y explóralo

```bash
$ docker compose up -d
```

`-d` lo deja en segundo plano, como en `docker run`. Compose crea la red, el volumen y los dos contenedores, en orden:

```text
✔ Network musica-streaming_default      Created
✔ Volume musica-streaming_datos-pg      Created
✔ Container musica-streaming-db-1       Started
✔ Container musica-streaming-adminer-1  Started
```

Fíjate en los nombres: **proyecto**, **servicio** y un número. Ahora explora:

```bash
$ docker compose ps                 # los contenedores de ESTE proyecto
$ docker compose logs db            # los mensajes de un servicio
$ docker compose logs -f            # todos, en directo (Ctrl+C para salir)
```

Abre <http://localhost:8081> y entra en Adminer: servidor **`db`** (el nombre del **servicio**), usuario `musica`, tu contraseña y base de datos `streaming`. Está vacía: todavía no hay tablas.

También puedes entrar en PostgreSQL desde la terminal, dentro del contenedor del servicio:

```bash
$ docker compose exec db psql -U musica -d streaming
streaming=# \l
streaming=# \dt
streaming=# \q
```

`\l` lista las bases de datos y `\dt`, las tablas (*Did not find any relations*: aún no hay). Con `docker compose exec` usas el **nombre del servicio**, no el del contenedor.

Por último, mira lo que ha creado Compose:

```bash
$ docker network ls
$ docker volume ls
```

Ahí están `musica-streaming_default` y `musica-streaming_datos-pg`: la red y el volumen del proyecto.

---

## 4.6 El ciclo de vida

![Ciclo de vida con Compose](../img/ciclo-compose.svg)

| Comando | Contenedores | Red | Volumen (tus datos) |
|---|---|---|---|
| `docker compose stop` | Parados, no borrados | Se queda | Se queda |
| `docker compose start` | Arrancan los que estaban parados | | |
| `docker compose down` | **Borrados** | Borrada | **Se queda** |
| `docker compose down -v` | Borrados | Borrada | **Borrado**: pierdes los datos |
| `docker compose up -d` | Crea lo que falte y arranca todo | Crea si falta | Crea si falta |

Pruébalo: `docker compose down`, `docker compose ps` (no queda nada), `docker volume ls` (el volumen sigue) y `docker compose up -d` otra vez.

Además, `docker compose up -d` es **inteligente**: si cambias algo en `compose.yaml` y lo vuelves a ejecutar, solo recrea los servicios que han cambiado.

> **`down -v` borra los datos.** Úsalo solo cuando quieras empezar de cero de verdad, por ejemplo si cambiaste la contraseña del `.env` después de crear el volumen.

---

## 4.7 Variables: `.env`, `env_file` y `${...}`

En Compose hay tres formas de llevar valores a un contenedor, y conviene no mezclarlas:

| Forma | Ejemplo | Qué hace |
|---|---|---|
| `environment:` | `PGHOST: db` | Define la variable en el propio `compose.yaml` |
| `env_file:` | `env_file: .env` | Pasa al contenedor **todas** las variables del archivo |
| `${VARIABLE}` | `PGUSER: ${POSTGRES_USER}` | Compose **sustituye** el valor antes de arrancar, leyendo el `.env` de la carpeta |

La última se llama **interpolación**: Compose lee automáticamente el archivo `.env` de la carpeta del proyecto y sustituye cada `${...}` por su valor. Sirve para no escribir las contraseñas en `compose.yaml`, que irá a Git, y tenerlas solo en `.env`, que no irá nunca.

Para ver el resultado final, con todas las variables ya sustituidas:

```bash
$ docker compose config
```

Muestra tu contraseña en claro: no compartas esa salida.

---

## Retos

1. **Cambia el puerto de Adminer** a `8082` en `compose.yaml` y ejecuta `docker compose up -d`. Lee lo que dice Compose: ¿qué contenedores recrea? Déjalo después como estaba.
2. **Busca tu contraseña** en la salida de `docker compose config`. ¿Por qué no debe ir `.env` a Git?
3. **Los datos sobreviven a `down`.** Crea una tabla con `docker compose exec db psql -U musica -d streaming -c "CREATE TABLE prueba (x int)"`. Haz `down` y `up -d`, y comprueba con `\dt` que sigue. Después bórrala con `DROP TABLE prueba`.

**Punto de control 4:** `docker compose ps` muestra `db` y `adminer` en marcha, y has entrado en Adminer con el servidor `db` y la base de datos `streaming`.

## Para saber más

- [Docker Compose (documentación oficial)](https://docs.docker.com/compose/)
- [Referencia del archivo `compose.yaml`](https://docs.docker.com/reference/compose-file/)
- [Variables en Compose](https://docs.docker.com/compose/how-tos/environment-variables/)

---

Anterior: [3 · Redes](03_Redes.md) · [Índice](../GUIA.md) · Siguiente: [5 · Práctica final](05_Practica_final.md)
