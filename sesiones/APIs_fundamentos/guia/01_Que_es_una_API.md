# 1 · Qué es una API

[Índice](../GUIA.md) · Siguiente: [2 · Cómo se comunican: HTTP](02_HTTP.md)

Antes de escribir un solo comando, vamos a entender qué es una API, para qué sirve y por qué está en casi todo lo que usas. Al final del capítulo harás tu primera llamada a una API real, con el navegador.

---

## 1.1 Programas que hablan con programas

**API** son las siglas de *Application Programming Interface*, "interfaz de programación de aplicaciones". Una **interfaz** es la parte de un sistema con la que se interactúa desde fuera. Las personas usamos **interfaces gráficas**, con botones, menús y formularios. Los programas usan **APIs**.

Una API es un **contrato** entre dos programas. Dice:

- **qué se puede pedir** (por ejemplo, "el tiempo que hace en unas coordenadas", "los libros de un autor" o "cobra 20 euros a esta tarjeta");
- **cómo hay que pedirlo** (a qué dirección, con qué datos y en qué formato);
- **qué se recibe a cambio**, tanto si todo va bien como si algo falla.

Al programa que pide se le llama **cliente**, y al que responde, **servidor**. El cliente no necesita saber **cómo** está hecho el servidor por dentro: en qué lenguaje está escrito, qué base de datos usa o en qué máquina se ejecuta. Le basta con conocer el contrato. Y el servidor puede cambiar todo eso sin que el cliente se entere, siempre que respete el contrato.

---

## 1.2 Una analogía: la carta y el camarero

![Una API es como el camarero de un restaurante](../img/api-restaurante.svg)

En un restaurante no entras en la cocina a prepararte la comida. Miras la **carta**, se lo pides al **camarero** y él te trae el plato. Lo que pasa en la cocina no es asunto tuyo.

| En el restaurante | Con una API |
|---|---|
| Tú, que pides | El **cliente**: tu programa, una app, un notebook |
| La carta: qué se puede pedir y cómo | La **documentación** de la API: qué peticiones acepta y qué devuelve |
| El camarero, que lleva y trae | La **API** |
| La cocina y la despensa | El **servidor** y sus datos |
| "No nos queda pescado" | Un **error** bien explicado |

La analogía enseña tres ideas que verás una y otra vez:

1. **No hace falta saber cocinar** para comer bien: no hace falta saber cómo está hecho un servicio para usarlo.
2. **Solo se puede pedir lo que está en la carta**: la API decide qué se puede hacer y qué no. Por ejemplo, no te deja borrar datos ajenos.
3. **La cocina puede cambiar** (otro cocinero, otro horno) sin cambiar la carta: el servidor puede cambiar por dentro sin romper a sus clientes.

---

## 1.3 API es una palabra muy amplia

![Tres niveles de API](../img/niveles-api.svg)

Llevas tiempo usando APIs sin llamarlas así:

- **La API de una biblioteca de Python.** Cuando escribes `math.sqrt(16)`, usas la API del módulo `math`: sabes cómo se llama la función, qué recibe y qué devuelve (`4.0`), pero no cómo calcula la raíz.
- **La API del sistema operativo.** Cuando Python abre un archivo con `open()`, le pide al sistema operativo que lo lea del disco. Tu programa no sabe nada del disco: usa la API del sistema.
- **Una API web.** Un programa pide algo a **otro ordenador** a través de la red, con unas reglas comunes (el protocolo **HTTP**, que verás en el capítulo 2), y recibe la respuesta en un formato de texto, casi siempre **JSON**.

En los tres casos hay un contrato entre dos programas. Lo que cambia es **dónde** está el otro programa: en tu mismo proceso, en el sistema operativo o al otro lado de la red. **En esta clase hablamos de APIs web**, y cuando decimos "una API" nos referimos a ellas.

> **Curiosidad: ya has usado una API web.** Cuando escribes `docker ps`, el programa `docker` no hace el trabajo: le pide la lista de contenedores al **Docker Engine** a través de su API, y te muestra la respuesta bonita. La terminal es solo un cliente.

