"""Comprueba la práctica guiada «Del mundo a tu API».

Ejecútalo desde la carpeta laboratorio-apis, con el laboratorio en marcha
(docker compose up -d) y el entorno virtual activado:
    python3 practica/comprobar_practica.py        (en Windows: python practica\\comprobar_practica.py)

Puedes ejecutarlo tantas veces como quieras. La parte A mira el estado de la
API de la biblioteca; la parte B prueba tus funciones (necesita Internet para
Open-Meteo) y borra lo que crea para probarlas.
"""
import sys
import traceback
from pathlib import Path

try:
    import requests
except ImportError:
    sys.exit("Falta requests. Activa el entorno virtual y ejecuta: pip install -r requirements.txt")

LABORATORIO = "http://localhost:3000"
aciertos = 0
total = 0


def comprobar(descripcion: str, prueba, pista: str = "") -> bool:
    """Ejecuta prueba() y muestra [OK] si devuelve True. Un error cuenta como fallo."""
    global aciertos, total
    total += 1
    try:
        ok = bool(prueba())
        error = ""
    except NotImplementedError as e:
        ok, error = False, f"aún sin hacer ({e})"
    except Exception as e:
        ok = False
        ultima = traceback.extract_tb(e.__traceback__)[-1]
        donde = f" (tiempo_ciudades.py, línea {ultima.lineno})" if Path(ultima.filename).name == "tiempo_ciudades.py" else ""
        error = f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}{donde}"
    aciertos += ok
    print(f"  [{'OK' if ok else '  '}] {descripcion}")
    if not ok:
        if error:
            print(f"         Error: {error}")
        if pista:
            print(f"         Pista: {pista}")
    return ok


def get(ruta: str, **params):
    return requests.get(f"{LABORATORIO}{ruta}", params=params, timeout=5)


# ------------------------------------------------------------------ A · curl
print("Parte A · La biblioteca, con curl")
en_marcha = comprobar("La API de la biblioteca responde en localhost:3000",
                      lambda: get("/libros").status_code == 200,
                      "docker compose up -d, desde la carpeta laboratorio-apis")


def autor_cortazar():
    autores = get("/autores", nombre="Julio Cortázar").json()
    return autores[0] if autores else None


def libro(titulo):
    libros = get("/libros", titulo=titulo).json()
    return libros[0] if libros else None


if en_marcha:
    comprobar("Existe el autor Julio Cortázar", lambda: autor_cortazar() is not None,
              "POST /autores con {\"nombre\": \"Julio Cortázar\", \"pais\": \"Argentina\"} (paso A1)")
    comprobar("Existe Rayuela, de 1963, con el autorId de Julio Cortázar",
              lambda: (r := libro("Rayuela")) is not None and (a := autor_cortazar()) is not None
              and r.get("autorId") == a["id"] and r.get("anio") == 1963,
              "POST /libros con el id que devolvió la API al crear el autor (paso A2). "
              "Si hay más de una Rayuela, borra las que sobren con DELETE")
    comprobar("Ficciones está marcado como no disponible, y conserva el resto de sus datos",
              lambda: (f := libro("Ficciones")) is not None and f.get("disponible") is False
              and f.get("anio") == 1944 and f.get("genero") == "cuentos",
              "PATCH /libros/7 con {\"disponible\": false} (paso A3). Si usaste PUT y perdiste campos, "
              "vuelve a los datos de partida (apartado 7.1 de la guía) y repite la parte A")
    comprobar("Novelas ejemplares ya no está en la biblioteca", lambda: get("/libros/2").status_code == 404,
              "DELETE /libros/2 (paso A4)")
    comprobar("Los otros seis libros de partida siguen ahí",
              lambda: all(get(f"/libros/{i}").status_code == 200 for i in (1, 3, 4, 5, 6, 8)),
              "has borrado o cambiado algún libro de más: vuelve a los datos de partida (apartado 7.1 de la guía) y repite la parte A")
else:
    total += 5
    print("         (sin la API no se pueden hacer las 5 comprobaciones siguientes de esta parte)")

# ------------------------------------------------------------------ B · Python
print("\nParte B · El programa de Python")
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import tiempo_ciudades as t
except Exception:
    print("No se puede importar practica/tiempo_ciudades.py. Este es el error:\n")
    traceback.print_exc()
    sys.exit(1)


def prueba_tiempo():
    tiempo = t.tiempo_actual(36.72, -4.42)
    return (isinstance(tiempo, dict) and {"hora", "temperatura", "viento"} <= set(tiempo)
            and isinstance(tiempo["hora"], str) and isinstance(tiempo["temperatura"], (int, float))
            and isinstance(tiempo["viento"], (int, float)))


def prueba_error():
    try:
        t.tiempo_actual(999, 0)
    except requests.HTTPError:
        return True
    return False


comprobar("tiempo_actual() devuelve la hora, la temperatura y el viento de Open-Meteo", prueba_tiempo,
          "params con latitude, longitude y current=\"temperature_2m,wind_speed_10m\"; "
          "los datos están en r.json()[\"current\"]. Necesita Internet")
comprobar("tiempo_actual() lanza requests.HTTPError si Open-Meteo responde con un error (latitud 999)",
          prueba_error, "llama a r.raise_for_status() antes de usar la respuesta")


def prueba_guardar():
    tiempo = {"hora": "2026-01-01T12:00", "temperatura": 20.5, "viento": 3.0}
    creada = t.guardar_medicion("Comprobación", tiempo)
    try:
        guardada = get(f"/mediciones/{creada['id']}").json()
        return guardada == {"ciudad": "Comprobación", **tiempo, "id": creada["id"]}
    finally:
        requests.delete(f"{LABORATORIO}/mediciones/{creada['id']}", timeout=5)


def prueba_filtrar():
    tiempo = {"hora": "2026-01-01T12:00", "temperatura": 1.0, "viento": 1.0}
    creadas = [requests.post(f"{LABORATORIO}/mediciones", json={"ciudad": c, **tiempo}, timeout=5).json()
               for c in ("Comprobación A", "Comprobación A", "Comprobación B")]
    try:
        resultado = t.mediciones_de("Comprobación A")
        return isinstance(resultado, list) and len(resultado) == 2 and all(m["ciudad"] == "Comprobación A" for m in resultado)
    finally:
        for m in creadas:
            requests.delete(f"{LABORATORIO}/mediciones/{m['id']}", timeout=5)


if en_marcha:
    comprobar("guardar_medicion() guarda la ciudad y el tiempo con POST /mediciones", prueba_guardar,
              "requests.post(..., json={\"ciudad\": ciudad, **tiempo}) y devuelve r.json()")
    comprobar("mediciones_de() devuelve solo las mediciones de esa ciudad", prueba_filtrar,
              "requests.get(..., params={\"ciudad\": ciudad}) y devuelve r.json()")
    comprobar("Has ejecutado el programa: hay mediciones de Málaga, Madrid y Barcelona",
              lambda: all(get("/mediciones", ciudad=c).json() for c in ("Málaga", "Madrid", "Barcelona")),
              "python3 practica/tiempo_ciudades.py")
    if any("humedad" in m for m in get("/mediciones").json()):
        print("  [++] Reto: tus mediciones guardan también la humedad")
else:
    total += 3
    print("         (sin la API no se pueden hacer las 3 comprobaciones siguientes de esta parte)")

print(f"\n{aciertos} de {total} comprobaciones correctas.")
if aciertos == total:
    print("Has consultado una API pública y has guardado sus datos en la tuya.")
