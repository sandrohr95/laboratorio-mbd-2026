# 3 · REST: recursos y métodos

Anterior: [2 · Cómo se comunican: HTTP](02_HTTP.md) · [Índice](../GUIA.md) · Siguiente: [4 · Tipos de APIs](04_Tipos_de_APIs.md)

HTTP dice **cómo** viajan los mensajes, pero no cómo organizar una API: qué rutas tiene, qué método usar para cada cosa o qué devolver. **REST** es la forma más extendida de hacerlo. En este capítulo vas a aprender sus reglas y a usarlas sobre la API de una biblioteca que corre en tu laboratorio: leerás, crearás, cambiarás y borrarás libros.

---

## 3.1 Qué es REST

**REST** (*REpresentational State Transfer*) es un **estilo** para diseñar APIs que aprovecha HTTP tal y como es. No es un programa ni una biblioteca: es un conjunto de ideas, descritas por Roy Fielding en el año 2000. Una API que las sigue se llama **API REST** o ***RESTful***. Las ideas principales son cuatro:

1. **Todo son recursos.** Un recurso es cualquier cosa de la que se pueda hablar: un libro, un autor, un pedido, la previsión del tiempo de una ciudad. Cada recurso tiene su **URL**.
2. **Los métodos de HTTP dicen qué hacer con ellos.** `GET` para leer, `POST` para crear, `PUT` y `PATCH` para cambiar y `DELETE` para borrar. La ruta es el **sustantivo** y el método, el **verbo**.
3. **Se intercambian representaciones.** El cliente no recibe el libro (que vive en una base de datos), sino una **representación** suya, normalmente en JSON.
4. **Sin estado.** Cada petición lleva todo lo necesario para entenderla, como ya viste en HTTP.

---

## 3.2 Recursos y rutas

![Recursos y rutas](../img/recursos-rutas.svg)

Las rutas de una API REST se construyen con **sustantivos en plural**, y siguen casi siempre el mismo patrón:

| Ruta | Qué es |
|---|---|
| `/libros` | La **colección** de libros |
| `/libros/1` | Un **elemento** de la colección: el libro con `id` 1 |
| `/autores` y `/autores/2` | Otra colección y uno de sus elementos |
| `/libros?autorId=2` | La colección, **filtrada**: los libros del autor 2 |
| `/autores/2/libros` | Ruta **anidada**: otra forma de pedir los libros del autor 2. Muchas APIs la ofrecen; la biblioteca del laboratorio no, y usa el filtro `?autorId=2` |

El verbo **no** va en la ruta: lo pone el método.

| Así no | Así sí |
|---|---|
| `GET /obtenerLibros` | `GET /libros` |
| `POST /crearLibro` | `POST /libros` |
| `GET /borrarLibro?id=1` | `DELETE /libros/1` |

Fíjate en la diferencia entre los dos tipos de datos que van en la URL:

- **Parámetros de ruta**, que forman parte del camino e **identifican** un recurso: el `1` de `/libros/1`.
- **Parámetros de consulta** (*query*), detrás del `?`, que **filtran, ordenan o ajustan** la respuesta: `?autorId=2&_sort=anio`.

---

## 3.3 Los métodos: leer, crear, cambiar y borrar

![CRUD y los métodos de HTTP](../img/crud-metodos.svg)

Las cuatro operaciones básicas con datos se conocen como **CRUD** (*Create, Read, Update, Delete*). Ya las conoces en SQL; en una API REST, cada una tiene su método:

