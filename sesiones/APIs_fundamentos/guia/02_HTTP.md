# 2 · Cómo se comunican: HTTP

Anterior: [1 · Qué es una API](01_Que_es_una_API.md) · [Índice](../GUIA.md) · Siguiente: [3 · REST: recursos y métodos](03_REST.md)

Una API web es un contrato, pero ¿cómo viajan las peticiones y las respuestas de un programa a otro? Casi todas las APIs web usan el mismo protocolo que tu navegador para cargar páginas: **HTTP** (*HyperText Transfer Protocol*). En este capítulo vas a ver de qué está hecho un mensaje HTTP y vas a enviarlos tú, con `curl`, a una API de tu laboratorio.

---

## 2.1 Cliente y servidor

![Cliente y servidor](../img/cliente-servidor.svg)

HTTP es una conversación por turnos y siempre empieza igual: el **cliente** envía una **petición** y el **servidor** contesta con una **respuesta**. Un mensaje de ida y otro de vuelta.

- El **servidor** es un programa que está siempre en marcha, **escuchando** en un puerto de una máquina, a la espera de peticiones. Puede atender a miles de clientes a la vez.
- El **cliente** es cualquier programa que envía peticiones: el navegador, `curl` en la terminal, un script de Python, una app del móvil u otro servidor.

El servidor nunca habla primero: si nadie le pregunta, no dice nada (en el capítulo 4 verás qué se hace cuando hace falta que el servidor avise).

---

## 2.2 La URL: a quién y qué se pide

![Las partes de una URL](../img/anatomia-url.svg)

Cada petición va dirigida a una **URL** (*Uniform Resource Locator*), que tiene varias partes:

| Parte | En el ejemplo | Qué dice |
|---|---|---|
| Esquema | `https` | El protocolo: `http`, o `https` si va cifrado |
| *Host* | `api.open-meteo.com` | La máquina: un nombre de dominio o una dirección IP |
| Puerto | `:443` (no se escribe) | El programa de esa máquina. Si no se escribe, es el 80 para `http` y el 443 para `https` |
| Ruta | `/v1/forecast` | **Qué** se pide dentro del servidor. Aquí, la versión 1 de la previsión |
| Parámetros | `?latitude=36.72&longitude=-4.42` | Detalles de la petición: empiezan con `?` y van en parejas `nombre=valor` separadas por `&` |

En tu laboratorio, la URL `http://localhost:3000/libros/1` tiene esquema `http`, *host* `localhost` (tu propio ordenador), puerto `3000`, y ruta `/libros/1`: el libro número 1.

Algunos caracteres no pueden ir tal cual en una URL. Un espacio, por ejemplo, se escribe `%20` o `+`, y una `á`, `%C3%A1`. Es la **codificación de URL**; los navegadores y las bibliotecas la hacen solas.

---

## 2.3 Del nombre a la máquina: DNS, IP y puertos

![El viaje de una petición](../img/camino-peticion.svg)

Las máquinas de una red se localizan por su **dirección IP**, un número como `188.40.99.226`. Como las personas recordamos mejor los nombres, existe el **DNS** (*Domain Name System*), la "guía telefónica" de Internet, que traduce nombres a direcciones IP. Pregúntaselo tú:

```bash
$ nslookup api.open-meteo.com
```

Una vez en la máquina, el **puerto** dice a qué programa va la petición: en una misma máquina puede haber un servidor web en el 443, una base de datos en el 5432 y una API en el 3000. Es lo mismo que haces en Docker con `-p 3000:3000` o con `ports` en Compose: el puerto de **fuera** es el que usan los clientes.

`localhost` es un nombre especial que significa "esta misma máquina" (la dirección `127.0.0.1`). Las peticiones a `localhost` no salen de tu ordenador.

---

## 2.4 Petición y respuesta

![Una petición y una respuesta HTTP](../img/peticion-respuesta.svg)

