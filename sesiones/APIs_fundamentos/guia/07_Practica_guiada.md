# 7 · Práctica guiada: del mundo a tu API

Anterior: [6 · Usar APIs desde Python](06_Python.md) · [Índice](../GUIA.md)

Para terminar, vas a juntar todo lo que has visto: escribir en una API con `curl`, consultar una API pública desde Python y guardar lo que devuelve en la API de tu laboratorio. Es lo que hacen a diario muchos programas de datos: recoger información de servicios externos y guardarla donde se pueda consultar.

![La práctica guiada](../img/practica-flujo.svg)

La práctica tiene dos partes, y un comprobador que te dice cómo vas:

- **Parte A**, con `curl`: añades un autor y un libro a la biblioteca, cambias otro y borras otro.
- **Parte B**, con Python: completas `practica/tiempo_ciudades.py`, que pide a Open-Meteo el tiempo de tres ciudades y lo guarda en la colección `/mediciones` de la biblioteca.

---

## 7.1 Prepárate

Trabaja en la carpeta `laboratorio-apis`, con el laboratorio en marcha y el entorno virtual activado. Empieza con los datos de partida de la biblioteca:

```bash
$ docker compose up -d
$ cp biblioteca/db.inicial.json biblioteca/datos/db.json
$ docker compose restart biblioteca
```

Ejecuta el comprobador. Ahora mismo acierta muy poco, y es normal:

```bash
$ python3 practica/comprobar_practica.py
```

(En Windows: `python practica\comprobar_practica.py`).

```text
Parte A · La biblioteca, con curl
  [OK] La API de la biblioteca responde en localhost:3000
  [  ] Existe el autor Julio Cortázar
         Pista: POST /autores con {"nombre": "Julio Cortázar", "pais": "Argentina"} (paso A1)
  ...
2 de 11 comprobaciones correctas.
```

Puedes ejecutarlo tantas veces como quieras: cada fallo trae una pista.

---

## 7.2 Parte A: la biblioteca, con `curl`

**A1. Un autor nuevo.** Julio Cortázar no está en la biblioteca. Créalo con `POST /autores`:

```bash
$ curl -i -X POST "http://localhost:3000/autores" \
    -H "Content-Type: application/json" \
    -d '{"nombre": "Julio Cortázar", "pais": "Argentina"}'
```

(En PowerShell: `-d "@ejemplos/autor-cortazar.json"`.)

Mira la respuesta: ¿qué código de estado y qué `id` le ha dado la API?

**A2. Su libro.** Crea *Rayuela* (1963, novela, disponible) con `POST /libros`. El campo `autorId` tiene que ser el `id` que la API dio a Cortázar en el paso anterior. Escribe tú la petición. Si el `id` de Cortázar es 6, en PowerShell puedes usar `-d "@ejemplos/rayuela-cortazar.json"`; si es otro, cambia el número en ese archivo.

Compruébalo con un filtro: `GET /libros?autorId=...` con el `id` de Cortázar.

**A3. Un préstamo.** Se han llevado *Ficciones* (el libro 7). Márcalo como no disponible **sin perder el resto de sus datos**. ¿`PUT` o `PATCH`?

**A4. Una baja.** La biblioteca ya no tiene *Novelas ejemplares* (el libro 2). Bórralo, y comprueba que ahora `GET /libros/2` responde `404`.

Ejecuta el comprobador: las seis comprobaciones de la parte A deberían estar en `[OK]`.

> **Si te equivocas** (por ejemplo, creas dos *Rayuela* o usas `PUT` y pierdes campos), puedes borrar lo que sobre con `DELETE`, o volver a los datos de partida (apartado 7.1) y repetir la parte A.

---

## 7.3 Parte B: el tiempo de tres ciudades, con Python

Abre `practica/tiempo_ciudades.py`. Arriba están las direcciones de las dos APIs y las coordenadas de tres ciudades:

```python
OPEN_METEO = "https://api.open-meteo.com/v1/forecast"
LABORATORIO = "http://localhost:3000"
CIUDADES = {
    "Málaga": (36.72, -4.42),
    "Madrid": (40.42, -3.70),
    "Barcelona": (41.39, 2.17),
}
```

Debajo hay tres funciones por hacer, que ahora lanzan `NotImplementedError("TODO n")`, y la función `main()`, que ya está escrita y las usa: para cada ciudad, pide el tiempo y lo guarda; al final, lee las mediciones de Málaga.

**TODO 1 · `tiempo_actual(latitud, longitud)`.** Pide a Open-Meteo el tiempo actual en esas coordenadas, con estos parámetros:

