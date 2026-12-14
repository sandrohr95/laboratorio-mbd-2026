"""Del mundo a tu API: el tiempo de tres ciudades, guardado en la API del laboratorio.

1. Pide a Open-Meteo (una API pública) el tiempo que hace ahora en cada ciudad.
2. Guarda cada medición en la API del laboratorio, con POST /mediciones.
3. Lee de vuelta las mediciones de una ciudad, con GET /mediciones?ciudad=...

Uso, desde la carpeta laboratorio-apis, con el laboratorio en marcha y el entorno virtual activado:
    python3 practica/tiempo_ciudades.py        (en Windows: python practica\\tiempo_ciudades.py)
"""
import requests

OPEN_METEO = "https://api.open-meteo.com/v1/forecast"
LABORATORIO = "http://localhost:3000"
CIUDADES = {
    "Málaga": (36.72, -4.42),
    "Madrid": (40.42, -3.70),
    "Barcelona": (41.39, 2.17),
}


# ------------------------------------------------------------------ TODO 1
def tiempo_actual(latitud: float, longitud: float) -> dict:
    """Pide a Open-Meteo el tiempo actual en unas coordenadas.

    Devuelve un diccionario con tres claves: "hora" (texto), "temperatura" (°C) y
    "viento" (km/h). Si Open-Meteo responde con un error, lanza requests.HTTPError.
    """
    raise NotImplementedError("TODO 1")


# ------------------------------------------------------------------ TODO 2
def guardar_medicion(ciudad: str, tiempo: dict) -> dict:
    """Guarda una medición en la API del laboratorio (POST /mediciones) y devuelve la medición creada.

    El cuerpo es un JSON con la ciudad y las tres claves de tiempo. La API le añade un "id".
    Si la API responde con un error, lanza requests.HTTPError.
    """
    raise NotImplementedError("TODO 2")


# ------------------------------------------------------------------ TODO 3
def mediciones_de(ciudad: str) -> list[dict]:
    """Devuelve la lista de mediciones guardadas de una ciudad (GET /mediciones?ciudad=...)."""
    raise NotImplementedError("TODO 3")


# ------------------------------------------------------------------ programa
def main() -> None:
    for ciudad, (latitud, longitud) in CIUDADES.items():
        tiempo = tiempo_actual(latitud, longitud)
        medicion = guardar_medicion(ciudad, tiempo)
        print(f"{ciudad:10} {tiempo['temperatura']:5.1f} °C  viento {tiempo['viento']:5.1f} km/h"
              f"  → guardada con id {medicion['id']}")

    print("\nMediciones guardadas de Málaga:")
    for medicion in mediciones_de("Málaga"):
        print(f"  {medicion['hora']}  {medicion['temperatura']} °C")


if __name__ == "__main__":
    try:
        main()
    except requests.ConnectionError as error:
        raise SystemExit(f"No puedo conectar: {error}\n¿Está el laboratorio en marcha (docker compose up -d)? ¿Tienes Internet?")