| Operación | Método y ruta | Cuerpo de la petición | Respuesta típica | En SQL |
|---|---|---|---|---|
| **Leer** la colección | `GET /libros` | No | `200` y la lista | `SELECT * FROM libros` |
| **Leer** un elemento | `GET /libros/1` | No | `200` y el libro, o `404` | `SELECT ... WHERE id = 1` |
| **Crear** | `POST /libros` | El libro nuevo, sin `id` | `201 Created`, el libro con su `id` y la cabecera `Location` | `INSERT` |
| **Sustituir** entero | `PUT /libros/1` | El libro **completo** | `200` y el libro | `UPDATE` de todas las columnas |
| **Cambiar** una parte | `PATCH /libros/1` | Solo lo que cambia: `{"disponible": false}` | `200` y el libro | `UPDATE ... SET disponible = false` |
| **Borrar** | `DELETE /libros/1` | No | `200` o `204 No Content`, o `404` si no existe | `DELETE` |

La diferencia entre `PUT` y `PATCH` importa: `PUT` **sustituye** el recurso por lo que envías, así que si te dejas un campo, desaparece. `PATCH` solo **cambia** los campos que envías.

---

## 3.4 Métodos seguros e idempotentes

![Repetir una petición](../img/idempotencia.svg)

Dos propiedades de los métodos son muy útiles para saber qué pasa si una petición se repite, por ejemplo porque se cortó la conexión y no sabes si llegó:

- Un método es **seguro** si **no cambia nada** en el servidor: solo lee. `GET` es seguro.
- Un método es **idempotente** si **repetirlo deja el servidor igual** que hacerlo una vez. La respuesta puede cambiar (borrar dos veces da `404` la segunda), pero el estado final es el mismo.

| Método | ¿Seguro? | ¿Idempotente? | Si lo repites |
|---|---|---|---|
| `GET` | Sí | Sí | Lees lo mismo |
| `PUT` | No | Sí | El libro queda igual que tras la primera vez |
| `DELETE` | No | Sí | El libro sigue borrado |
| `PATCH` | No | Depende | `{"disponible": false}` es idempotente; "suma 1 a las copias", no |
| `POST` | No | **No** | **Creas otro libro** cada vez |

Por eso un `GET`, un `PUT` o un `DELETE` se pueden reintentar sin miedo, y un `POST`, no. Es lo que pasa cuando pulsas dos veces el botón de pagar de una tienda mal hecha: dos pedidos.

---

## 3.5 Pruébalo: la API de la biblioteca

