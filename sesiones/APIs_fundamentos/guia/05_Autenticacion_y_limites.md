# 5 · Autenticación y límites

Anterior: [4 · Tipos de APIs](04_Tipos_de_APIs.md) · [Índice](../GUIA.md) · Siguiente: [6 · Usar APIs desde Python](06_Python.md)

Una API abierta a cualquiera, sin control, sería un problema: cualquiera podría leer datos privados, cambiar lo que no debe o saturar el servidor con millones de peticiones. En este capítulo vas a ver cómo sabe una API **quién** le habla y cómo limita **cuánto** se la usa.

---

## 5.1 Quién eres: claves y *tokens*

![Tres formas de identificarse ante una API](../img/autenticacion.svg)

Hay que distinguir dos preguntas:

- **Autenticación**: ¿quién eres?
- **Autorización**: ¿qué puedes hacer?

Los dos códigos de error de HTTP corresponden a esas preguntas: **`401 Unauthorized`** significa "no sé quién eres" (falta la credencial o no es válida), y **`403 Forbidden`**, "sé quién eres, pero no tienes permiso".

| Forma | Cómo se envía | Para qué | Ejemplos |
|---|---|---|---|
| **Sin autenticación** | Nada | Datos públicos, con límites por dirección IP | Open-Meteo, la API de Rick and Morty |
| **API *key*** (clave) | En un parámetro (`?api_key=...`) o, mejor, en una cabecera (`X-API-Key: ...`) | Identifica **a la aplicación** que llama: sirve para contar su uso, limitarlo o cobrarlo | Muchas APIs de datos abiertos, como la de AEMET; servicios de mapas |
| ***Token* Bearer** | En la cabecera `Authorization: Bearer <token>` | Identifica a un **usuario** o a una aplicación con unos **permisos** concretos. Suele **caducar** | La API de GitHub, las APIs de modelos de inteligencia artificial |

Un *token* a menudo es un **JWT** (*JSON Web Token*): un texto largo como `eyJhbGciOi...` que lleva dentro, firmados, quién eres y hasta cuándo vale. El servidor comprueba la firma y sabe que nadie lo ha falsificado.

> **Una clave o un *token* son como una contraseña.** Quien los tenga puede usar la API en tu nombre, y gastar tu cuota o tu dinero. Nunca los escribas en el código ni los subas a Git: guárdalos en un archivo `.env` que esté en el `.gitignore`, o en una variable de entorno. Si se te escapa uno, **revócalo** enseguida en la web del servicio y crea otro.

---

## 5.2 OAuth: "Entrar con Google"

![OAuth 2.0 simplificado](../img/oauth.svg)

¿Cómo puede una web de reservas saber tu nombre y tu correo de Google **sin que le des tu contraseña de Google**? Con **OAuth 2.0**, el estándar que hay detrás de los botones "Entrar con Google", "con Apple" o "con GitHub":

1. La web de reservas te **redirige** a Google.
2. Inicias sesión **en Google**, no en la web de reservas, y Google te pregunta si aceptas compartir tu nombre y tu correo.
3. Si aceptas, Google te devuelve a la web de reservas con un **código** de un solo uso.
4. La web de reservas cambia ese código por un ***token*** en la API de Google.
5. Con el *token*, la web de reservas pide a la API de Google tu nombre y tu correo. **Solo eso**: el *token* da permiso para lo que aceptaste y nada más.

La web de reservas nunca ve tu contraseña, y puedes retirarle el permiso cuando quieras desde tu cuenta de Google. Es la misma idea que da acceso a tus cuentas a una aplicación financiera en la banca abierta.

---

## 5.3 Límites de uso

![Límites de uso](../img/limites-uso.svg)

Casi todas las APIs ponen un **límite de uso** (*rate limit*): un número máximo de peticiones por minuto, por hora o por día, para cada clave o cada dirección IP. Sirve para repartir el servidor de forma justa, para protegerlo de abusos y, en las APIs de pago, para cobrar por niveles.

Las APIs suelen decir cómo vas con unas cabeceras en cada respuesta:

| Cabecera | Qué dice |
|---|---|
| `X-RateLimit-Limit` | Cuántas peticiones puedes hacer en el periodo |
| `X-RateLimit-Remaining` | Cuántas te quedan |
| `X-RateLimit-Reset` | Cuándo se reinicia el contador (a menudo, en segundos desde 1970) |

