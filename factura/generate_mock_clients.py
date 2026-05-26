import sqlite3
import random
from werkzeug.security import generate_password_hash
import datetime

# Datos base para construir clientes de prueba con nombres y ciudades creíbles.
first_names = ["Juan", "María", "José", "Ana", "Carlos", "Luis", "Laura", "Pedro", "Elena", "Diego", "Paula", "Andrés", "Sofia", "Javier", "Lucia", "Miguel", "Isabella", "David", "Camila", "Fernando"]
last_names = ["González", "Rodríguez", "López", "Martínez", "Pérez", "Gómez", "Sánchez", "Díaz", "Álvarez", "Fernández", "Ruiz", "Ramírez", "Cruz", "García", "Herrera", "Castro", "Vargas", "Morales", "Rios", "Ortega"]
cities = ["Quito", "Guayaquil", "Cuenca", "Santo Domingo", "Machala", "Manta", "Portoviejo", "Loja", "Ambato", "Esmeraldas"]

def generate_random_cedula():
    # Genera una cédula ficticia de 10 dígitos para pruebas.
    return "".join([str(random.randint(0, 9)) for _ in range(10)])

def generate_random_phone():
    # Genera números móviles con el formato habitual usado en los datos de ejemplo.
    return "09" + "".join([str(random.randint(0, 9)) for _ in range(8)])

def generate_mock_data():
    # Inserta un volumen grande de clientes para probar búsqueda, paginación y rendimiento.
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    
    print("Limpiando clientes anteriores (excepto test)...")
    cur.execute("DELETE FROM clientes WHERE correo NOT IN ('cliente1@empresa.com', 'cliente2@empresa.com')")
    cur.execute("DELETE FROM facturas WHERE cliente_id NOT IN (SELECT id FROM clientes)")
    
    print("Generando 3000 clientes mock...")
    password_hash = generate_password_hash("cliente123")
    
    clients_to_insert = []
    cedulas_used = set(['0987654321', '1111111111'])
    emails_used = set(['cliente1@empresa.com', 'cliente2@empresa.com'])
    
    for i in range(3000):
        # Se fuerza unicidad manual para evitar choques con restricciones UNIQUE.
        cedula = generate_random_cedula()
        while cedula in cedulas_used:
            cedula = generate_random_cedula()
        cedulas_used.add(cedula)
        
        name = f"{random.choice(first_names)} {random.choice(last_names)} {random.choice(last_names)}"
        
        email_prefix = name.lower().replace(" ", "").replace("á","a").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u")
        email = f"{email_prefix}{random.randint(100, 99999)}@empresa.com"
        while email in emails_used:
            email = f"{email_prefix}{random.randint(100, 99999)}@empresa.com"
        emails_used.add(email)
        
        phone = generate_random_phone()
        address = f"Calle {random.randint(1, 100)} y Av. {random.choice(cities)}"
        
        # Distribución sesgada para que la mayoría de clientes queden activos.
        rand_status = random.random()
        if rand_status < 0.70:
            status = 'Activo'
        elif rand_status < 0.90:
            status = 'Suspendido'
        else:
            status = 'Retirado'
            
        cutoff = random.choice([15, 29])
        
        clients_to_insert.append((name, cedula, phone, email, address, password_hash, status, cutoff))
    
    cur.executemany(
        "INSERT INTO clientes (nombre, cedula, telefono, correo, direccion, password, estado, fecha_corte) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        clients_to_insert
    )
    
    conn.commit()
    
    cur.execute("SELECT id, estado, fecha_corte FROM clientes")
    inserted_clients = cur.fetchall()
    
    print("Generando facturas iniciales para los clientes...")
    bills_to_insert = []
    today = datetime.date.today()
    past_date = today - datetime.timedelta(days=10)
    
    for client_id, estado, fecha_corte in inserted_clients:
        # El estado del cliente define qué tipo de factura demo se genera.
        if estado == 'Activo':
            if random.random() < 0.8:
                bills_to_insert.append((client_id, past_date.strftime('%Y-%m-%d'), today.strftime('%Y-%m-%d'), None, 35.0, 0.0, 'Pagado'))
        elif estado == 'Suspendido':
            bills_to_insert.append((client_id, past_date.strftime('%Y-%m-%d'), None, None, 35.0, 20.0, 'Pendiente'))
        elif estado == 'Retirado':
            if random.random() < 0.5:
                bills_to_insert.append((client_id, past_date.strftime('%Y-%m-%d'), past_date.strftime('%Y-%m-%d'), None, 35.0, 0.0, 'Pagado'))
                
    cur.executemany(
        "INSERT INTO facturas (cliente_id, fecha_creacion, fecha_pago, comprobante_pago, monto_base, multa, estado_pago) VALUES (?, ?, ?, ?, ?, ?, ?)",
        bills_to_insert
    )
    
    conn.commit()
    conn.close()
    print("3000 clientes generados y facturas asociadas creadas exitosamente.")

if __name__ == "__main__":
    generate_mock_data()
