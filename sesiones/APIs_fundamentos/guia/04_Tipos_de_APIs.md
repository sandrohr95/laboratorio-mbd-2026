# 4 · Tipos de APIs

Anterior: [3 · REST: recursos y métodos](03_REST.md) · [Índice](../GUIA.md) · Siguiente: [5 · Autenticación y límites](05_Autenticacion_y_limites.md)

REST es la forma más común de hacer una API web, pero no la única. En este capítulo vas a ver cómo se clasifican las APIs según **quién puede usarlas**, según **su estilo** (REST, SOAP, GraphQL y gRPC) y según **quién inicia la conversación**. No hace falta dominarlos todos: basta con reconocerlos y saber cuándo se usa cada uno.

---

## 4.1 Según quién puede usarlas

![Tipos de API según quién puede usarlas](../img/acceso-apis.svg)

| Tipo | Quién la usa | Ejemplos |
|---|---|---|
| **Pública** o abierta | Cualquiera. A veces hay que registrarse para obtener una clave, y suele tener límites de uso | Open-Meteo, los datos abiertos de una administración, la API de GitHub |
| **De socios** (*partners*) | Empresas con un acuerdo o un contrato | Una web de viajes que vende los vuelos de una aerolínea; las aplicaciones financieras que acceden a tu banco con tu permiso (banca abierta) |
| **Privada** o interna | Solo programas de la propia organización | En una tienda online, el servicio de pedidos pregunta al de inventario si queda stock; la app del móvil habla con el servidor de la empresa |

La mayoría de las APIs del mundo son **privadas**: no las ves, pero son las que hacen funcionar por dentro cualquier aplicación grande, dividida en muchos servicios pequeños que se hablan por API (los **microservicios**).

---

## 4.2 Según su estilo: REST, SOAP, GraphQL y gRPC

![Cuatro estilos de API](../img/estilos-api.svg)

| | REST | SOAP | GraphQL | gRPC |
|---|---|---|---|---|
| **Idea** | Recursos con su URL y los métodos de HTTP | Mensajes XML con un formato muy estricto, el "sobre" | Una sola URL; el cliente escribe una **consulta** con los campos exactos que quiere | Llamar a una **función** de otro programa como si fuera local |
| **Formato** | JSON, normalmente | XML | JSON | Binario (*Protocol Buffers*), sobre HTTP/2 |
| **Contrato** | Documentación, a menudo OpenAPI | Un archivo WSDL, obligatorio | Un esquema con todos los tipos y campos | Un archivo `.proto` |
| **Ventajas** | Sencilla, universal, fácil de probar con un navegador o `curl` | Muy formal: transacciones, seguridad y validación incluidas en el estándar | Sin datos de más ni de menos; una petición en lugar de varias | Muy rápida y compacta |
| **Dónde la verás** | Casi todas las APIs web públicas | Banca, administraciones y sistemas antiguos de empresa | Aplicaciones con muchas pantallas distintas; GitHub y Shopify la ofrecen | Entre los servicios internos de una empresa |

Así se ve una petición de cada estilo para pedir el título del libro 1:

**REST.** El método y la ruta dicen lo que quieres; la respuesta trae el libro entero.

```http
GET /libros/1
```

**SOAP.** Un `POST` con un "sobre" XML que describe la operación:

```xml
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <ObtenerLibro>
      <id>1</id>
    </ObtenerLibro>
  </soap:Body>
</soap:Envelope>
```

**GraphQL.** Un `POST` a la única ruta, `/graphql`, con una consulta que dice **qué campos** quieres:

```graphql
{
  libro(id: 1) {
    titulo
  }
}
```

**gRPC.** Desde el código, se llama a una función que se ejecuta en otro servidor: `ObtenerLibro(id=1)`. Lo que viaja no es texto, sino bytes.

---

## 4.3 Pruébalo: REST frente a GraphQL

![El mismo dato por REST y por GraphQL](../img/rest-vs-graphql.svg)

