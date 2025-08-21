# database.py
import sqlite3
from pathlib import Path

DB_PATH = Path("db/biblioteca.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

con = sqlite3.connect(str(DB_PATH))
cur = con.cursor()

# Muy importante en cada conexión
cur.execute("PRAGMA foreign_keys = ON;")

cur.execute("""
CREATE TABLE IF NOT EXISTS libros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    autor TEXT NOT NULL,
    editorial TEXT,
    genero TEXT,
    ubicacion TEXT NOT NULL
);
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    telefono TEXT,
    direccion TEXT
);
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS prestamos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    libro_id INTEGER NOT NULL,
    fecha_prestamo DATE NOT NULL,
    fecha_devolucion_esperada DATE NOT NULL,
    fecha_devolucion_real DATE,
    FOREIGN KEY(usuario_id) REFERENCES usuarios(id),
    FOREIGN KEY(libro_id) REFERENCES libros(id)
);
""")

# Índices útiles
cur.execute("CREATE INDEX IF NOT EXISTS idx_prestamos_usuario ON prestamos(usuario_id);")
cur.execute("CREATE INDEX IF NOT EXISTS idx_prestamos_libro ON prestamos(libro_id);")
cur.execute("CREATE INDEX IF NOT EXISTS idx_libros_titulo ON libros(titulo);")
cur.execute("CREATE INDEX IF NOT EXISTS idx_usuarios_nombre ON usuarios(nombre);")

con.commit()
con.close()