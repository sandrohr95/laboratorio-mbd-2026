# 1 · Punto de partida

[Índice](../GUIA.md) · Siguiente: [2 · Volúmenes](02_Volumenes.md)

---

## 1.1 Lo que ya sabes

Antes de seguir, comprueba que lo tienes claro:

| Concepto | En una frase |
|---|---|
| **Imagen** | La plantilla de solo lectura: el sistema, las librerías y tu código. Se construye con `docker build` a partir de un `Dockerfile` |
| **Contenedor** | Una imagen en marcha: un proceso aislado. De una imagen salen tantos contenedores como quieras, igual que de una clase salen objetos |
| `docker run -d --name web` | Arranca un contenedor en segundo plano y le da un nombre |
| `-p 8080:80` | Publica un puerto: el 8080 de tu ordenador lleva al 80 del contenedor (**fuera:dentro**) |
| `-e CLAVE=valor` | Pasa una variable de entorno al contenedor |
| `-v "$(pwd)/datos:/app/datos:ro"` | Monta una carpeta de tu ordenador dentro del contenedor (*bind mount*), aquí en solo lectura |
| `docker exec -it web sh` | Ejecuta una orden dentro de un contenedor que ya está en marcha |

Y una cosa que viste al arrancar PostgreSQL: **al borrar el contenedor, la tabla que habías creado desapareció**. Hoy lo arreglas.

---

## 1.2 Una aplicación son varias piezas

Hasta ahora, cada ejemplo era **un** contenedor: un script, una web, una API. Pero las aplicaciones reales tienen varias piezas que funcionan a la vez:

- una **base de datos**, que tiene que conservar sus datos pase lo que pase;
- uno o varios **programas** que leen y escriben en ella;
- **herramientas** para consultarla o administrarla.

La regla en Docker es **un proceso por contenedor**: cada pieza va en el suyo. Así se pueden actualizar, reiniciar o escalar por separado. Eso plantea tres preguntas, que son los capítulos de hoy:

1. ¿Dónde guarda la base de datos sus datos, si los contenedores se borran? → **volúmenes** (capítulo 2).
2. ¿Cómo encuentra un contenedor al otro? → **redes** (capítulo 3).
3. ¿Hay que escribir un `docker run` larguísimo para cada pieza, cada vez? → **Docker Compose** (capítulos 4 y 5).

---

## 1.3 El proyecto: una plataforma de música en streaming

A partir de hoy trabajarás con un proyecto que irá creciendo: una plataforma **ficticia** de música en streaming, como las que usas a diario. Tiene un catálogo de artistas, álbumes y canciones; usuarios con planes gratuitos y de pago; y el registro de cada canción que escucha cada usuario. Todos los datos son **simulados**.

Con esos datos acabarás respondiendo a una pregunta muy real para una empresa así: **¿qué usuarios de pago están a punto de darse de baja?** Pero antes hace falta tener la infraestructura en marcha. La de hoy es esta:

![La infraestructura de la plataforma de música](../img/plataforma.svg)

| Pieza | Imagen | Para qué |
|---|---|---|
| `db` | `postgres:17-alpine` | La base de datos. Guarda sus datos en un **volumen** |
| `adminer` | `adminer:5.4.1` | Una web para consultar la base de datos desde el navegador |
| `cargador` | La construyes tú con `cargar_canciones.py` | Lee los CSV de `datos/` y los carga en la base de datos. Se ejecuta, termina y se para |

Mira por encima `cargar_canciones.py`. No hace falta que entiendas aún el código que habla con PostgreSQL: lo importante hoy es **dónde se ejecuta y cómo llega hasta la base de datos**. Fíjate en el comentario del principio: se conecta usando las variables de entorno `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD` y `PGDATABASE`.

---

## Preguntas de repaso

1. ¿Qué diferencia hay entre `docker stop` y `docker rm`? ¿Cuál de los dos borra lo que el contenedor ha escrito?
2. En `-p 5433:5432`, ¿cuál es el puerto de tu ordenador y cuál el del contenedor?
3. ¿Por qué no conviene meter PostgreSQL y `cargar_canciones.py` en el **mismo** contenedor?

**Punto de control 1:** tienes la carpeta `~/proyectos/master/musica-streaming` abierta en VS Code y las tres imágenes descargadas (`docker images`).

---

[Índice](../GUIA.md) · Siguiente: [2 · Volúmenes](02_Volumenes.md)