La [API de Rick and Morty](https://rickandmortyapi.com/) es pública, gratuita y ofrece los mismos datos de las dos formas. Pide el personaje 1 por **REST**:

```bash
$ curl "https://rickandmortyapi.com/api/character/1"
```

Recibes **todos** sus campos: nombre, especie, género, origen, ubicación, imagen... y la lista de las URL de los **51 episodios** en que aparece. Unos 2700 bytes, aunque solo quisieras el nombre. Y si quisieras los títulos de esos episodios, tendrías que hacer otra petición por cada uno.

Ahora pide **solo el nombre y la especie** por **GraphQL**:

```bash
$ curl -X POST "https://rickandmortyapi.com/graphql" \
    -H "Content-Type: application/json" \
    -d '{"query": "{ character(id: 1) { name species } }"}'
```

(En PowerShell: `-d "@ejemplos/graphql-personaje.json"`.)

```json
{"data": {"character": {"name": "Rick Sanchez", "species": "Human"}}}
```

Exactamente lo que pediste. Cambia la consulta para pedir también el nombre de su origen y los títulos de sus episodios, en **una sola** petición:

```text
{ character(id: 1) { name species origin { name } episode { name } } }
```

| | REST | GraphQL |
|---|---|---|
| Rutas | Una por recurso (`/character/1`, `/episode/1`...) | Una sola (`/graphql`) |
| Qué devuelve | Lo que el servidor decide, siempre lo mismo | Lo que pide el cliente |
| Para datos relacionados | Varias peticiones | Una consulta |
| Para empezar | Más sencilla | Hay que aprender su lenguaje de consultas |

---

## 4.4 Quién inicia la conversación

![Petición y respuesta, sondeo, webhook y WebSocket](../img/patrones-comunicacion.svg)

En HTTP, el cliente pregunta y el servidor responde. Pero, ¿y si es el servidor el que tiene algo que contar? Por ejemplo, "tu pago se ha confirmado" o "ha llegado un mensaje nuevo". Hay cuatro formas de resolverlo:

| Patrón | Cómo funciona | Ejemplo |
|---|---|---|
| **Petición y respuesta** | El cliente pregunta cuando lo necesita | Consultar el tiempo |
| **Sondeo** (*polling*) | El cliente pregunta cada poco tiempo: "¿hay algo nuevo?". Casi siempre la respuesta es "no": se gastan muchas peticiones | Una página que comprueba cada 30 segundos si ha terminado un proceso |
| ***Webhook*** | El cliente le da al servidor **una URL suya**. Cuando pasa algo, **el servidor hace una petición** (normalmente un `POST`) a esa URL. Es una "API al revés" | La pasarela de pagos avisa a la tienda de que un pago se ha confirmado; GitHub avisa a un servicio cada vez que alguien sube código |
| **WebSocket** | Se abre una conexión que **se queda abierta**, y los dos lados envían mensajes cuando quieren | Chats, cotizaciones en directo, juegos en línea, documentos que editan varias personas a la vez |

Hay una variante más que verás a menudo: el ***streaming*** de la respuesta (por ejemplo, con *server-sent events*). La petición es normal, pero el servidor envía la respuesta **por trozos**, según la va generando. Es lo que hacen los asistentes de inteligencia artificial cuando el texto aparece palabra a palabra.

### Pruébalo: recibe un *webhook*

Para recibir un *webhook* hace falta una URL pública que escuche. [webhook.site](https://webhook.site/) te da una al momento, y te enseña en pantalla cada petición que le llega:

1. Abre <https://webhook.site/>. Arriba verás **tu URL única**, del estilo `https://webhook.site/1a2b3c...`. Cópiala.
2. Haz de "servicio que avisa": envía a esa URL lo que enviaría una pasarela de pagos al confirmar un pago.

   ```bash
   $ curl -X POST "https://webhook.site/TU-IDENTIFICADOR" \
       -H "Content-Type: application/json" \
       -d '{"evento": "pago_confirmado", "pedido": 1234, "importe": 59.90}'
   ```

   (En PowerShell: `-d "@ejemplos/webhook-pago.json"`.)
3. Mira la página: la petición aparece sola, con su método, sus cabeceras y su cuerpo. Así es como un servicio real recibe los avisos de otro.

> No envíes a webhook.site datos personales ni nada que no quieras que vea un tercero: es un servicio público. Si responde `429` (*Request limit exceeded*), es que la clase, que sale a Internet por la misma conexión, ha superado su límite de uso gratuito: sigue la demostración en la pantalla del profesor. Es otro ejemplo de lo que verás en el capítulo 5.

---

## 4.5 Cómo elegir

| Necesitas... | Lo habitual |
|---|---|
| Una API pública, fácil de usar desde cualquier lenguaje | **REST** |
| Que muchas aplicaciones distintas pidan datos relacionados, cada una los suyos | **GraphQL** |
| Que dos servicios internos se hablen muy rápido y muchas veces | **gRPC** |
| Integrarte con un banco o una administración que ya la tiene | La que te den, a menudo **SOAP** |
| Enterarte de algo en cuanto pasa, sin preguntar | ***Webhooks*** |
| Intercambiar mensajes continuamente, en los dos sentidos | **WebSocket** |

En la práctica, empezarás casi siempre por REST.

---

## Preguntas de repaso

1. ¿Qué tipo de API (pública, de socios o privada) usa la app de tu banco para enseñarte el saldo? ¿Y una app de finanzas de otra empresa que reúne las cuentas de varios bancos?
2. ¿Qué problema de REST resuelve GraphQL? ¿Qué le cuesta a cambio?
3. Una tienda online quiere saber cuándo se ha confirmado cada pago. ¿Por qué es mejor un *webhook* que preguntar a la pasarela cada pocos segundos?
4. ¿Qué patrón usarías para un chat? ¿Y para descargar los datos de ayer cada noche?

**Punto de control 4:** has pedido el mismo personaje por REST y por GraphQL y sabes explicar la diferencia, y has recibido un *webhook* en webhook.site.

## Para saber más

- [GraphQL: introducción oficial](https://graphql.org/learn/)
- [gRPC: qué es](https://grpc.io/docs/what-is-grpc/introduction/)
- [WebSockets (MDN)](https://developer.mozilla.org/es/docs/Web/API/WebSockets_API)
- [Qué es un *webhook* (Red Hat)](https://www.redhat.com/es/topics/automation/what-is-a-webhook)

---

Anterior: [3 · REST: recursos y métodos](03_REST.md) · [Índice](../GUIA.md) · Siguiente: [5 · Autenticación y límites](05_Autenticacion_y_limites.md)
