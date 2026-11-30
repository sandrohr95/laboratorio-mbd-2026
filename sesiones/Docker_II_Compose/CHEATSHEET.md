# Chuleta · Docker II: volúmenes, redes y Compose

## Volúmenes

| Qué quiero | Comando |
|---|---|
| Crear un volumen | `docker volume create musica-pg` |
| Usarlo en un contenedor | `docker run -v musica-pg:/var/lib/postgresql/data ...` |
| Ver los volúmenes / sus detalles | `docker volume ls` · `docker volume inspect musica-pg` |
| Borrar un volumen (sin contenedores que lo usen) | `docker volume rm musica-pg` |
| Borrar un contenedor y sus volúmenes anónimos | `docker rm -f -v db` |

| | *Bind mount* | Volumen |
|---|---|---|
| Origen | Una **ruta**: `"$(pwd)/datos"` | Un **nombre**: `musica-pg` |
| Dónde viven los datos | En tu carpeta | En el almacenamiento de Docker |
| Para qué | Tu código y tus archivos | Datos del servicio (bases de datos) |

`docker rm` borra la capa de escritura del contenedor; el volumen se queda. Las variables `POSTGRES_*` solo se leen **la primera vez**, con el volumen vacío.

## Redes

| Qué quiero | Comando |
|---|---|
| Crear una red | `docker network create musica-red` |
| Arrancar un contenedor en ella | `docker run --network musica-red --name db ...` |
| Ver redes / qué hay en una | `docker network ls` · `docker network inspect musica-red` |
| Conectar o desconectar un contenedor | `docker network connect musica-red web` · `docker network disconnect ...` |
| Borrar una red | `docker network rm musica-red` |

- Dentro de un contenedor, **`localhost` es el propio contenedor**.
- Para probar desde dentro: `docker run -it --network musica-red ubuntu:24.04 bash`, `apt-get update && apt-get install -y curl iputils-ping`, y `curl http://web` o `ping web`.
- En una red propia (y en Compose), los contenedores se llaman **por su nombre**.

| Quién se conecta | Dirección | Puerto |
|---|---|---|
| Tu ordenador | `localhost` | El **publicado** (fuera en `-p fuera:dentro`) |
| Otro contenedor de la red | El **nombre** del contenedor o servicio | El **interno** (dentro) |

## `compose.yaml`

```yaml
services:
  db:                                  # nombre del servicio = nombre en la red
    image: postgres:17-alpine
    env_file: .env                     # todas las variables de .env
    ports:
      - "5433:5432"                    # fuera:dentro
    volumes:
      - datos-pg:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 5s
      retries: 10

  cargador:
    build: .                           # imagen construida con el Dockerfile de aquí
    environment:
      PGHOST: db                       # el nombre del servicio
      PGPASSWORD: ${POSTGRES_PASSWORD} # se sustituye con el .env
    volumes:
      - ./datos:/app/datos:ro          # bind mount en solo lectura
    depends_on:
      db:
        condition: service_healthy     # espera a que db esté sana

volumes:
  datos-pg:                            # los volúmenes con nombre se declaran aquí
```

YAML: sangría con **espacios** (nunca tabuladores), un espacio después de `:`, y comillas en los valores con dos puntos.

## Comandos de Compose

Se ejecutan en la carpeta del `compose.yaml`.

| Qué quiero | Comando |
|---|---|
| Levantar todo en segundo plano | `docker compose up -d` |
| Levantar reconstruyendo las imágenes | `docker compose up -d --build` |
| Ver los contenedores del proyecto (también los parados) | `docker compose ps -a` |
| Ver los mensajes de un servicio / en directo | `docker compose logs db` · `docker compose logs -f` |
| Ejecutar algo en un servicio en marcha | `docker compose exec db psql -U musica -d streaming` |
| Ejecutar un servicio una vez y borrarlo | `docker compose run --rm cargador` |
| Parar / volver a arrancar | `docker compose stop` · `docker compose start` |
| Borrar contenedores y red (**los datos se quedan**) | `docker compose down` |
| Borrar también los volúmenes (**pierdes los datos**) | `docker compose down -v` |
| Ver la configuración final, con las variables sustituidas | `docker compose config` |
| Arrancar los servicios de un perfil | `docker compose --profile herramientas up -d` |

## Variables

| Forma | Ejemplo | Qué hace |
|---|---|---|
| `environment:` | `PGHOST: db` | Define la variable en `compose.yaml` |
| `env_file:` | `env_file: .env` | Pasa todas las variables del archivo |
| `${VARIABLE}` | `PGUSER: ${POSTGRES_USER}` | Compose la sustituye con el `.env` de la carpeta |
| `$$` | `$${POSTGRES_USER}` | Un `$` literal: la variable la resuelve el contenedor |

`.env` al `.gitignore`; `.env.ejemplo` (sin secretos) a Git.

## PostgreSQL en el contenedor

```bash
docker compose exec db pg_isready -U musica
docker compose exec db psql -U musica -d streaming -c "SELECT count(*) FROM canciones"
docker compose exec db pg_dump -U musica -d streaming -f /tmp/copia.sql
docker compose cp db:/tmp/copia.sql .
```

En `psql`: `\l` (bases de datos), `\dt` (tablas), `\d canciones` (columnas), `\q` (salir).