El servicio `biblioteca` de tu laboratorio es una API REST **completa**, y no tiene ni una línea de código escrita por nosotros. Está hecha con [json-server](https://github.com/typicode/json-server), una herramienta muy usada para crear prototipos: lee un archivo JSON, `biblioteca/datos/db.json`, y crea una ruta para cada lista que contiene (`/libros`, `/autores` y `/mediciones`). Cuando escribes en la API, json-server guarda los cambios en ese archivo. **Ábrelo en VS Code** y tenlo a la vista mientras haces este apartado.

**Leer.** Prueba también estas URL en el navegador:

```bash
$ curl "http://localhost:3000/libros"
$ curl "http://localhost:3000/libros/1"
$ curl "http://localhost:3000/autores"
$ curl -i "http://localhost:3000/libros/99"
```

**Crear** un libro con `POST`: *El Aleph*, de Borges, que tiene el `id` 4 en `/autores`. No envías el `id` del libro: lo pone el servidor.

```bash
$ curl -i -X POST "http://localhost:3000/libros" \
    -H "Content-Type: application/json" \
    -d '{"titulo": "El Aleph", "autorId": 4, "anio": 1949, "genero": "cuentos", "disponible": true}'
```

```powershell
> curl.exe -i -X POST "http://localhost:3000/libros" `
    -H "Content-Type: application/json" -d "@ejemplos/aleph.json"
```

Mira la respuesta: `201 Created`, la cabecera `Location: http://localhost:3000/libros/9` y el libro con su `id`. Y mira `db.json`: *El Aleph* ya está al final de la lista de libros.

**Cambiar una parte** con `PATCH`: *El Aleph* está prestado.

```bash
$ curl -X PATCH "http://localhost:3000/libros/9" \
    -H "Content-Type: application/json" \
    -d '{"disponible": false}'
```

(En PowerShell: `-d "@ejemplos/prestado.json"`.)

**Sustituir** con `PUT`, y ver qué pasa si te dejas campos:

```bash
$ curl -X PUT "http://localhost:3000/libros/9" \
    -H "Content-Type: application/json" \
    -d '{"titulo": "El Aleph", "anio": 1949}'
```

(En PowerShell: `-d "@ejemplos/aleph-incompleto.json"`.)

La respuesta (y `db.json`) ya no tiene `autorId`, `genero` ni `disponible`: `PUT` ha sustituido el libro entero por lo que enviaste.

**Borrar** con `DELETE`, dos veces:

```bash
$ curl -i -X DELETE "http://localhost:3000/libros/9"
$ curl -i -X DELETE "http://localhost:3000/libros/9"
```

La primera responde `200` y la segunda, `404`: ya no existe. El estado final es el mismo (idempotente).

**Repetir un `POST`.** Ejecuta dos veces el `POST` de *El Aleph* y lista los libros: hay **dos** *El Aleph*, con `id` distintos. Así se ve que `POST` no es idempotente.

**Volver a empezar.** Cuando quieras recuperar los datos de partida:

```bash
$ cp biblioteca/db.inicial.json biblioteca/datos/db.json
$ docker compose restart biblioteca
```

json-server lee `db.json` al arrancar, así que hay que reiniciarlo para que vea el archivo nuevo. Por lo mismo, si cambias `db.json` a mano, reinicia el servicio.

---

## 3.6 Filtrar, ordenar y paginar

![Paginación](../img/paginacion.svg)

Una colección puede tener millones de elementos. Las APIs ofrecen **parámetros de consulta** para pedir solo lo que interesa. Con la biblioteca:

| Qué quieres | Petición |
|---|---|
| Los libros del autor 1 | `GET /libros?autorId=1` |
| Las novelas | `GET /libros?genero=novela` |
| Los libros publicados desde 1900 | `GET /libros?anio_gte=1900` |
| Ordenados del más nuevo al más antiguo | `GET /libros?_sort=anio&_order=desc` |
| Los que contienen "amor" en algún campo | `GET /libros?q=amor` |
| De 3 en 3: la primera página | `GET /libros?_page=1&_limit=3` |

Pruébalos con `curl` o en el navegador. En la paginación, mira las cabeceras:

```bash
$ curl -i "http://localhost:3000/libros?_page=1&_limit=3"
```

`X-Total-Count: 8` dice cuántos libros hay en total, y `Link` da las URL de la primera página (`first`), la siguiente (`next`) y la última (`last`). Un cliente recorre una colección grande pidiendo página tras página hasta que no hay `next`.

> **Los nombres de los parámetros los decide cada API.** `_page`, `_limit` o `_sort` son los de json-server. Otra API usará `page` y `per_page`, `offset` y `limit`, o un *cursor*. Las ideas son las mismas; los detalles están en su documentación.

---

## 3.7 La documentación de una API

Una API sin documentación es una carta de restaurante en blanco. Una buena documentación dice, para cada ruta:

- qué **método** usa y qué **parámetros** acepta (de ruta, de consulta y de cuerpo), con sus tipos y cuáles son obligatorios;
- qué **devuelve** cuando va bien y qué **errores** puede dar;
- cómo **autenticarse** y qué **límites de uso** tiene (capítulo 5).

Muchas APIs describen todo esto en un archivo con un formato estándar, **OpenAPI** (antes llamado *Swagger*). De ese archivo salen páginas de documentación interactiva, donde se puede probar cada ruta desde el navegador. Mira el ejemplo clásico, una tienda de mascotas ficticia: <https://petstore3.swagger.io/>. Despliega `GET /pet/findByStatus`, pulsa **Try it out** y luego **Execute**: verás la petición en `curl`, la URL, el código de estado y la respuesta.

Las APIs también tienen **versiones**. Cuando un cambio rompería a los clientes que ya existen, se publica una versión nueva (`/v2/...`) y se mantiene la antigua (`/v1/...`) un tiempo. Por eso la ruta de Open-Meteo empieza por `/v1`.

---

## 3.8 Opcional: la API delante de la base de datos

En el capítulo 1 viste que detrás de una API suele haber una base de datos. Puedes verlo funcionando: el laboratorio trae, como servicios opcionales, una base de datos PostgreSQL con una tabla `libros` y [PostgREST](https://postgrest.org/), una herramienta que convierte las tablas de PostgreSQL en una API REST. Están en el **perfil** `bd` de `compose.yaml`, así que solo arrancan si lo pides:

```bash
$ docker compose --profile bd up -d
```

Ahora la tabla es una API en el puerto 3001:

```bash
$ curl "http://localhost:3001/libros"
$ curl "http://localhost:3001/libros?select=titulo,anio&order=anio.desc"
$ curl "http://localhost:3001/libros?autor=eq.Carmen%20Laforet"
```

Inserta un libro **en la base de datos**, con SQL, y pídelo a la API:

```bash
$ docker compose exec db psql -U postgres -d biblioteca \
    -c "INSERT INTO libros (titulo, autor, anio) VALUES ('Rayuela', 'Julio Cortázar', 1963)"
$ curl "http://localhost:3001/libros?titulo=eq.Rayuela"
```

Y prueba a escribir a través de la API:

```bash
$ curl -i -X POST "http://localhost:3001/libros" \
    -H "Content-Type: application/json" \
    -d '{"titulo": "Ficciones", "autor": "Jorge Luis Borges"}'
```

(En PowerShell: `-d "@ejemplos/ficciones-postgrest.json"`.)

`401 Unauthorized`: la API solo deja **leer** a quien no se identifica. Es una de las razones para poner una API delante de los datos: decide quién puede hacer qué. La página <http://localhost:3001/> devuelve la descripción OpenAPI de esta API, generada a partir de las tablas.

Para pararlo todo, incluidos los servicios del perfil:

```bash
$ docker compose --profile bd down
```

---

## Retos

1. **Tu libro.** Crea con `POST` un libro de un autor que no esté en la biblioteca: primero crea el autor en `/autores` y usa su `id` en el libro. Comprueba con `GET /libros?autorId=...` que aparece.
2. **¿`PUT` o `PATCH`?** Para cada cambio, decide qué método usarías y pruébalo: marcar *Ficciones* como no disponible; corregir a la vez el título y el año de un libro; sustituir un libro por otro distinto.
3. **Recorre las páginas.** Pide los libros de 2 en 2. ¿Cuántas páginas hay? ¿Qué cabecera `Link` tiene la última página?
4. **Diseña las rutas.** Una API de una clínica veterinaria tiene clientes, mascotas y citas. Escribe el método y la ruta para: ver las mascotas de un cliente, pedir una cita, cambiar la hora de una cita y cancelarla.

**Punto de control 3:** has creado, cambiado y borrado un libro en la API de la biblioteca, has visto cada cambio en `db.json`, y sabes explicar por qué un `POST` repetido crea dos libros y un `DELETE` repetido no borra dos.

## Para saber más

- [Métodos de petición HTTP (MDN)](https://developer.mozilla.org/es/docs/Web/HTTP/Methods)
- [Qué es una API REST (Red Hat)](https://www.redhat.com/es/topics/api/what-is-a-rest-api)
- [La especificación OpenAPI](https://swagger.io/specification/)
- [json-server](https://github.com/typicode/json-server/tree/v0) y [PostgREST](https://docs.postgrest.org/)

---

Anterior: [2 · Cómo se comunican: HTTP](02_HTTP.md) · [Índice](../GUIA.md) · Siguiente: [4 · Tipos de APIs](04_Tipos_de_APIs.md)
