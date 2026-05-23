DROP TABLE IF EXISTS trabajadores;
DROP TABLE IF EXISTS clientes;
DROP TABLE IF EXISTS facturas;

CREATE TABLE trabajadores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    cedula TEXT UNIQUE NOT NULL,
    correo TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    cedula TEXT UNIQUE NOT NULL,
    telefono TEXT,
    correo TEXT UNIQUE NOT NULL,
    direccion TEXT,
    password TEXT NOT NULL,
    estado TEXT DEFAULT 'Activo',
    fecha_corte INTEGER NOT NULL
);

CREATE TABLE facturas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    fecha_creacion DATE NOT NULL,
    fecha_pago DATE,
    comprobante_pago TEXT,
    monto_base REAL DEFAULT 35.0,
    multa REAL DEFAULT 0.0,
    estado_pago TEXT DEFAULT 'Pendiente',
    FOREIGN KEY (cliente_id) REFERENCES clientes (id)
);