---

## 1.4 Para qué sirven

| Para qué | Ejemplo |
|---|---|
| **Reutilizar** lo que otros ya han hecho bien | Una tienda online no programa su propio sistema de pagos ni su propio mapa: usa las APIs de quien se dedica a eso |
| **Integrar** sistemas distintos | La web de una aerolínea consulta los asientos libres en el sistema de reservas, que está hecho en otro lenguaje y en otra empresa |
| **Compartir datos** de forma controlada | Las administraciones publican datos abiertos (meteorología, transporte, calidad del aire) para que cualquiera los use |
| **Separar** la aplicación de quien la usa | Un mismo servidor atiende a la web, a la app del móvil y a la del reloj: las tres usan la misma API |
| **Automatizar** | Un programa hace en segundos lo que a mano serían cientos de clics: descargar datos cada noche, publicar resultados, avisar si algo falla |
| **Hacer negocio** | Muchas empresas venden el acceso a su API y cobran por cada petición: servicios de pago, de envío de mensajes o de modelos de inteligencia artificial |

---

## 1.5 Las APIs en el día a día

![Las APIs en la vida diaria](../img/api-sociedad.svg)

Gran parte de lo que pasa en tu móvil son APIs hablando entre sí:

- **El tiempo.** La app no mide la temperatura: se la pide a la API de un servicio meteorológico, como la de AEMET o la de Open-Meteo.
- **Pagos.** Al pagar en una tienda online, la tienda pide el cobro a la API de una pasarela de pagos o de un banco, y recibe "aceptado" o "rechazado". En la Unión Europea, la normativa de **banca abierta** (la directiva PSD2) obliga a los bancos a ofrecer APIs para que otras aplicaciones, con tu permiso, puedan consultar tus cuentas o iniciar pagos.
- **Identidad.** "Entrar con Google" o "Entrar con Apple" son APIs: la web pregunta a Google quién eres, sin ver nunca tu contraseña (lo verás en el capítulo 5).
- **Mapas y rutas.** Una app de reparto pide a la API de un servicio de mapas la ruta y el tiempo estimado.
- **Transporte y datos abiertos.** Muchos ayuntamientos y empresas de transporte publican APIs con los horarios y la posición de los autobuses en tiempo real. El catálogo de datos abiertos de España, [datos.gob.es](https://datos.gob.es/), tiene su propia API.
- **Inteligencia artificial.** Los asistentes de IA integrados en otras aplicaciones funcionan llamando a la API de un modelo de lenguaje: la aplicación envía el texto y recibe la respuesta.
- **Objetos conectados.** El termostato, el reloj o la báscula envían sus datos a la API de su fabricante, y la app del móvil los consulta en otra API.

---

## 1.6 Los datos detrás de una API

![Los clientes hablan con la API, no con la base de datos](../img/bd-api-clientes.svg)

Detrás de casi todas esas APIs hay una **base de datos**: el catálogo de una tienda, las cuentas de un banco, los horarios de los autobuses. Ya sabes guardar datos y consultarlos con SQL o con una base de datos NoSQL. Entonces, ¿por qué no dejar que cada aplicación se conecte directamente a la base de datos?

| Si cada cliente se conecta a la base de datos | Si hay una API delante |
|---|---|
| Hay que repartir el usuario y la contraseña de la base de datos a cada aplicación, incluso a la del móvil de cada cliente | Solo la API conoce las credenciales de la base de datos |
| Cualquier cliente puede leer o borrar lo que quiera | La API decide qué puede hacer cada uno (**permisos**) y comprueba los datos antes de guardarlos (**validación**) |
| Si cambia una tabla, se rompen todas las aplicaciones | La API mantiene el **contrato** aunque la base de datos cambie por dentro |
| Cada cliente necesita la biblioteca de esa base de datos concreta | Todos hablan el mismo idioma: **HTTP y JSON**, desde cualquier lenguaje |
| Nadie controla cuánto se usa | La API puede poner **límites** y **registrar** quién pide qué |

Por eso las APIs son el paso natural después de las bases de datos: **son la puerta por la que el resto del mundo llega a los datos**. En el capítulo 3 lo verás con tus propios ojos: una tabla de PostgreSQL convertida en una API.

---

## 1.7 Pruébalo: tu primera llamada a una API

No necesitas nada más que el navegador. Abre esta dirección:

<https://api.open-meteo.com/v1/forecast?latitude=36.72&longitude=-4.42&current=temperature_2m,wind_speed_10m>

Acabas de hacer una **petición** a la API de [Open-Meteo](https://open-meteo.com/), un servicio meteorológico abierto, y has recibido una **respuesta** en formato JSON. Algo parecido a esto (Firefox y Chrome tienen una opción para verla ordenada, *Dar formato* o *Pretty print*):

```json
{
  "latitude": 36.74015,
  "longitude": -4.4362974,
  "timezone": "GMT",
  "elevation": 20.0,
  "current_units": {"time": "iso8601", "interval": "seconds", "temperature_2m": "°C", "wind_speed_10m": "km/h"},
  "current": {"time": "2026-01-20T12:00", "interval": 900, "temperature_2m": 15.1, "wind_speed_10m": 4.3}
}
```

La API ha ajustado las coordenadas al punto más cercano de su rejilla, y te dice las **unidades** de cada valor en `current_units`.

Fíjate en la dirección: después del `?` van los **parámetros**, en parejas `nombre=valor` separadas por `&`. Son lo que le pides a la API:

1. Cambia `latitude` y `longitude` por las coordenadas de tu ciudad (búscalas en un mapa) y recarga.
2. Añade `&hourly=temperature_2m` al final: la respuesta trae ahora la previsión hora a hora.
3. Escribe mal un parámetro, por ejemplo `latitude=abc`. La API no se rompe: te responde con un **error** que explica qué está mal: `{"reason": "Invalid value: Cannot initialize Float from invalid String value abc", "error": true}`.

Todo lo que puedes pedir está en su **documentación**, la "carta" de la API: <https://open-meteo.com/en/docs>.

### Las APIs escondidas en una web

Las páginas web modernas también funcionan así: el navegador descarga la página y, después, va pidiendo datos a una o varias APIs. Puedes verlo:

1. Abre <https://open-meteo.com/en/docs>.
2. Abre las **herramientas de desarrollo** del navegador: `F12`, o clic derecho → **Inspeccionar**. Ve a la pestaña **Red** (*Network*) y elige el filtro **Fetch/XHR**, que deja solo las peticiones a APIs.
3. Cambia la ciudad o una variable en el formulario de la página y mira cómo aparecen peticiones nuevas a `api.open-meteo.com`. Pulsa en una y mira la pestaña **Respuesta** (*Response*): es el mismo JSON que has visto antes. La gráfica de la página se dibuja con esos datos.

---

## Preguntas de repaso

1. Explica con tus palabras qué es una API a alguien que no sabe programar.
2. En la analogía del restaurante, ¿qué sería un error `"No nos queda pescado"`? ¿Y pedir algo que no está en la carta?
3. Di tres APIs que hayas usado hoy sin darte cuenta.
4. Una empresa quiere que la app de sus clientes consulte el saldo de sus cuentas. ¿Por qué no debería conectarse la app directamente a la base de datos del banco?

**Punto de control 1:** has hecho tu primera petición a Open-Meteo con las coordenadas de tu ciudad, y has visto en las herramientas de desarrollo las peticiones que hace una web a una API.

## Para saber más

- [Qué es una API (AWS)](https://aws.amazon.com/es/what-is/api/)
- [La documentación de Open-Meteo](https://open-meteo.com/en/docs)
- [El catálogo de datos abiertos de España y su API](https://datos.gob.es/es/apidata)

---

[Índice](../GUIA.md) · Siguiente: [2 · Cómo se comunican: HTTP](02_HTTP.md)
