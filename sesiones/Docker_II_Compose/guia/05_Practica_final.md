# 5 · Práctica final: la infraestructura de la plataforma

Anterior: [4 · Docker Compose](04_Compose.md) · [Índice](../GUIA.md)

Ya tienes la base de datos y Adminer en `compose.yaml`. Falta la tercera pieza: el **cargador**, el programa de Python que llena la base de datos con el catálogo. Lo vas a convertir en un servicio más, a resolver un problema clásico de arranque y a guardar el proyecto en Git.

Al terminar, con un solo `docker compose up -d` cualquiera podrá levantar la base de datos, cargar el catálogo y consultarlo en el navegador.

---

## 5.1 La imagen del cargador

`cargar_canciones.py` necesita Python y la librería `psycopg`. Escribe en la carpeta del proyecto un **`Dockerfile`** que:

- parta de `python:3.13-slim`;
- trabaje en la carpeta `/app`;
- instale las dependencias de `requirements.txt` **antes** de copiar el código, para aprovechar la caché;
- copie **solo** `cargar_canciones.py`: los datos no van en la imagen, se montarán al ejecutar;
- ejecute `cargar_canciones.py` al arrancar.

Y un **`.dockerignore`** (con el punto delante) para que no entren en el contexto de construcción ni los datos ni el `.env`, con tu contraseña:

```text
.env
.git/
.venv/
__pycache__/
datos/
```

---

## 5.2 El cargador como servicio

Añade el servicio `cargador` a `compose.yaml`, debajo de `adminer` y al mismo nivel:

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

Todo lo has visto ya:

- `build: .` construye la imagen con el `Dockerfile` de esta carpeta, en lugar de descargarla.
- `PGHOST: db` y `PGPORT: 5432`: el cargador está **en la red del proyecto**, así que llega a la base de datos por el **nombre del servicio** y el **puerto interno**. Ni `localhost` ni el 5433.
- `${POSTGRES_USER}` y los demás se **sustituyen** con los valores del `.env`: la contraseña no queda escrita en `compose.yaml`.
- `./datos:/app/datos:ro` es un *bind mount* de tu carpeta `datos`, en solo lectura. En Compose, las rutas relativas funcionan: no hace falta `$(pwd)`.

---

## 5.3 Un problema de arranque

Empieza de cero, para que PostgreSQL tenga que crear su base de datos (aún no tiene nada que perder), y levántalo todo:

```bash
$ docker compose down -v
$ docker compose up -d --build
$ docker compose ps -a
$ docker compose logs cargador
```

`--build` construye la imagen del cargador. Lo más probable es que el cargador haya terminado con error (*Exited (1)*) y que en sus mensajes ponga *Connection refused*. ¿Qué ha pasado?

`depends_on` solo espera a que el contenedor de `db` **arranque**, no a que PostgreSQL esté **listo**. La primera vez, PostgreSQL tarda unos segundos en crear la base de datos, y el cargador llega antes. Es un problema típico: el orden de arranque no garantiza que el servicio ya responda.

> Si a ti te ha funcionado, ha sido cuestión de suerte: tu ordenador fue más rápido. En otro ordenador, o con más datos, fallará. Sigue igualmente con el apartado siguiente.

---

## 5.4 Esperar a que la base de datos esté sana

La solución tiene dos partes. Primero, enseñar a Compose a saber si `db` está lista con un **`healthcheck`**: una orden que Docker ejecuta periódicamente dentro del contenedor. Añade esto al servicio `db`:

```yaml
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 5s
      timeout: 3s
      retries: 10
```

Docker ejecuta `pg_isready` (que ya usaste en el capítulo 3) cada 5 segundos, y el contenedor pasa a estar ***healthy*** (sano) cuando responde bien. El doble `$$` evita que Compose sustituya la variable: así llega `$POSTGRES_USER` tal cual al contenedor, que tiene esa variable gracias al `env_file`.

Segundo, que el cargador espere a ese estado. Cambia su `depends_on` por:

```yaml
    depends_on:
      db:
        condition: service_healthy
```

Vuelve a empezar de cero:

```bash
$ docker compose down -v
$ docker compose up -d
$ docker compose ps -a
$ docker compose logs cargador
```

Ahora verás que `db` pasa por *Waiting* y *Healthy* antes de que arranque el cargador, y en sus mensajes:

```text
Nuevas: 400 artistas, 882 álbumes y 5229 canciones (18 canciones descartadas por datos imposibles).
En la base de datos: 400 artistas, 882 álbumes y 5229 canciones.
```

El cargador termina y se para (*Exited (0)*): es un trabajo que se ejecuta una vez, no un servicio que se queda en marcha. Para volver a ejecutarlo:

