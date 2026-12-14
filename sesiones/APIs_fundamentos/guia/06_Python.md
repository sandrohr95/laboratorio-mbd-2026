# 6 · Usar APIs desde Python

Anterior: [5 · Autenticación y límites](05_Autenticacion_y_limites.md) · [Índice](../GUIA.md) · Siguiente: [7 · Práctica guiada](07_Practica_guiada.md)

El navegador y `curl` sirven para explorar una API y entenderla. Para usarla de verdad (descargar datos cada día, juntar varias fuentes o guardar lo que llega en una base de datos) se escribe un programa. En Python, la biblioteca más usada para hablar con APIs es [`requests`](https://requests.readthedocs.io/).

---

## 6.1 De `curl` a `requests`

![De curl a requests](../img/curl-requests.svg)

Todo lo que has hecho con `curl` tiene su equivalente en `requests`. La petición que viaja por la red es la misma: solo cambia la forma de escribirla.

| Quieres... | `curl` | `requests` |
|---|---|---|
| Leer | `curl URL` | `r = requests.get(URL, timeout=10)` |
| Con parámetros de consulta | `curl "URL?ciudad=Málaga"` | `requests.get(URL, params={"ciudad": "Málaga"})` |
| Con una cabecera | `-H "Authorization: Bearer abc"` | `headers={"Authorization": "Bearer abc"}` |
| Enviar JSON | `-X POST -H "Content-Type: application/json" -d '{...}'` | `requests.post(URL, json={...})` |
| Otros métodos | `-X PUT`, `-X PATCH`, `-X DELETE` | `requests.put`, `requests.patch`, `requests.delete` |
| No esperar para siempre | `--max-time 10` | `timeout=10` |
| Ver el código | `curl -i` | `r.status_code` |
| Ver las cabeceras | `curl -i` | `r.headers` |
| Leer el cuerpo | Lo escribe en pantalla | `r.text` (texto) o `r.json()` (diccionarios y listas) |

Un programa completo, con la petición a Open-Meteo del capítulo 1:

```python
import requests

r = requests.get(
    "https://api.open-meteo.com/v1/forecast",
    params={"latitude": 36.72, "longitude": -4.42, "current": "temperature_2m"},
    timeout=10,
)
r.raise_for_status()                    # si el código es 4xx o 5xx, lanza una excepción
datos = r.json()                        # el JSON, convertido en un diccionario
print(datos["current"]["temperature_2m"])
```

---

## 6.2 Cuando algo va mal

Hay dos clases de fallo muy distintas, y `requests` las trata de forma distinta:

| Qué pasa | Ejemplo | Qué hace `requests` |
|---|---|---|
| **No llega respuesta** | El servidor está apagado, no hay Internet, tarda más que el `timeout` | Lanza una excepción: `requests.ConnectionError` o `requests.Timeout` |
| **Llega una respuesta de error** | `404`, `401`, `429`, `500` | Nada. Es una respuesta normal, con su código. Tienes que mirar `r.status_code` o llamar a `r.raise_for_status()`, que lanza `requests.HTTPError` |

Un error frecuente es usar `r.json()` sin mirar antes el código: si la respuesta era un `404`, el JSON no es el que esperabas (o no es JSON), y el programa falla más adelante, en un sitio que no tiene nada que ver.

---

## 6.3 Pruébalo: el notebook

En `notebooks/apis_python.ipynb` tienes un notebook con explicaciones y siete ejercicios cortos contra las APIs del laboratorio y Open-Meteo. Cada ejercicio tiene una celda de comprobación: si aparece `Correcto`, lo tienes.

1. Con el laboratorio en marcha (`docker compose up -d`), abre la carpeta `laboratorio-apis` en VS Code y, dentro, `notebooks/apis_python.ipynb`.
2. Arriba a la derecha, en **Select Kernel**, elige el entorno virtual `.venv` de la carpeta.
3. Ejecuta las celdas en orden con `Shift+Intro`.

La primera celda deja la biblioteca con sus datos de partida, así que los cambios que hayas hecho en los capítulos anteriores se pierden.

| Ejercicio | Qué practicas |
|---|---|
| 1 | Leer una colección con `get` y recorrer el JSON |
| 2 | Filtrar con `params=` |
| 3 | Una API pública: la temperatura de tu ciudad en Open-Meteo |
| 4 | Tratar el `404` y los demás errores |
| 5 | Crear, cambiar y borrar con `post`, `patch` y `delete` |
| 6 | Enviar un *token* en la cabecera `Authorization` |
| 7 | Recorrer una colección por páginas con `r.links` |

---

## 6.4 Otras formas de usar una API desde Python

| Herramienta | Cuándo |
|---|---|
| [`httpx`](https://www.python-httpx.org/) | Casi igual que `requests`, pero también permite hacer muchas peticiones a la vez (programación asíncrona) |
| Una biblioteca del propio servicio (un *SDK*) | Muchas APIs grandes publican la suya: `PyGithub` para GitHub, `boto3` para Amazon Web Services, `openai` o `anthropic` para modelos de lenguaje. Por dentro, hacen peticiones HTTP como las tuyas |
| `pandas.read_json(URL)` o `pandas.read_csv(URL)` | Si la API devuelve directamente una tabla, sin autenticación |

---

## Preguntas de repaso

1. ¿Qué diferencia hay entre `r.text` y `r.json()`?
2. Una petición devuelve `404`. ¿Lanza `requests` una excepción? ¿Y si el servidor está apagado?
3. ¿Por qué es mejor `params={"ciudad": "Málaga"}` que escribir `?ciudad=Málaga` en la URL a mano?
4. ¿Qué pasa si haces una petición sin `timeout` y el servidor no contesta nunca?

**Punto de control 6:** las celdas de comprobación de los siete ejercicios del notebook dicen `Correcto`.

## Para saber más

- [La guía rápida de `requests`](https://requests.readthedocs.io/en/latest/user/quickstart/)
- [`httpx`](https://www.python-httpx.org/)

---

Anterior: [5 · Autenticación y límites](05_Autenticacion_y_limites.md) · [Índice](../GUIA.md) · Siguiente: [7 · Práctica guiada](07_Practica_guiada.md)
