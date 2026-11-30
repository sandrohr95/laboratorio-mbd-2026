# Docker II · Volúmenes, redes y Docker Compose

> **Guía de laboratorio por capítulos.** Síguela en orden durante la clase, a la vez que las diapositivas. Cada capítulo combina teoría breve, figuras y comandos para probar, y termina con un **punto de control**: si no lo superas, avisa antes de seguir.

**Material:** [diapositivas](https://sandrohr95.github.io/laboratorio-mbd-2026/slides/Docker_II_Compose.html) · [chuleta](CHEATSHEET.md) · [`ejercicios/musica-streaming/`](ejercicios/musica-streaming/)

![La infraestructura de la plataforma de música](img/plataforma.svg)

## Qué vas a aprender

Hasta ahora has trabajado con **un contenedor cada vez**. Una aplicación real tiene varias piezas que se ejecutan a la vez: una base de datos, un programa que la llena, una herramienta para consultarla... Vas a aprender a que esas piezas **guarden sus datos** aunque se borre el contenedor (volúmenes), a que **se comuniquen** entre ellas por su nombre (redes) y a describirlas todas en **un único archivo** que las levanta con un comando (Docker Compose).

Lo aplicarás al proyecto que te acompañará a partir de ahora: una **plataforma de música en streaming** (ficticia), con su catálogo de artistas, álbumes y canciones, sus usuarios y sus escuchas. Hoy montas su infraestructura.

## Capítulos

| # | Capítulo | Qué aprendes |
|---|---|---|
| 1 | [Punto de partida](guia/01_Punto_de_partida.md) | Repaso de lo que ya sabes de Docker. Por qué una aplicación son varios contenedores. La plataforma de música |
| 2 | [Volúmenes](guia/02_Volumenes.md) | Por qué se pierden los datos de un contenedor. Volúmenes con nombre frente a *bind mounts*. `docker volume` |
| 3 | [Redes](guia/03_Redes.md) | Qué es `localhost` dentro de un contenedor. Un primer ejemplo con una web y un Ubuntu. Redes propias y su DNS. Puertos publicados frente a puertos internos. `docker network` |
| 4 | [Docker Compose](guia/04_Compose.md) | Describir varios servicios en `compose.yaml`. Variables y `.env`. Ciclo de vida: `up`, `ps`, `logs`, `exec`, `stop`, `down` |
| 5 | [Práctica final](guia/05_Practica_final.md) | El cargador del catálogo como un servicio más. `depends_on` y `healthcheck`. El proyecto en Git y `comprobar_compose.py` |

## Antes de empezar · Prepara el material

Trae el material nuevo y copia el proyecto a tu zona de trabajo, **fuera** del repositorio del curso: a partir de hoy será tu propio repositorio.

```bash
$ cd ~/proyectos/master/laboratorio-mbd-2026
$ git pull
$ cp -r sesiones/Docker_II_Compose/ejercicios/musica-streaming ~/proyectos/master/
$ cd ~/proyectos/master/musica-streaming
$ ls -a
$ code .
```

```powershell
> cd ~\proyectos\master\laboratorio-mbd-2026
> git pull
> cp -r sesiones\Docker_II_Compose\ejercicios\musica-streaming ~\proyectos\master\
> cd ~\proyectos\master\musica-streaming
> ls -Force
> code .
```

```text
musica-streaming/
├── cargar_canciones.py   un programa de Python que carga el catálogo en PostgreSQL
├── requirements.txt      su dependencia: psycopg, para hablar con PostgreSQL
├── datos/                artistas.csv, albumes.csv y canciones.csv (datos simulados)
├── .env.ejemplo          las variables que necesita la base de datos
└── comprobar_compose.py  comprueba la práctica final
```

Abre **Docker Desktop** y descarga ya las imágenes que vas a usar, para no esperar después:

```bash
$ docker pull postgres:17-alpine
$ docker pull adminer:5.4.1
$ docker pull python:3.13-slim
$ docker pull nginx:alpine
$ docker pull ubuntu:24.04
```

## Convenciones

- Los comandos que empiezan por `$` son para **bash/zsh** (macOS, Linux y WSL), y los que empiezan por `>`, para **PowerShell** (Windows). No copies el `$` ni el `>`. Cuando un comando es igual en los dos, solo aparece con `$`.
- Los comandos largos se parten en varias líneas: en bash/zsh cada línea termina en `\`, y en PowerShell, en `` ` `` (acento grave). También puedes escribirlos en una sola línea.
- En los ejemplos, `streaming=#` es la consola de PostgreSQL, **dentro** de un contenedor, y los comandos que empiezan por `#` se escriben en la terminal de un contenedor de Ubuntu (`root@...:/#`).
- Al final de cada capítulo hay preguntas de repaso o retos, y enlaces a la documentación oficial.

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `Cannot connect to the Docker daemon` | Docker Desktop no está arrancado | Ábrelo y espera a que diga que está en marcha |
| `port is already allocated` | Otro contenedor o programa usa ese puerto | `docker ps` para ver cuál; páralo o cambia el puerto de **fuera** (`8082:8080`) |
| `The container name "/db" is already in use` | Queda un contenedor de un capítulo anterior | `docker rm -f db` |
| `password authentication failed` | Cambiaste la contraseña del `.env` **después** de crear el volumen: Postgres solo la lee la primera vez | Vuelve a la contraseña anterior, o empieza de cero con `docker compose down -v` (borra los datos) |
| `could not translate host name "db"` | El contenedor no está en la misma red que `db`, o el servicio se llama de otra forma | Mismo `--network`, o mismo `compose.yaml`; el nombre es el del servicio |
| `Connection refused` al arrancar | El programa llegó antes de que la base de datos estuviera lista | `healthcheck` y `depends_on` con `condition: service_healthy` (capítulo 5) |
| `yaml: line N: did not find expected key` | Sangría incorrecta en `compose.yaml` | Usa **espacios**, nunca tabuladores, y alinea las claves del mismo nivel |
| `no configuration file provided: not found` | No estás en la carpeta del `compose.yaml` | `cd` a la carpeta del proyecto |
| `docker-compose: command not found` | Es la versión antigua, con guion | Usa `docker compose`, con espacio |

Cada capítulo tiene además sus propias notas para los errores de su tema.