```bash
$ docker compose run --rm cargador
```

Esta vez dirá *Nuevas: 0*: las canciones ya estaban en la base de datos.

---

## 5.5 Explora el catálogo

Entra en Adminer (<http://localhost:8081>) y abre **Orden SQL** (*SQL command*). Prueba:

```sql
SELECT genero, count(*) AS canciones
FROM canciones
GROUP BY genero
ORDER BY canciones DESC;
```

O desde la terminal:

```bash
$ docker compose exec db psql -U musica -d streaming -c "SELECT count(*) FROM canciones"
```

---

## 5.6 El proyecto en Git

Desde hoy, `musica-streaming` es tu proyecto. Crea un **`.gitignore`** que deje fuera el `.env` (tiene tu contraseña) y lo que no se debe guardar:

```gitignore
.env
.venv/
__pycache__/
*.sql
```

Y guárdalo en un repositorio:

```bash
$ git init
$ git status
$ git add .
$ git commit -m "Crea la infraestructura con Docker Compose"
```

Antes del `git add .`, comprueba en `git status` que **no** aparece `.env`, y que sí aparecen `.env.ejemplo`, `compose.yaml`, `Dockerfile`, `.dockerignore` y `.gitignore`. El `.env.ejemplo` sirve precisamente para eso: quien clone el proyecto sabe qué variables necesita, sin ver tu contraseña.

Si quieres, súbelo a GitHub: `gh repo create musica-streaming --private --source . --push`.

---

## 5.7 Comprueba la práctica

```bash
$ python3 comprobar_compose.py
```

En Windows, `python comprobar_compose.py`. Revisa el `Dockerfile`, el `compose.yaml`, el repositorio y que todo esté en marcha con los datos cargados.

La última comprobación es que los datos **sobreviven** a borrar el contenedor de la base de datos. Para que pase, haz:

```bash
$ docker compose down
$ docker compose up -d
$ python3 comprobar_compose.py
```

Fíjate en que es `down` **sin** `-v`.

---

## Retos extra

1. **Copia de seguridad.** Exporta la base de datos a un archivo con `pg_dump` y cópiala a tu carpeta:

   ```bash
   $ docker compose exec db pg_dump -U musica -d streaming -f /tmp/copia.sql
   $ docker compose cp db:/tmp/copia.sql .
   ```

   El comprobador la reconoce con `[++]`. ¿Por qué el `.gitignore` deja fuera los `.sql`?
2. **Adminer solo cuando haga falta.** Añade al servicio `adminer` la línea `profiles: ["herramientas"]`. Ahora `docker compose up -d` no lo arranca, y `docker compose --profile herramientas up -d` sí. El comprobador también lo reconoce.
3. **Reinicio automático.** Añade `restart: unless-stopped` a `db` y reinicia Docker Desktop. ¿Qué contenedores vuelven solos?
4. **Mira por dentro.** Con `docker network inspect musica-streaming_default`, busca las direcciones de los tres contenedores. ¿Aparece el cargador si ya ha terminado?

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| El cargador dice *Connection refused* | Llegó antes de que PostgreSQL estuviera listo | `healthcheck` y `condition: service_healthy` (apartado 5.4) |
| *password authentication failed* | Cambiaste la contraseña del `.env` después de crear el volumen | Vuelve a la anterior, o `docker compose down -v` y `up -d` (borra los datos) |
| *could not translate host name* o *Connection refused* con `localhost` | `PGHOST` no es `db` | Dentro de la red se usa el nombre del servicio |
| `invalid interpolation format` | Un `$` suelto en `compose.yaml` | En el `healthcheck`, `$$` |
| *No such file or directory: '/app/datos/artistas.csv'* | Falta el *bind mount* de `datos`, o la ruta está mal | `./datos:/app/datos:ro` |
| Cambias `cargar_canciones.py` y no cambia nada | La imagen tiene una **copia** del código | `docker compose up -d --build` |
| `.env` aparece en `git status` | No está en el `.gitignore`, o el archivo se llama distinto | Revisa el nombre exacto: `.gitignore`, con el punto |

**Punto de control 5:** `comprobar_compose.py` muestra todas las comprobaciones correctas.

## Para saber más

- [Orden de arranque y `healthcheck` en Compose](https://docs.docker.com/compose/how-tos/startup-order/)
- [Perfiles en Compose](https://docs.docker.com/compose/how-tos/profiles/)
- [`docker compose` y todos sus comandos](https://docs.docker.com/reference/cli/docker/compose/)

---

Anterior: [4 · Docker Compose](04_Compose.md) · [Índice](../GUIA.md)