Si te pasas, recibes un **`429 Too Many Requests`** (algunas APIs usan un `403`), a veces con una cabecera `Retry-After` que dice cuánto esperar.

---

## 5.4 Pruébalo

**Un *token* en el laboratorio.** La ruta `/bearer` de httpbin exige una cabecera `Authorization` con un *token* (cualquiera le vale, es para practicar):

```bash
$ curl -i "http://localhost:8090/bearer"
$ curl -i "http://localhost:8090/bearer" -H "Authorization: Bearer mi-token-de-prueba"
```

Sin *token*, `401` y la cabecera `WWW-Authenticate: Bearer`, que dice cómo hay que identificarse. Con él, `200`.

**Los límites de GitHub.** La API de GitHub permite **60 peticiones por hora** a quien no se identifica, contadas por dirección IP. Mira las cabeceras:

```bash
$ curl -i "https://api.github.com/users/octocat"
```

Busca las cabeceras `x-ratelimit-*`. Si toda la clase sale a Internet por la misma conexión, compartís la misma IP y, por tanto, las mismas 60 peticiones: puede que lleguéis al límite en directo y veáis el error.

Ahora haz la misma petición **identificado**. La herramienta `gh` usa el *token* de tu cuenta de GitHub, el mismo con el que subes tus repositorios:

```bash
$ gh api users/octocat -i
```

`X-Ratelimit-Limit: 5000`: identificado, el límite es mucho mayor. (Si `gh` dice que no has iniciado sesión, ejecuta antes `gh auth login`).

**Una API que pide clave.** Mira cómo se registra uno para obtener una clave en una API pública real, por ejemplo [AEMET OpenData](https://opendata.aemet.es/centrodedescargas/altaUsuario): te piden un correo y te envían la clave. No hace falta que lo hagas ahora.

---

## 5.5 Buenas prácticas al usar una API

1. **Lee la documentación y las condiciones de uso**: qué puedes hacer con los datos, si puedes guardarlos o publicarlos, y cuántas peticiones puedes hacer.
2. **Guarda las claves y los *tokens* fuera del código**, en un `.env` que no se sube a Git.
3. **Pon siempre un *timeout***: no dejes un programa esperando para siempre una respuesta que no llega.
4. **Comprueba el código de estado** antes de usar la respuesta: un `404` o un `500` también traen un cuerpo, pero no el que esperas.
5. **Respeta los límites**: no hagas peticiones en un bucle sin pausa, y guarda lo que ya has descargado en lugar de pedirlo otra vez.
6. **Reintenta solo lo que tiene sentido**: un `503` o un `429`, esperando un poco (y lo que diga `Retry-After`); un `400` o un `404`, nunca, porque volverá a fallar igual.
7. **Cuidado con los datos personales**: si una API te da datos de personas, la normativa de protección de datos se aplica también a lo que hagas con ellos.

---

## Preguntas de repaso

1. Una petición responde `401` y otra `403`. ¿Qué ha pasado en cada caso? ¿Qué harías para arreglarlo?
2. ¿Por qué es más seguro "Entrar con Google" que crear una contraseña nueva en cada web? ¿Qué ve la web de tu contraseña de Google?
3. Has subido por error tu clave de una API a un repositorio público de GitHub y la has borrado en el commit siguiente. ¿Está a salvo? ¿Qué debes hacer?
4. Tu programa recibe un `429` con `Retry-After: 30`. ¿Qué debería hacer?

**Punto de control 5:** has visto el `401` y el `200` de `/bearer`, y las cabeceras de límite de uso de GitHub sin identificarte y con `gh`.

## Para saber más

- [Autenticación HTTP (MDN)](https://developer.mozilla.org/es/docs/Web/HTTP/Authentication)
- [OAuth 2.0 explicado de forma sencilla](https://aaronparecki.com/oauth-2-simplified/)
- [Límites de uso de la API de GitHub](https://docs.github.com/es/rest/using-the-rest-api/rate-limits-for-the-rest-api)
- [OWASP: los diez riesgos de seguridad más importantes en APIs](https://owasp.org/API-Security/)

---

Anterior: [4 · Tipos de APIs](04_Tipos_de_APIs.md) · [Índice](../GUIA.md) · Siguiente: [6 · Usar APIs desde Python](06_Python.md)
