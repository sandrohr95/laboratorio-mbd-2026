# Chuleta · APIs

## Qué es una API

**API** (*Application Programming Interface*): el contrato que dice cómo puede un programa pedirle cosas a otro. Una **API web** es la que se usa a través de la red con **HTTP**. El **cliente** pide y el **servidor** responde.

## Anatomía de una URL

```text
https://api.open-meteo.com:443/v1/forecast?latitude=36.72&longitude=-4.42
└─┬─┘   └───────┬────────┘ └┬┘└────┬─────┘ └─────────────┬──────────────┘
esquema       host       puerto  ruta     parámetros de consulta (query)
```

`localhost` (`127.0.0.1`) es tu propio ordenador. Por defecto, `http` usa el puerto 80 y `https`, el 443.

## Petición y respuesta

```http
GET /libros/1 HTTP/1.1              ← método, ruta y versión
Host: localhost:3000                ← cabeceras
Accept: application/json
                                    ← línea en blanco
                                    ← cuerpo (vacío en un GET)
```

```http
HTTP/1.1 200 OK                     ← versión, código y frase
Content-Type: application/json      ← cabeceras

{"id": 1, "titulo": "Don Quijote de la Mancha", ...}   ← cuerpo
```

## Métodos (REST)

| Método | Para | Ejemplo | Cuerpo | ¿Seguro? | ¿Idempotente? |
|---|---|---|---|---|---|
| `GET` | Leer | `GET /libros`, `GET /libros/1` | No | Sí | Sí |
| `POST` | Crear | `POST /libros` | Sí | No | **No** |
| `PUT` | Sustituir entero | `PUT /libros/1` | Sí, completo | No | Sí |
| `PATCH` | Cambiar una parte | `PATCH /libros/1` | Sí, solo lo que cambia | No | Depende |
| `DELETE` | Borrar | `DELETE /libros/1` | No | No | Sí |

Rutas con **sustantivos en plural** (`/libros`, `/libros/1`); el verbo lo pone el método.

## Códigos de estado

| Código | Significa |
|---|---|
| `200 OK` | Todo bien |
| `201 Created` | Creado (tras un `POST`); la cabecera `Location` dice dónde |
| `204 No Content` | Bien, sin cuerpo |
| `301`, `302` | Está en otra URL (cabecera `Location`) |
| `400 Bad Request` | La petición está mal: revisa lo que envías |
| `401 Unauthorized` | Falta la credencial o no es válida |
| `403 Forbidden` | Te conoce, pero no tienes permiso |
| `404 Not Found` | No existe |
| `429 Too Many Requests` | Has pasado el límite de uso: espera (`Retry-After`) |
| `500 Internal Server Error` | Fallo del servidor |
| `503 Service Unavailable` | El servidor no puede atender ahora: reintenta más tarde |

**4xx**: el problema es tuyo, no reintentes igual. **5xx**: el problema es del servidor, puedes reintentar más tarde.

## Cabeceras habituales

| Cabecera | Para |
|---|---|
| `Content-Type: application/json` | Qué formato tiene el cuerpo que envío o recibo |
| `Accept: application/json` | Qué formato quiero recibir |
| `Authorization: Bearer <token>` | Quién soy |
| `X-API-Key: <clave>` | Mi clave (el nombre cambia según la API) |
| `User-Agent` | Qué programa hace la petición |
| `X-Total-Count`, `Link` | Cuántos elementos hay y dónde están las otras páginas |
| `X-RateLimit-Remaining`, `Retry-After` | Cuántas peticiones me quedan y cuánto esperar |

## `curl`

```bash
curl "URL"                                   # GET; pon siempre la URL entre comillas
curl -i "URL"                                # con el código y las cabeceras de la respuesta
curl -v "URL"                                # toda la conversación (> lo que envías, < lo que recibes)
curl -L "URL"                                # sigue las redirecciones
curl --max-time 5 "URL"                      # no esperes más de 5 segundos
curl -H "Authorization: Bearer abc" "URL"    # con una cabecera
curl -X POST "URL" -H "Content-Type: application/json" -d '{"titulo": "Nada"}'
curl -X POST "URL" -H "Content-Type: application/json" -d "@archivo.json"   # el cuerpo, desde un archivo
curl -X PATCH "URL/1" -H "Content-Type: application/json" -d '{"disponible": false}'
curl -X DELETE "URL/1"
```