| Parámetro | Valor |
|---|---|
| `latitude` | la latitud |
| `longitude` | la longitud |
| `current` | `"temperature_2m,wind_speed_10m"` (temperatura a 2 metros y viento a 10 metros) |

Antes de escribir el código, prueba la URL en el navegador o con `curl` y mira qué devuelve:

```bash
$ curl "https://api.open-meteo.com/v1/forecast?latitude=36.72&longitude=-4.42&current=temperature_2m,wind_speed_10m"
```

```json
{
  "latitude": 36.74015, "longitude": -4.4362974, "...": "...",
  "current_units": {"time": "iso8601", "interval": "seconds", "temperature_2m": "°C", "wind_speed_10m": "km/h"},
  "current": {"time": "2026-01-20T12:00", "interval": 900, "temperature_2m": 16.2, "wind_speed_10m": 7.9}
}
```

La función devuelve un diccionario con tres claves, sacadas de `"current"`:

```python
{"hora": "2026-01-20T12:00", "temperatura": 16.2, "viento": 7.9}
```

Y si Open-Meteo responde con un error (pruébalo con una latitud de 999), lanza `requests.HTTPError`. Una línea basta.

**TODO 2 · `guardar_medicion(ciudad, tiempo)`.** Guarda una medición en la API del laboratorio con `POST /mediciones`. El cuerpo es un JSON con la ciudad y las tres claves del tiempo:

```json
{"ciudad": "Málaga", "hora": "2026-01-20T12:00", "temperatura": 16.2, "viento": 7.9}
```

Devuelve la medición que responde la API, que ya trae su `id`. Si la API responde con un error, lanza `requests.HTTPError`.

> Para juntar la ciudad y el diccionario `tiempo` en uno solo: `{"ciudad": ciudad, **tiempo}`.

**TODO 3 · `mediciones_de(ciudad)`.** Devuelve la lista de mediciones guardadas de una ciudad, con `GET /mediciones` y el parámetro de consulta `ciudad`.

Cuando tengas las tres, ejecuta el programa:

```bash
$ python3 practica/tiempo_ciudades.py
```

```text
Málaga      16.2 °C  viento   7.9 km/h  → guardada con id 1
Madrid       9.1 °C  viento   4.0 km/h  → guardada con id 2
Barcelona   13.5 °C  viento  11.2 km/h  → guardada con id 3

Mediciones guardadas de Málaga:
  2026-01-20T12:00  16.2 °C
```

Tus números serán los del tiempo que haga cuando lo ejecutes. Mira también `biblioteca/datos/db.json`: la lista `"mediciones"` ya no está vacía. Abre en el navegador <http://localhost:3000/mediciones>: lo que has guardado ya se puede consultar por API, como cualquier otro dato de la biblioteca.

Ejecuta el comprobador:

```bash
$ python3 practica/comprobar_practica.py
```

```text
...
11 de 11 comprobaciones correctas.
Has consultado una API pública y has guardado sus datos en la tuya.
```

---

## Retos

1. **Otra ciudad.** Añade tu ciudad a `CIUDADES` (busca sus coordenadas en el buscador de la [documentación de Open-Meteo](https://open-meteo.com/en/docs)) y ejecuta el programa otra vez. ¿Cuántas mediciones de Málaga hay ahora?
2. **La humedad.** Pide también `relative_humidity_2m` y guárdala como `"humedad"` en cada medición. El comprobador lo detecta y te lo dice con un `[++]`.
3. **Consultas sobre tus datos.** Con la API de la biblioteca, sin Python: las mediciones ordenadas de la más calurosa a la más fría, y solo las que tienen más de 15 °C. Pista: `_sort`, `_order` y el sufijo `_gte` del capítulo 3.
4. **Sin repetir.** Cambia `main()` para que, antes de guardar, mire si ya hay una medición de esa ciudad a esa hora (con `GET /mediciones?ciudad=...&hora=...`) y no la guarde dos veces.

**Punto de control 7:** el comprobador dice `11 de 11`.

---

## Para terminar

Has recorrido el camino completo: qué es una API y para qué sirve, cómo viajan sus mensajes por HTTP, cómo se organizan con REST, qué otros estilos existen, cómo se protegen y cómo usarlas desde Python. Y has visto, con la biblioteca y PostgREST, que detrás de una API casi siempre hay una base de datos.

Hasta aquí has **usado** APIs que otros habían construido. El paso siguiente es **construir** la tuya: escribir con Python el programa que recibe las peticiones, valida los datos que llegan y responde.

---

Anterior: [6 · Usar APIs desde Python](06_Python.md) · [Índice](../GUIA.md)
