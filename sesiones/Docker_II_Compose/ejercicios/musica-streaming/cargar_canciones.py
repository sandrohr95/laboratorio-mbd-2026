"""Carga el catálogo musical (artistas, álbumes y canciones) en PostgreSQL.

Crea las tablas si no existen, lee los CSV de la carpeta datos/ y los inserta.
Las canciones con datos imposibles (duración no positiva o género desconocido)
se descartan, y las que ya estaban en la base de datos no se vuelven a insertar:
puedes ejecutarlo tantas veces como quieras.

Se conecta con las variables de entorno estándar de PostgreSQL, que psycopg lee
solo: PGHOST, PGPORT, PGUSER, PGPASSWORD y PGDATABASE.

No hace falta que entiendas todavía el código que habla con la base de datos:
de momento, lo importante es dónde se ejecuta y cómo llega hasta ella.
"""
import csv
import os
import sys
from pathlib import Path

import psycopg

DATOS = Path(__file__).parent / "datos"
GENEROS = {"pop", "rock", "indie", "electronica", "hiphop", "reggaeton",
           "flamenco", "jazz", "clasica", "metal", "rnb", "folk"}

ESQUEMA = """
CREATE TABLE IF NOT EXISTS artistas (
    id               integer PRIMARY KEY,
    nombre           text NOT NULL,
    pais             text,
    genero_principal text
);
CREATE TABLE IF NOT EXISTS albumes (
    id         integer PRIMARY KEY,
    artista_id integer NOT NULL REFERENCES artistas (id),
    titulo     text NOT NULL,
    anio       integer
);
CREATE TABLE IF NOT EXISTS canciones (
    id           integer PRIMARY KEY,
    album_id     integer NOT NULL REFERENCES albumes (id),
    titulo       text NOT NULL,
    duracion_s   integer NOT NULL CHECK (duracion_s > 0),
    genero       text NOT NULL,
    energia      real,
    bailabilidad real
);
"""


def leer_csv(nombre: str) -> list[dict]:
    with open(DATOS / nombre, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def insertar(con, sql: str, filas: list[tuple]) -> int:
    """Inserta las filas una a una y devuelve cuántas eran nuevas."""
    nuevas = 0
    for fila in filas:
        nuevas += con.execute(sql, fila).rowcount
    return nuevas


def main() -> None:
    destino = f"{os.environ.get('PGHOST', 'localhost')}:{os.environ.get('PGPORT', '5432')}"
    print(f"Conectando con PostgreSQL en {destino}...")
    try:
        con = psycopg.connect(connect_timeout=5)
    except psycopg.OperationalError as error:
        sys.exit(f"ERROR: no puedo conectar con la base de datos en {destino}.\n{error}")

    artistas = [(int(a["id"]), a["nombre"], a["pais"], a["genero_principal"]) for a in leer_csv("artistas.csv")]
    albumes = [(int(a["id"]), int(a["artista_id"]), a["titulo"], int(a["anio"])) for a in leer_csv("albumes.csv")]
    canciones, descartadas = [], 0
    for c in leer_csv("canciones.csv"):
        if int(c["duracion_s"]) <= 0 or c["genero"] not in GENEROS:
            descartadas += 1
            continue
        canciones.append((int(c["id"]), int(c["album_id"]), c["titulo"], int(c["duracion_s"]),
                          c["genero"], float(c["energia"]), float(c["bailabilidad"])))

    with con:   # al salir del bloque, guarda los cambios (o los deshace si hay un error)
        con.execute(ESQUEMA)
        n_art = insertar(con, "INSERT INTO artistas VALUES (%s, %s, %s, %s) ON CONFLICT (id) DO NOTHING", artistas)
        n_alb = insertar(con, "INSERT INTO albumes VALUES (%s, %s, %s, %s) ON CONFLICT (id) DO NOTHING", albumes)
        n_can = insertar(con, "INSERT INTO canciones VALUES (%s, %s, %s, %s, %s, %s, %s) "
                              "ON CONFLICT (id) DO NOTHING", canciones)
        total = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
                 for t in ("artistas", "albumes", "canciones")}

    print(f"Nuevas: {n_art} artistas, {n_alb} álbumes y {n_can} canciones "
          f"({descartadas} canciones descartadas por datos imposibles).")
    print(f"En la base de datos: {total['artistas']} artistas, {total['albumes']} álbumes "
          f"y {total['canciones']} canciones.")


if __name__ == "__main__":
    main()