Los mensajes de HTTP son **texto** y tienen siempre tres partes:

| Parte | En la petición | En la respuesta |
|---|---|---|
| **Línea inicial** | El **método** (qué quieres hacer), la ruta y la versión: `GET /libros/1 HTTP/1.1` | La versión y el **código de estado** (cómo ha ido): `HTTP/1.1 200 OK` |
| **Cabeceras** | Información sobre la petición, en líneas `Nombre: valor` | Información sobre la respuesta |
| **Cuerpo** (separado por una línea en blanco) | Opcional: los datos que envías, por ejemplo un libro nuevo | Lo que pediste, casi siempre en JSON |

### Los métodos

El **método** es el verbo de la petición. Los dos más comunes son **`GET`**, para **leer** algo, y **`POST`**, para **enviar** datos al servidor. Hay más (`PUT`, `PATCH`, `DELETE`...): los verás con calma en el capítulo 3. Cuando escribes una URL en el navegador, siempre hace un `GET`.

### Las cabeceras

Son metadatos: no son lo que pides, sino información **sobre** el mensaje. Algunas que verás a menudo:

| Cabecera | Va en | Para qué |
|---|---|---|
| `Host` | Petición | A qué dominio va (una misma IP puede servir varios) |
| `User-Agent` | Petición | Qué programa hace la petición (`curl/8.7.1`, un navegador, `python-requests/2.34.2`...) |
| `Accept` | Petición | Qué formatos acepta el cliente en la respuesta (`application/json`) |
| `Content-Type` | Las dos | En qué formato va el cuerpo (`application/json`, `text/html`...) |
| `Content-Length` | Las dos | Cuántos bytes ocupa el cuerpo |
| `Authorization` | Petición | Las credenciales: quién eres (capítulo 5) |
| `Location` | Respuesta | Dónde está lo que se acaba de crear |
| `Retry-After` | Respuesta | Cuántos segundos esperar antes de volver a intentarlo |

### El cuerpo y el formato JSON

El cuerpo puede llevar cualquier cosa (una página HTML, una imagen...), pero las APIs usan casi siempre **JSON** (*JavaScript Object Notation*): texto con una estructura muy parecida a los diccionarios y las listas de Python.

```json
{
  "id": 1,
  "titulo": "Don Quijote de la Mancha",
  "anio": 1605,
  "disponible": true,
  "generos": ["novela", "clásico"],
  "editorial": null
}
```

| JSON | Python |
|---|---|
| objeto `{"clave": valor}` | `dict` |
| lista `[1, 2, 3]` | `list` |
| texto `"hola"` (siempre con comillas dobles) | `str` |
| número `1605`, `4.5` | `int`, `float` |
| `true`, `false` | `True`, `False` |
| `null` | `None` |

Antes de JSON se usaba mucho **XML**, más largo (`<libro><titulo>Don Quijote</titulo></libro>`). Lo verás todavía en APIs antiguas (capítulo 4).

---

## 2.5 Los códigos de estado

![Los códigos de estado HTTP](../img/codigos-estado.svg)

Cada respuesta empieza con un número de tres cifras que dice, de un vistazo, cómo ha ido. La primera cifra es la **familia**:

| Familia | Significa | Los más comunes |
|---|---|---|
| **1xx** | Información (casi nunca los verás) | `101 Switching Protocols` |
| **2xx** | **Ha ido bien** | `200 OK`, `201 Created` (se ha creado algo), `204 No Content` (hecho, sin nada que devolver) |
| **3xx** | **Está en otro sitio**: vuelve a pedirlo en otra dirección | `301 Moved Permanently`, `304 Not Modified` (no ha cambiado desde la última vez) |
| **4xx** | **El error es del cliente**: algo está mal en tu petición | `400 Bad Request` (petición mal formada), `401 Unauthorized` (no sé quién eres), `403 Forbidden` (sé quién eres, pero no puedes), `404 Not Found` (no existe), `405 Method Not Allowed`, `422 Unprocessable Content` (los datos no son válidos), `429 Too Many Requests` (demasiadas peticiones) |
| **5xx** | **El error es del servidor**: tu petición estaba bien | `500 Internal Server Error` (el servidor ha fallado), `502 Bad Gateway`, `503 Service Unavailable` (saturado o en mantenimiento) |

