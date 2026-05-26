import sqlite3
from werkzeug.security import generate_password_hash
import datetime

def init_db():
    # Recrea la base desde cero usando el esquema SQL del proyecto.
    connection = sqlite3.connect('database.db')
    with open('schema.sql') as f:
        connection.executescript(f.read())
    
    cur = connection.cursor()
    # Usuario administrador inicial para entrar al panel de trabajador.
    cur.execute("INSERT INTO trabajadores (nombre, cedula, correo, password) VALUES (?, ?, ?, ?)",
                ('Admin', '1234567890', 'admin@empresa.com', generate_password_hash('admin123')))
                
    # Cliente de prueba activo con corte el día 15.
    cur.execute("INSERT INTO clientes (nombre, cedula, telefono, correo, direccion, password, estado, fecha_corte) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                ('Cliente Activo (Corte 15)', '0987654321', '099999999', 'cliente1@empresa.com', 'Calle Falsa 123', generate_password_hash('cliente123'), 'Activo', 15))
    cliente1_id = cur.lastrowid
    
    # Cliente de prueba suspendido con corte el día 29.
    cur.execute("INSERT INTO clientes (nombre, cedula, telefono, correo, direccion, password, estado, fecha_corte) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                ('Cliente Suspendido (Corte 29)', '1111111111', '099999999', 'cliente2@empresa.com', 'Avenida Siempreviva 742', generate_password_hash('cliente123'), 'Suspendido', 29))
    cliente2_id = cur.lastrowid

    today = datetime.date.today()
    past_date = today - datetime.timedelta(days=5)

    # Historial de ejemplo para mostrar distintos estados en la interfaz.
    cur.execute("INSERT INTO facturas (cliente_id, fecha_creacion, fecha_pago, monto_base, multa, estado_pago) VALUES (?, ?, ?, ?, ?, ?)",
                (cliente1_id, past_date, today, 35.0, 0.0, 'Pagado'))

    # Factura en revisión para cliente 1
    cur.execute("INSERT INTO facturas (cliente_id, fecha_creacion, fecha_pago, comprobante_pago, monto_base, multa, estado_pago) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (cliente1_id, past_date, None, 'https://via.placeholder.com/400x600.png?text=Comprobante+Falso', 35.0, 0.0, 'En Revisión'))

    # Factura pendiente (con multa) para cliente 2
    cur.execute("INSERT INTO facturas (cliente_id, fecha_creacion, fecha_pago, monto_base, multa, estado_pago) VALUES (?, ?, ?, ?, ?, ?)",
                (cliente2_id, past_date, None, 35.0, 10.0, 'Pendiente'))
                
    connection.commit()
    connection.close()
    print("Base de datos inicializada correctamente.")

if __name__ == '__main__':
    init_db()
