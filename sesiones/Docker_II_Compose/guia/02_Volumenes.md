# 2 · Volúmenes: datos que sobreviven al contenedor

Anterior: [1 · Punto de partida](01_Punto_de_partida.md) · [Índice](../GUIA.md) · Siguiente: [3 · Redes](03_Redes.md)

Un contenedor es desechable: se crea, se borra y se vuelve a crear a partir de su imagen. Eso es una ventaja para el código, pero un problema para los **datos**. En este capítulo vas a ver por qué se pierden y cómo guardarlos fuera del contenedor.

---

## 2.1 La capa de escritura

Una imagen está hecha de **capas de solo lectura**. Cuando arrancas un contenedor, Docker le pone encima una **capa de escritura** propia: todo lo que el contenedor crea o modifica va ahí. Esa capa **vive y muere con el contenedor**: `docker stop` la conserva, pero `docker rm` la borra.

![Capa de escritura frente a volumen](../img/capa-escritura.svg)

Un **volumen** es un espacio de almacenamiento que gestiona Docker **fuera** de cualquier contenedor. Se monta en una carpeta del contenedor, y lo que se escribe en esa carpeta va al volumen, no a la capa de escritura. Al borrar el contenedor, el volumen sigue ahí, listo para montarlo en otro.

---

## 2.2 Compruébalo: sin volumen, los datos se pierden

Arranca PostgreSQL como ya sabes, crea una tabla y borra el contenedor:

```bash
$ docker run -d --name db -e POSTGRES_PASSWORD=master postgres:17-alpine
$ docker exec db pg_isready -U postgres
```

Repite el `pg_isready` hasta que diga *accepting connections* (tarda unos segundos la primera vez). Después:

```bash
$ docker exec db psql -U postgres -c "CREATE TABLE favoritas (titulo text)"
$ docker exec db psql -U postgres -c "INSERT INTO favoritas VALUES ('Noches de verano')"
$ docker exec db psql -U postgres -c "SELECT * FROM favoritas"
$ docker rm -f db
```

Crea otro contenedor igual y busca la tabla:

```bash
$ docker run -d --name db -e POSTGRES_PASSWORD=master postgres:17-alpine
$ docker exec db pg_isready -U postgres
$ docker exec db psql -U postgres -c "SELECT * FROM favoritas"
```

*ERROR: relation "favoritas" does not exist*. Es un contenedor nuevo, con una capa de escritura nueva. Bórralo: `docker rm -f db`.

> **Un detalle curioso.** Mira `docker volume ls`: verás volúmenes con nombres larguísimos, como `3f9a1c...`. La imagen de PostgreSQL declara que su carpeta de datos debe ir en un volumen, así que, si no le das uno, Docker crea un **volumen anónimo** cada vez. Tus datos no se borraron del todo: se quedaron en un volumen anónimo que nadie volverá a usar. Por eso `docker rm -v` borra también los volúmenes anónimos del contenedor.

---

## 2.3 Con un volumen con nombre, los datos sobreviven

Crea un volumen y móntalo en la carpeta donde PostgreSQL guarda sus datos, `/var/lib/postgresql/data`:

```bash
$ docker volume create musica-pg
$ docker run -d --name db -e POSTGRES_PASSWORD=master \
    -v musica-pg:/var/lib/postgresql/data postgres:17-alpine
```

```powershell
> docker volume create musica-pg
> docker run -d --name db -e POSTGRES_PASSWORD=master `
    -v musica-pg:/var/lib/postgresql/data postgres:17-alpine
```

La sintaxis es la misma que la de un *bind mount* (`-v origen:destino`), pero el origen es un **nombre**, no una ruta. Así distingue Docker entre los dos.

Repite la prueba: espera con `pg_isready`, crea la tabla, inserta la fila, **borra el contenedor** y crea otro **con el mismo volumen**:

```bash
$ docker rm -f db
$ docker run -d --name db -e POSTGRES_PASSWORD=master \
    -v musica-pg:/var/lib/postgresql/data postgres:17-alpine
