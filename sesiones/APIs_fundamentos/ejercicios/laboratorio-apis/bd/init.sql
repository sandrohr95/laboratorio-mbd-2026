-- La biblioteca en PostgreSQL. Se ejecuta solo la primera vez que arranca la base de datos.
CREATE TABLE libros (
    id      serial PRIMARY KEY,
    titulo  text NOT NULL,
    autor   text NOT NULL,
    anio    integer
);

INSERT INTO libros (titulo, autor, anio) VALUES
    ('Don Quijote de la Mancha', 'Miguel de Cervantes', 1605),
    ('Novelas ejemplares', 'Miguel de Cervantes', 1613),
    ('Cien años de soledad', 'Gabriel García Márquez', 1967),
    ('El amor en los tiempos del cólera', 'Gabriel García Márquez', 1985),
    ('La casa de Bernarda Alba', 'Federico García Lorca', 1945),
    ('Romancero gitano', 'Federico García Lorca', 1928),
    ('Ficciones', 'Jorge Luis Borges', 1944),
    ('Nada', 'Carmen Laforet', 1945);

-- PostgREST entra con el rol autenticador y, sin token, actúa como el rol lector,
-- que solo puede leer la tabla libros.
CREATE ROLE lector NOLOGIN;
GRANT USAGE ON SCHEMA public TO lector;
GRANT SELECT ON libros TO lector;

CREATE ROLE autenticador LOGIN NOINHERIT PASSWORD 'laboratorio';
GRANT lector TO autenticador;
