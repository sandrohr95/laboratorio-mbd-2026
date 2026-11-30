# 3 · Redes: contenedores que se hablan

Anterior: [2 · Volúmenes](02_Volumenes.md) · [Índice](../GUIA.md) · Siguiente: [4 · Docker Compose](04_Compose.md)

La base de datos ya guarda sus datos. Ahora otro contenedor tiene que **llegar hasta ella**: Adminer para consultarla, o un programa de Python para cargarla. En este capítulo vas a ver cómo se encuentran los contenedores entre sí.

---

## 3.1 Cada contenedor tiene su propia red

Cada contenedor tiene su propia interfaz de red, con su propia dirección IP, como si fuera un ordenador pequeño. Eso tiene una consecuencia que confunde mucho al principio:

> **Dentro de un contenedor, `localhost` es el propio contenedor**, no tu ordenador ni los demás contenedores.

Es lo mismo que pasaba con una web que escuchaba en `127.0.0.1` dentro de su contenedor: solo se podía llegar a ella desde dentro. Si un contenedor busca la base de datos en `localhost`, la busca **dentro de sí mismo**, y no la encuentra.

![Redes de Docker](../img/redes.svg)

---

## 3.2 Primer ejemplo: una web y un Ubuntu

Antes de la base de datos, prueba las redes con dos piezas muy sencillas: un servidor web, **Nginx**, y un **Ubuntu** desde el que harás de cliente, como si fuera otro ordenador. Abre **dos terminales**.

En la primera, arranca la web en segundo plano y entra en un Ubuntu:

```bash
$ docker run -d --name web nginx:alpine
$ docker run -it --name cliente ubuntu:24.04 bash
```

El segundo comando te deja **dentro** del Ubuntu: verás una línea como `root@4f2a9c1b:/#`. Los comandos que empiezan por `#` de este apartado se escriben ahí. La imagen es mínima y no trae ni `curl` (para pedir una página web) ni `ping`, así que instálalos:

```bash
# apt-get update && apt-get install -y curl iputils-ping
```

### En la red por defecto

Los dos contenedores están en la red por defecto. Desde `cliente`, intenta llegar a la web por su nombre:

```bash
# curl http://web
```

*Could not resolve host: web*: nadie le dice a `cliente` qué dirección tiene ese nombre. En la **segunda terminal**, busca la dirección IP de `web`:

```bash
$ docker inspect web --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'
```

Vuelve a la primera y prueba con esa dirección (cambia `172.17.0.2` por la tuya):

```bash
# curl http://172.17.0.2
```

Ahora sí sale la página de bienvenida de Nginx (*Welcome to nginx!*). Por dirección IP se ven, pero no por nombre. Prueba también:

```bash
# curl http://localhost
```

*Couldn't connect to server*: `localhost` es el propio `cliente`, y en `cliente` no hay ninguna web.

### En una red propia

En la **segunda terminal**, crea una red y conecta a ella los dos contenedores, que siguen en marcha:

```bash
$ docker network create red-demo
$ docker network connect red-demo web
$ docker network connect red-demo cliente
```

Vuelve al Ubuntu, sin salir de él, y repite:

```bash
# curl http://web
# ping -c 2 web
```

Ahora funciona por nombre, y `ping` muestra la dirección que ha encontrado para `web` en la red `red-demo`.

Para ver que es el mismo servidor, cambia su página desde la **segunda terminal** y vuelve a pedirla desde `cliente`:

```bash
$ docker exec web sh -c 'echo "<h1>Hola desde web</h1>" > /usr/share/nginx/html/index.html'
```

```bash
# curl http://web
```

### Y desde tu ordenador

Abre <http://localhost:8082> en el navegador: no carga, porque `web` no tiene ningún puerto **publicado**. Entre contenedores de la misma red no hace falta; para llegar desde tu ordenador, sí. Recrea `web` con `-p`, en la misma red:

```bash
$ docker rm -f web
$ docker run -d --name web --network red-demo -p 8082:80 nginx:alpine
```

Ahora <http://localhost:8082> carga, y desde `cliente`, `curl http://web` también. Nginx escucha en el puerto 80: es el **interno**, el que usa `cliente`. El 8082 es el **publicado**, por el que entras desde tu ordenador.

| Desde | A | ¿Funciona? | Por qué |
|---|---|---|---|
| `cliente`, red por defecto | `web` | No | En la red por defecto no hay nombres |
| `cliente`, red por defecto | La IP de `web` | Sí | Pero la dirección cambia con cada contenedor |
| `cliente`, red propia | `web` | Sí | Una red propia tiene DNS |
| `cliente` | `localhost` | No | `localhost` es el propio `cliente` |
| Tu ordenador | `localhost:8082` | Solo con `-p 8082:80` | Hay que publicar el puerto |

Sal del Ubuntu con `exit` y limpia:

```bash
$ docker rm -f web cliente
$ docker network rm red-demo
```

Ahora vas a hacer lo mismo con las piezas de la plataforma: PostgreSQL en lugar de la web, y otros contenedores en lugar del Ubuntu.

---

## 3.3 La red por defecto: sin nombres

Si no dices nada, Docker conecta cada contenedor a una red llamada `bridge`. En ella los contenedores se ven por **dirección IP**, pero **no por nombre**. Compruébalo:

```bash
$ docker run -d --name db -e POSTGRES_PASSWORD=master postgres:17-alpine
$ docker run --rm postgres:17-alpine pg_isready -h localhost
$ docker run --rm postgres:17-alpine pg_isready -h db
```

`pg_isready` es una herramienta que trae la imagen de PostgreSQL: pregunta a un servidor si está listo. Aquí la usas desde un **segundo** contenedor, de usar y tirar. Las dos respuestas son *no response*:

- con `localhost`, el segundo contenedor se busca a sí mismo;
- con `db`, nadie le dice qué dirección tiene ese nombre.

Por dirección IP sí llega:

```bash
$ docker inspect db --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'
$ docker run --rm postgres:17-alpine pg_isready -h 172.17.0.2
```

Cambia `172.17.0.2` por la dirección que te salga. Ahora sí: *accepting connections*. Pero las direcciones IP cambian cada vez que se crea un contenedor, así que no puedes escribirlas en tu código ni en tu configuración. Hace falta llegar **por nombre**. Borra el contenedor: `docker rm -f -v db`.

---

## 3.4 Una red propia: los contenedores se llaman por su nombre

Cuando creas **tu propia red**, Docker le añade un **DNS interno**: cada contenedor de la red se puede alcanzar por su **nombre**.

```bash
$ docker network create musica-red
$ docker run -d --name db --network musica-red -e POSTGRES_PASSWORD=master postgres:17-alpine
$ docker run --rm --network musica-red postgres:17-alpine pg_isready -h db
```

*db:5432 - accepting connections*. Fíjate en dos cosas:

- La base de datos **no tiene `-p`**: no hace falta publicar ningún puerto para que otro contenedor de la misma red llegue a ella.
- El segundo contenedor usa el puerto **de dentro**, el 5432, que es en el que escucha PostgreSQL.

Las redes también **aíslan**: un contenedor de otra red no llega a `db`.

```bash
$ docker network create otra-red
$ docker run --rm --network otra-red postgres:17-alpine pg_isready -h db
$ docker network rm otra-red
```

---

## 3.5 Adminer: consultar la base de datos desde el navegador

Adminer es una aplicación web para consultar bases de datos. Arráncala **en la misma red** y publica su puerto, porque a Adminer sí quieres llegar desde tu navegador:

```bash
$ docker run -d --name adminer --network musica-red -p 8081:8080 adminer:5.4.1
```

Abre <http://localhost:8081> y conéctate con estos datos:

| Campo | Valor | Por qué |
|---|---|---|
| Motor (*System*) | PostgreSQL | |
| Servidor (*Server*) | `db` | El **nombre del contenedor**: Adminer está en la red `musica-red` |
| Usuario (*Username*) | `postgres` | El usuario por defecto de la imagen |
| Contraseña (*Password*) | `master` | La de `POSTGRES_PASSWORD` |
| Base de datos (*Database*) | `postgres` | La base de datos por defecto |

Tu navegador habla con Adminer a través del puerto **publicado** (8081), y Adminer habla con PostgreSQL por la **red interna**, por nombre y por el puerto 5432. PostgreSQL no está publicado, así que desde tu ordenador no se llega a él directamente. Es lo más seguro: solo publicas lo que de verdad tiene que verse desde fuera.

---

## 3.6 Puertos publicados frente a puertos internos

Es fácil liarse con los dos números de `-p`. La regla:

| Quién se conecta | A qué dirección | Qué puerto |
|---|---|---|
| Tu ordenador (navegador, DBeaver, un script de Python) | `localhost` | El **publicado**: el de **fuera** en `-p fuera:dentro` |
| Otro contenedor de la misma red | El **nombre** del contenedor | El **interno**: en el que escucha el servicio, el de **dentro** |

Por ejemplo, si publicas PostgreSQL con `-p 5433:5432`:

- desde tu ordenador, te conectas a `localhost:5433`;
- desde un contenedor de la red, a `db:5432`.

`docker ps` lo muestra en la columna *PORTS*: `0.0.0.0:8081->8080/tcp` es un puerto publicado, y `5432/tcp`, sin flecha, uno que solo es accesible dentro de la red.

---

## 3.7 Gestionar redes

| Qué quiero | Comando |
|---|---|
| Crear una red | `docker network create musica-red` |
| Ver las redes | `docker network ls` |
| Ver qué contenedores hay en una red y sus direcciones | `docker network inspect musica-red` |
| Conectar un contenedor que ya está en marcha a otra red | `docker network connect musica-red web` |
| Desconectarlo | `docker network disconnect musica-red web` |
| Borrar una red (sin contenedores conectados) | `docker network rm musica-red` |
| Arrancar un contenedor en una red | `docker run --network musica-red ...` |

Mira `docker network ls`: además de `bridge`, verás `host` y `none`, que son especiales, y las redes que hayas creado. Prueba también `docker network inspect musica-red`.

Limpia lo de este capítulo:

```bash
$ docker rm -f -v db
$ docker rm -f adminer
$ docker network rm musica-red
```

---

## Retos

1. **Ping por nombre.** Con la red `musica-red` y `db` en marcha, ejecuta `docker run --rm --network musica-red alpine ping -c 2 db`. ¿Qué dirección resuelve? Compárala con la de `docker network inspect musica-red`.
2. **Un contenedor en dos redes.** Crea una red `otra-red` y arranca en ella un `alpine` con `sleep 300`. Comprueba que no llega a `db`, conéctalo con `docker network connect musica-red` y vuelve a probar.
3. **Publicar la base de datos.** Arranca `db` también con `-p 5433:5432` y conéctate desde tu ordenador con la extensión de PostgreSQL de VS Code o con DBeaver, en `localhost:5433`. ¿Por qué el puerto es 5433 desde tu ordenador y 5432 desde Adminer?

**Punto de control 3:** has entrado en Adminer con el servidor `db` y sabes explicar por qué `localhost` no funciona entre contenedores y qué puerto usa cada uno.

## Para saber más

- [Redes en Docker (documentación oficial)](https://docs.docker.com/engine/network/)
- [Redes *bridge*](https://docs.docker.com/engine/network/drivers/bridge/)
- [Publicar puertos](https://docs.docker.com/engine/network/port-publishing/)

---

Anterior: [2 · Volúmenes](02_Volumenes.md) · [Índice](../GUIA.md) · Siguiente: [4 · Docker Compose](04_Compose.md)
