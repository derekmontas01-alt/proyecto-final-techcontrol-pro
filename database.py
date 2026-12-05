import os
import sqlite3
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "techcontrol_pro.db")


def get_db_path():
    return os.environ.get("TECHCONTROL_DB", DEFAULT_DB_PATH)


def get_db_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            rol TEXT NOT NULL CHECK(rol IN ('Administrador', 'Operador')),
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            descripcion TEXT DEFAULT '',
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS equipos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            stock_minimo INTEGER NOT NULL,
            precio REAL NOT NULL,
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (categoria_id) REFERENCES categorias(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipo_id INTEGER NOT NULL,
            tipo TEXT NOT NULL CHECK(tipo IN ('Entrada', 'Salida')),
            cantidad INTEGER NOT NULL,
            motivo TEXT NOT NULL,
            usuario_id INTEGER NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (equipo_id) REFERENCES equipos(id) ON DELETE CASCADE,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    """)

    # Usuarios iniciales por defecto
    cursor.execute(
        "INSERT OR IGNORE INTO usuarios (username, password_hash, rol) VALUES (?, ?, ?)",
        ("admin", generate_password_hash("Admin1234"), "Administrador"),
    )
    cursor.execute(
        "INSERT OR IGNORE INTO usuarios (username, password_hash, rol) VALUES (?, ?, ?)",
        ("operador", generate_password_hash("Oper1234"), "Operador"),
    )

    # Categorías base iniciales
    categorias_iniciales = [
        ("Laptops", "Equipos portátiles corporativos"),
        ("Monitores", "Pantallas y displays de escritorio"),
        ("Periféricos", "Teclados, mouse y accesorios"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO categorias (nombre, descripcion) VALUES (?, ?)",
        categorias_iniciales,
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Base de datos TechControl Pro inicializada correctamente.")