$ docker exec db pg_isready -U postgres
$ docker exec db psql -U postgres -c "SELECT * FROM favoritas"
```

Ahí está *Noches de verano*. El contenedor es nuevo, pero los datos estaban en el volumen.

> **Ojo con las variables de la imagen de PostgreSQL.** `POSTGRES_PASSWORD`, `POSTGRES_USER` y `POSTGRES_DB` solo se usan **la primera vez**, cuando el volumen está vacío y se crea la base de datos. Si después arrancas otro contenedor con el mismo volumen y **otra** contraseña, la nueva se ignora: sigue valiendo la del principio. Es la causa de muchos *password authentication failed*.

---

## 2.4 Gestionar volúmenes

| Qué quiero | Comando |
|---|---|
| Crear un volumen | `docker volume create musica-pg` |
| Ver los volúmenes | `docker volume ls` |
| Ver sus detalles | `docker volume inspect musica-pg` |
| Borrar un volumen | `docker volume rm musica-pg` |
| Borrar los volúmenes anónimos que no usa ningún contenedor | `docker volume prune` |

Prueba estos dos:

```bash
$ docker volume inspect musica-pg
$ docker volume rm musica-pg
```

- `inspect` muestra el *Mountpoint*: la carpeta donde Docker guarda el volumen. En macOS y Windows está **dentro de la máquina virtual de Docker Desktop**, no en tus carpetas. No necesitas tocarla: para eso están los comandos de Docker.
- `rm` falla con *volume is in use*: Docker no deja borrar un volumen que usa un contenedor, ni siquiera si está parado. Primero se borra el contenedor.

> **Antes de un `prune`, piensa.** `docker volume prune` borra sin vuelta atrás los volúmenes anónimos que no use ningún contenedor, y con `-a` también los que tienen nombre. Si en tu ordenador tienes otros proyectos con bases de datos, sus datos pueden estar ahí. Lista primero con `docker volume ls` y borra por nombre.

Limpia lo de este capítulo:

```bash
$ docker rm -f db
$ docker volume rm musica-pg
```

---

## 2.5 Volumen frente a *bind mount*

Los dos montan algo dentro del contenedor, pero no son lo mismo:

![Bind mount frente a volumen](../img/bind-vs-volumen.svg)

| | *Bind mount* | Volumen con nombre |
|---|---|---|
| Sintaxis | `-v "$(pwd)/datos:/app/datos"` (una **ruta**) | `-v musica-pg:/var/lib/postgresql/data` (un **nombre**) |
| Dónde están los datos | En una carpeta de tu ordenador que eliges tú | En el almacenamiento de Docker, que lo gestiona él |
| Los ves y editas desde tu ordenador | Sí, al instante | No directamente: con comandos de Docker o desde un contenedor |
| Si la carpeta del contenedor ya tenía contenido | Lo tapa | Un volumen vacío se rellena con el contenido de la imagen |
| Rendimiento en macOS y Windows | Más lento | Rápido |
| Para qué | **Tu código y tus archivos**: datos de entrada, resultados, desarrollo en directo | **Datos que genera el propio servicio**: bases de datos, cachés |

La regla práctica: si **tú** quieres ver o editar los archivos, *bind mount*; si los gestiona el servicio (como una base de datos), volumen.

Existe un tercer tipo, `tmpfs`, que guarda en la memoria del ordenador y se pierde al parar el contenedor. Sirve para datos temporales o sensibles que no deben tocar el disco.

> **`-v` o `--mount`.** En la documentación verás también la opción `--mount type=volume,source=musica-pg,target=/var/lib/postgresql/data`. Hace lo mismo que `-v`, con una sintaxis más larga pero más explícita. En Compose (capítulo 4) usarás la forma corta.

---

## Retos

1. **Un volumen compartido.** Crea un volumen `notas`. Con `docker run --rm -v notas:/datos alpine sh -c 'echo hola > /datos/saludo.txt'` escribe en él, y con otro contenedor de usar y tirar, léelo con `cat`. Dos contenedores distintos, el mismo volumen. Bórralo al terminar.
2. **La contraseña ignorada.** Repite el apartado 2.3, pero en el segundo `docker run` pon `POSTGRES_PASSWORD=otra`. ¿Sigue funcionando `psql`? Lee la nota del final de ese apartado y explícalo. (Dentro del contenedor `psql` no pide contraseña, pero un programa que se conecte por la red sí la necesitará).
3. **Los anónimos.** Cuenta los volúmenes anónimos de `docker volume ls` que vienen de tus pruebas con PostgreSQL. Comprueba con `docker volume inspect` cuándo se creó alguno.

**Punto de control 2:** has visto desaparecer la tabla sin volumen y sobrevivir con él, y sabes explicar cuándo usarías un volumen y cuándo un *bind mount*.

## Para saber más

- [Volúmenes (documentación oficial)](https://docs.docker.com/engine/storage/volumes/)
- [Formas de guardar datos en Docker](https://docs.docker.com/engine/storage/)
- [La imagen oficial de PostgreSQL y sus variables](https://hub.docker.com/_/postgres)

---

Anterior: [1 · Punto de partida](01_Punto_de_partida.md) · [Índice](../GUIA.md) · Siguiente: [3 · Redes](03_Redes.md)