En PowerShell, escribe `curl.exe` (no `curl`) y envía los JSON desde un archivo.

## `requests` (Python)

```python
import requests

r = requests.get(url, params={"ciudad": "Málaga"}, headers={"Accept-Language": "es"}, timeout=10)
r.status_code          # 200
r.headers              # las cabeceras (un diccionario)
r.text                 # el cuerpo, como texto
r.json()               # el cuerpo, convertido en diccionarios y listas
r.raise_for_status()   # lanza requests.HTTPError si el código es 4xx o 5xx
r.links                # las URL de la cabecera Link: r.links["next"]["url"]

requests.post(url, json={"titulo": "Nada"}, timeout=10)     # json= pone la cabecera Content-Type
requests.put(url, json={...}, timeout=10)
requests.patch(url, json={"disponible": False}, timeout=10)
requests.delete(url, timeout=10)
```

| Si... | `requests`... |
|---|---|
| No hay respuesta | lanza `requests.ConnectionError` o `requests.Timeout` |
| Hay respuesta de error | no lanza nada: mira `r.status_code` o llama a `r.raise_for_status()` |

## Tipos de APIs

| Según el acceso | Según el estilo | Según quién inicia |
|---|---|---|
| **Pública**: cualquiera | **REST**: recursos y métodos HTTP, JSON | **Petición y respuesta**: el cliente pregunta |
| **De socios**: con acuerdo | **SOAP**: mensajes XML estrictos | **Sondeo**: el cliente pregunta cada poco |
| **Privada**: solo dentro de la organización | **GraphQL**: una URL, el cliente elige los campos | ***Webhook***: el servidor avisa a una URL tuya |
| | **gRPC**: llamar funciones remotas, binario | **WebSocket**: conexión abierta, en los dos sentidos |

## Autenticación

| Forma | Cómo |
|---|---|
| API *key* | `X-API-Key: ...` o `?api_key=...` |
| *Token* Bearer | `Authorization: Bearer ...` |
| OAuth 2.0 | "Entrar con Google": te da un *token* con permisos concretos, sin dar tu contraseña |

Las claves y los *tokens*, en un `.env` que esté en el `.gitignore`. Nunca en el código.

## El laboratorio

```bash
docker compose up -d                       # httpbin (8090) y biblioteca (3000)
docker compose --profile bd up -d          # además, PostgreSQL y PostgREST (3001)
docker compose ps
docker compose logs biblioteca
docker compose --profile bd down           # pararlo todo

cp biblioteca/db.inicial.json biblioteca/datos/db.json   # datos de partida de la biblioteca...
docker compose restart biblioteca                       # ...y reiniciar para que los lea
```

| Servicio | URL | Qué es |
|---|---|---|
| httpbin | <http://localhost:8090> | Responde contando lo que le has enviado: para practicar HTTP |
| biblioteca | <http://localhost:3000> | API REST de libros, autores y mediciones (json-server) |
| PostgREST | <http://localhost:3001> | La tabla `libros` de PostgreSQL, como API (perfil `bd`) |

Filtros de la biblioteca: `?autorId=1`, `?anio_gte=1900`, `?q=amor`, `?_sort=anio&_order=desc`, `?_page=1&_limit=3`.

## APIs públicas para practicar

| API | URL de ejemplo |
|---|---|
| Open-Meteo (tiempo) | `https://api.open-meteo.com/v1/forecast?latitude=36.72&longitude=-4.42&current=temperature_2m` |
| Rick and Morty (REST y GraphQL) | `https://rickandmortyapi.com/api/character/1` y `https://rickandmortyapi.com/graphql` |
| GitHub | `https://api.github.com/users/octocat` |
| PokéAPI | `https://pokeapi.co/api/v2/pokemon/pikachu` |
| JSONPlaceholder (datos falsos) | `https://jsonplaceholder.typicode.com/posts/1` |
| httpbin | `https://httpbin.org/get` |
| Datos abiertos de España | <https://datos.gob.es/es/apidata> |
