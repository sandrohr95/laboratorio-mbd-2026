# APIs · Qué son, cómo funcionan y cómo usarlas

> **Guía de laboratorio por capítulos.** Síguela en orden durante la clase, a la vez que las diapositivas. Cada capítulo combina teoría, figuras y pruebas sencillas sobre APIs que ya existen, y termina con un **punto de control**: si no lo superas, avisa antes de seguir.

**Material:** [diapositivas](https://sandrohr95.github.io/laboratorio-mbd-2026/slides/APIs_fundamentos.html) · [chuleta](CHEATSHEET.md) · [`ejercicios/laboratorio-apis/`](ejercicios/laboratorio-apis/)

![Los clientes hablan con la API, no con la base de datos](img/bd-api-clientes.svg)

## Qué vas a aprender

Ya sabes guardar datos y consultarlos en una base de datos. Pero las aplicaciones que usas cada día casi nunca hablan directamente con una base de datos: entre los datos y quien los usa hay una **API**, la puerta por la que unos programas piden cosas a otros. Cuando una app te enseña el tiempo, cuando pagas con el móvil o cuando entras en una web "con tu cuenta de Google", hay APIs trabajando.

En esta clase vas a entender **qué es una API y para qué sirve**, **cómo se comunican** los programas a través de la red (el protocolo HTTP), cómo se organiza una **API REST** y qué significan sus **métodos**, qué **otros tipos de APIs** existen, cómo se controla **quién** puede usarlas y **cuánto**, y cómo usarlas desde **Python**. Todo con ejemplos sencillos: APIs públicas de Internet y un pequeño laboratorio con APIs ya hechas, que arrancarás con Docker Compose. Hoy no vas a programar ninguna API: vas a aprender a entenderlas y a usarlas.

## Capítulos

| # | Capítulo | Qué aprendes |
|---|---|---|
| 1 | [Qué es una API](guia/01_Que_es_una_API.md) | Una API como contrato entre programas. Para qué sirven y dónde están en tu día a día. Por qué casi siempre hay una API delante de los datos. Tu primera llamada a una API |
| 2 | [Cómo se comunican: HTTP](guia/02_HTTP.md) | Cliente y servidor. La URL, el DNS y los puertos. La petición y la respuesta: método, cabeceras, cuerpo y código de estado. JSON. `curl` y el laboratorio |
| 3 | [REST: recursos y métodos](guia/03_REST.md) | Recursos y rutas. `GET`, `POST`, `PUT`, `PATCH` y `DELETE`. Métodos seguros e idempotentes. Filtrar, ordenar y paginar. La documentación. Tu propia API de una biblioteca |
| 4 | [Tipos de APIs](guia/04_Tipos_de_APIs.md) | Públicas, de socios y privadas. REST, SOAP, GraphQL y gRPC. Quién inicia la conversación: *polling*, *webhooks*, WebSockets y *streaming* |
| 5 | [Autenticación y límites](guia/05_Autenticacion_y_limites.md) | API *keys*, *tokens* y OAuth. Límites de uso. Buenas prácticas al usar una API |
| 6 | [Usar APIs desde Python](guia/06_Python.md) | De `curl` a `requests`: parámetros, JSON, errores, *timeouts* y peticiones que escriben. El notebook de la clase |
| 7 | [Práctica guiada](guia/07_Practica_guiada.md) | Del mundo a tu API: consultar una API pública y guardar los resultados en la tuya. `comprobar_practica.py` |

## Antes de empezar · Prepara el material

Trae el material nuevo y copia el laboratorio a tu zona de trabajo, **fuera** del repositorio del curso:

```bash
$ cd ~/proyectos/master/laboratorio-mbd-2026
$ git pull
$ cp -r sesiones/APIs_fundamentos/ejercicios/laboratorio-apis ~/proyectos/master/
$ cd ~/proyectos/master/laboratorio-apis
$ code .
```

```powershell
> cd ~\proyectos\master\laboratorio-mbd-2026
> git pull
> cp -r sesiones\APIs_fundamentos\ejercicios\laboratorio-apis ~\proyectos\master\
> cd ~\proyectos\master\laboratorio-apis
> code .
```

```text
laboratorio-apis/
├── compose.yaml          los servicios del laboratorio
├── biblioteca/           una API REST de una biblioteca, hecha con json-server
│   ├── Dockerfile
│   ├── db.inicial.json   los datos de partida, para volver a empezar
│   └── datos/db.json     los datos que sirve la API (cambian cuando escribes en ella)
├── bd/init.sql           la biblioteca en PostgreSQL (opcional, capítulo 3)
├── ejemplos/             cuerpos JSON listos para enviar con curl
├── requirements.txt      la biblioteca de Python para usar APIs: requests
├── notebooks/            el notebook del capítulo 6
└── practica/             la práctica guiada del capítulo 7
```

Abre **Docker Desktop** y descarga ya las imágenes, para no esperar después:

```bash
$ docker pull mccutchen/go-httpbin:2.26.0
$ docker pull node:22-alpine
$ docker pull postgres:17-alpine
$ docker pull postgrest/postgrest:v16.8
```

Y prepara el entorno virtual de Python (lo usarás en los capítulos 6 y 7):

```bash
$ python3 -m venv .venv
$ source .venv/bin/activate
$ pip install -r requirements.txt ipykernel
```

```powershell
> python -m venv .venv
> .venv\Scripts\activate
> pip install -r requirements.txt ipykernel
```

## Convenciones

- Los comandos que empiezan por `$` son para **bash/zsh** (macOS, Linux y WSL), y los que empiezan por `>`, para **PowerShell** (Windows). No copies el `$` ni el `>`. Cuando un comando es igual en los dos, solo aparece con `$`.
- **En PowerShell, escribe `curl.exe` en lugar de `curl`.** En algunas versiones, `curl` es otro comando con otras opciones.
- **Para enviar JSON en PowerShell, usa los archivos de `ejemplos/`.** Las comillas del JSON escrito en la línea de comandos dan problemas en PowerShell. Cuando un ejemplo lleve `-d '{...}'`, usa en su lugar el archivo que se indica, con `-d "@ejemplos/aleph.json"`. En bash/zsh también funciona.
- **Pon siempre la URL entre comillas** en `curl`: los caracteres `?` y `&` de las URL tienen un significado especial en la terminal.
- Los comandos largos se parten en varias líneas: en bash/zsh cada línea termina en `\`, y en PowerShell, en `` ` ``. También puedes escribirlos en una sola línea.
- Al final de cada capítulo hay preguntas de repaso o retos, y enlaces para saber más.

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `zsh: no matches found` al usar `curl` | La URL lleva `?` y no está entre comillas | `curl "http://localhost:8090/get?saludo=hola"` |
| `curl -i` da un error extraño en PowerShell | `curl` es otro comando | `curl.exe -i ...` |
| `Failed to connect to localhost port 3000` | El laboratorio no está en marcha | `docker compose up -d` en la carpeta `laboratorio-apis`, y `docker compose ps` |
| `port is already allocated` | Otro programa usa el puerto 3000, 3001 u 8090 | `docker ps` para ver cuál; páralo o cambia el puerto de **fuera** en `compose.yaml` (`"3002:3000"`) |
| La biblioteca tiene libros raros de tus pruebas | Has escrito en la API (para eso está) | Vuelve a los datos de partida: `cp biblioteca/db.inicial.json biblioteca/datos/db.json` y después `docker compose restart biblioteca` |
| Has cambiado `db.json` a mano y la API no lo ve | La biblioteca lee el archivo al arrancar | `docker compose restart biblioteca` |
| En PowerShell, `Unexpected token` o JSON inválido al enviar un cuerpo | Las comillas del JSON en la línea de comandos | Envía el archivo de `ejemplos/` que indica cada apartado: `-d "@ejemplos/aleph.json"` |
| La primera celda del notebook dice "No he podido reiniciar la biblioteca" | Docker Desktop está cerrado, o el notebook no encuentra el comando `docker` | Abre Docker Desktop y vuelve a ejecutar la celda, o haz `docker compose restart biblioteca` en la terminal |
| Una API pública no responde | Sin Internet, o la API está caída o limitando el uso | Prueba otra vez en un rato; los ejemplos con el laboratorio no necesitan Internet |
| El notebook no encuentra `requests` | El *kernel* no es el del proyecto | Elige el `.venv` arriba a la derecha (*Developer: Reload Window* si no aparece) |

## Para saber más

- [Una visión general de HTTP (MDN)](https://developer.mozilla.org/es/docs/Web/HTTP/Overview)
- [Qué es una API REST (Red Hat)](https://www.redhat.com/es/topics/api/what-is-a-rest-api)
- [Public APIs](https://github.com/public-apis/public-apis): una lista enorme de APIs públicas para practicar
