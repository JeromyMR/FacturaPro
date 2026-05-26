import sqlite3

def get_db_connection():
    # Centraliza la creación de conexiones para que todas las rutas usen la misma configuración.
    conn = sqlite3.connect('database.db')
    # Permite acceder a las columnas por nombre: fila['correo'], fila['estado'], etc.
    conn.row_factory = sqlite3.Row
    return conn