Una regla práctica: ante un **4xx**, repetir la petición no sirve de nada, hay que **cambiarla**. Ante algunos **5xx**, como un `503`, vale la pena **esperar y volver a intentarlo**.

---

## 2.6 Sin memoria y cifrado

**HTTP no tiene memoria** (es *stateless*): cada petición es independiente y el servidor no recuerda las anteriores. Por eso cada petición tiene que llevar **todo** lo que el servidor necesita para responderla, incluido quién eres. Las webs "recuerdan" que has iniciado sesión porque el navegador envía una cabecera con una *cookie* o un *token* en **cada** petición.

**HTTPS** es HTTP **cifrado** con TLS: los mensajes son exactamente los mismos, pero viajan protegidos para que nadie en el camino (la wifi de una cafetería, tu proveedor de Internet) pueda leerlos ni cambiarlos. Es lo que indica el candado del navegador. Cualquier API que maneje datos personales o credenciales tiene que usar HTTPS. En tu laboratorio usarás `http` porque las peticiones no salen de tu ordenador.

---

## 2.7 Arranca el laboratorio

El laboratorio trae dos APIs ya hechas. Arráncalas desde la carpeta `laboratorio-apis`:

```bash
$ docker compose up -d --build
$ docker compose ps
```

La primera vez tarda un poco: Docker construye la imagen de la biblioteca.

| Servicio | URL | Qué es |
|---|---|---|
| `httpbin` | <http://localhost:8090> | Una API pensada para aprender y probar: te devuelve **tu propia petición**, para que veas qué llega al servidor. Es un proyecto conocido, [httpbin](https://httpbin.org/), que también está público en Internet |
| `biblioteca` | <http://localhost:3000> | La API de una biblioteca, con libros y autores. La usarás en el capítulo 3 |

Abre <http://localhost:8090> en el navegador: es la página de httpbin, con la lista de todo lo que se le puede pedir.

---

## 2.8 Pruébalo con `curl`

`curl` hace peticiones HTTP desde la terminal. Viene instalado en macOS, en Linux y en Windows 10 y 11 (en PowerShell, escribe `curl.exe`).

**Una petición `GET`.** httpbin te devuelve en JSON lo que ha recibido: los parámetros (`args`), las cabeceras que ha enviado `curl` y desde dónde llega la petición:

```bash
$ curl "http://localhost:8090/get?saludo=hola&curso=master"
```

Verás algo así (resumido):

```json
{
  "args": {"curso": ["master"], "saludo": ["hola"]},
  "headers": {"Accept": ["*/*"], "Host": ["localhost:8090"], "User-Agent": ["curl/8.21.0"]},
  "method": "GET",
  "url": "http://localhost:8090/get?saludo=hola&curso=master"
}
```

Cada valor viene dentro de una lista (`["hola"]`) porque en HTTP un mismo parámetro o una misma cabecera pueden aparecer varias veces: `?genero=novela&genero=teatro`.

**Ver la respuesta completa.** Con `-i`, `curl` muestra también la línea inicial y las cabeceras de la respuesta:

```bash
$ curl -i "http://localhost:8090/get?saludo=hola"
```

**Ver la conversación entera.** Con `-v` (*verbose*), las líneas que empiezan por `>` son la **petición** que envía `curl` y las que empiezan por `<`, la **respuesta**. Compáralo con la figura del apartado 2.4:

```bash
$ curl -v "http://localhost:8090/headers"
```

**Enviar una cabecera.** Con `-H`:

```bash
$ curl "http://localhost:8090/headers" -H "Accept-Language: es"
```

**Los códigos de estado.** La ruta `/status/` de httpbin responde con el código que le pidas. Mira la primera línea de cada respuesta:

```bash
$ curl -i "http://localhost:8090/status/404"
$ curl -i "http://localhost:8090/status/503"
$ curl -i "http://localhost:8090/status/418"
```

(El `418 I'm a teapot`, "soy una tetera", es una broma que acabó en el estándar.)

**Enviar datos con `POST`.** `-X` elige el método, `-H` indica que el cuerpo es JSON y `-d` lleva el cuerpo. httpbin te devuelve lo que ha recibido, ya interpretado, en el campo `json`:

```bash
$ curl -X POST "http://localhost:8090/post" \
    -H "Content-Type: application/json" \
    -d '{"titulo": "Rayuela", "anio": 1963}'
```

En PowerShell, envía el cuerpo desde un archivo: `-d "@ejemplos/libro-httpbin.json"` (la `@` le dice a `curl` que lea el cuerpo de ese archivo).

**Una respuesta que tarda.** `/delay/3` tarda tres segundos en responder. Con `--max-time 2`, `curl` deja de esperar a los dos segundos. Es un ***timeout***: un límite de espera que todo cliente debería poner (`curl` termina con el código de error 28):

```bash
$ curl --max-time 2 "http://localhost:8090/delay/3"
```

**Y una API pública.** Lo mismo funciona con cualquier API de Internet. Mira las cabeceras de Open-Meteo:

```bash
$ curl -i "https://api.open-meteo.com/v1/forecast?latitude=36.72&longitude=-4.42&current=temperature_2m"
```

### Otras herramientas

| Herramienta | Para qué |
|---|---|
| El navegador | Peticiones `GET` sencillas, escribiendo la URL |
| Las herramientas de desarrollo (`F12`, pestaña **Red**) | Ver las peticiones que hace una web |
| `curl` | Cualquier petición, desde la terminal. Está en todas partes y la documentación de muchas APIs da sus ejemplos con `curl` |
| [Bruno](https://www.usebruno.com/), [Postman](https://www.postman.com/), [Hoppscotch](https://hoppscotch.io/) | Programas con ventanas para preparar peticiones, guardarlas en colecciones y repetirlas. Hoppscotch funciona en el navegador, sin instalar nada |
| Python (`requests`) | Peticiones desde un programa (capítulo 6) |

---

## Retos

1. **Tu `User-Agent`.** Abre <http://localhost:8090/user-agent> en el navegador y con `curl`. ¿Qué dice cada uno? ¿Por qué crees que algunos servidores responden distinto según el `User-Agent`?
2. **Una redirección.** Prueba `curl -i "http://localhost:8090/redirect-to?url=/get"`. ¿Qué código y qué cabecera `Location` recibes? Repite con `-L`: `curl` sigue la redirección solo.
3. **JSON a mano.** Escribe en JSON los datos de un libro que te guste, con título, año, una lista de géneros y si está disponible. Envíalo a `http://localhost:8090/post` y comprueba que el campo `json` de la respuesta lo ha interpretado bien.

**Punto de control 2:** el laboratorio está en marcha, y sabes señalar en la salida de `curl -v` la línea inicial, las cabeceras y el cuerpo de la petición y de la respuesta.

## Para saber más

- [Una visión general de HTTP (MDN)](https://developer.mozilla.org/es/docs/Web/HTTP/Overview)
- [Los códigos de estado HTTP (MDN)](https://developer.mozilla.org/es/docs/Web/HTTP/Status)
- [El manual de `curl`](https://curl.se/docs/tutorial.html)
- [Introducción a JSON](https://www.json.org/json-es.html)

---

Anterior: [1 · Qué es una API](01_Que_es_una_API.md) · [Índice](../GUIA.md) · Siguiente: [3 · REST: recursos y métodos](03_REST.md)
