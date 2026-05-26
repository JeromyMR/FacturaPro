from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash
from db import get_db_connection
import datetime
import math

# Blueprint del panel administrativo usado por empleados o trabajadores.
trabajador_bp = Blueprint('trabajador', __name__, url_prefix='/trabajador')

@trabajador_bp.before_request
def check_auth():
    # Protege todas las rutas del módulo para que solo entren trabajadores autenticados.
    if session.get('user_type') != 'trabajador':
        return redirect(url_for('auth.login'))

@trabajador_bp.route('/')
def dashboard():
    # Resume cuántos clientes existen por cada estado operativo.
    conn = get_db_connection()
    total = conn.execute('SELECT COUNT(*) FROM clientes').fetchone()[0]
    activos = conn.execute('SELECT COUNT(*) FROM clientes WHERE estado = "Activo"').fetchone()[0]
    suspendidos = conn.execute('SELECT COUNT(*) FROM clientes WHERE estado = "Suspendido"').fetchone()[0]
    retirados = conn.execute('SELECT COUNT(*) FROM clientes WHERE estado = "Retirado"').fetchone()[0]
    conn.close()
    return render_template('trabajador/dashboard.html', total=total, activos=activos, suspendidos=suspendidos, retirados=retirados)

@trabajador_bp.route('/clientes')
def clientes_vista():
    # La vista carga la interfaz; los datos concretos se piden luego por API.
    return render_template('trabajador/clientes.html')

@trabajador_bp.route('/api/clientes_por_estado')
def api_clientes_por_estado():
    # Endpoint para poblar listas paginadas según el estado seleccionado en la interfaz.
    estado = request.args.get('estado', 'Activo').strip()
    page = int(request.args.get('page', 1))
    limit = 15
    offset = (page - 1) * limit
    
    conn = get_db_connection()
    total = conn.execute('SELECT COUNT(*) FROM clientes WHERE estado = ?', (estado,)).fetchone()[0]
    clientes = conn.execute(
        'SELECT id, nombre, cedula, direccion, estado FROM clientes WHERE estado = ? ORDER BY nombre ASC LIMIT ? OFFSET ?',
        (estado, limit, offset)
    ).fetchall()
    conn.close()
    
    total_pages = math.ceil(total / limit)
    
    return jsonify({
        'clientes': [dict(c) for c in clientes],
        'total': total,
        'page': page,
        'total_pages': total_pages
    })

@trabajador_bp.route('/api/clientes')
def api_clientes():
    # Búsqueda ligera por nombre o cédula para el directorio de clientes.
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify([]) # Don't return anything if search query is empty
        
    conn = get_db_connection()
    query = 'SELECT id, nombre, cedula, direccion, estado FROM clientes WHERE nombre LIKE ? OR cedula LIKE ? LIMIT 50'
    clientes = conn.execute(query, (f'%{q}%', f'%{q}%')).fetchall()
    conn.close()
    return jsonify([dict(c) for c in clientes])

@trabajador_bp.route('/cliente/<int:id>')
def cliente_detalle(id):
    # Recupera el perfil completo del cliente y su historial de facturación.
    conn = get_db_connection()
    cliente = conn.execute('SELECT * FROM clientes WHERE id = ?', (id,)).fetchone()
    
    if not cliente:
        conn.close()
        flash('Cliente no encontrado.', 'error')
        return redirect(url_for('trabajador.dashboard'))
        
    facturas_pagadas = conn.execute('SELECT * FROM facturas WHERE cliente_id = ? AND estado_pago = "Pagado" ORDER BY fecha_pago DESC', (id,)).fetchall()
    facturas_pendientes = conn.execute('SELECT * FROM facturas WHERE cliente_id = ? AND estado_pago != "Pagado" ORDER BY fecha_creacion DESC', (id,)).fetchall()
    
    conn.close()
    return render_template('trabajador/cliente_detalle.html', cliente=cliente, pagadas=facturas_pagadas, pendientes=facturas_pendientes)

@trabajador_bp.route('/cliente/nuevo', methods=['GET', 'POST'])
def nuevo_cliente():
    # Registra un nuevo cliente con fecha de corte 15 o 29 según el día actual.
    if request.method == 'POST':
        nombre = request.form['nombre']
        cedula = request.form['cedula']
        telefono = request.form['telefono']
        correo = request.form['correo']
        direccion = request.form['direccion']
        password = generate_password_hash(request.form['password'])
        
        today = datetime.date.today()
        if today.day <= 15:
            fecha_corte = 15
        else:
            fecha_corte = 29
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO clientes (nombre, cedula, telefono, correo, direccion, password, estado, fecha_corte) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                         (nombre, cedula, telefono, correo, direccion, password, 'Activo', fecha_corte))
            conn.commit()
            flash(f'Cliente registrado exitosamente. Fecha de corte asignada: {fecha_corte}', 'success')
            return redirect(url_for('trabajador.clientes_vista'))
        except conn.IntegrityError:
            flash('Error: El correo o la cédula ya están en uso.', 'error')
        finally:
            conn.close()
            
    return render_template('trabajador/nuevo_cliente.html')

@trabajador_bp.route('/factura/<int:id>/aprobar', methods=['POST'])
def aprobar_pago(id):
    # Marca la factura como pagada y, si no quedan pendientes, reactiva al cliente.
    conn = get_db_connection()
    factura = conn.execute('SELECT * FROM facturas WHERE id = ?', (id,)).fetchone()
    if factura:
        today = datetime.date.today().strftime('%Y-%m-%d')
        conn.execute("UPDATE facturas SET estado_pago = 'Pagado', fecha_pago = ? WHERE id = ?", (today, id))
        pendientes = conn.execute("SELECT count(*) FROM facturas WHERE cliente_id = ? AND estado_pago != 'Pagado'", (factura['cliente_id'],)).fetchone()[0]
        if pendientes == 0:
            conn.execute("UPDATE clientes SET estado = 'Activo' WHERE id = ?", (factura['cliente_id'],))
        conn.commit()
        flash('Pago aprobado exitosamente. El cliente está activo.', 'success')
    conn.close()
    return redirect(url_for('trabajador.cliente_detalle', id=factura['cliente_id']))

@trabajador_bp.route('/factura/<int:id>/rechazar', methods=['POST'])
def rechazar_pago(id):
    # El rechazo limpia el comprobante subido y obliga al cliente a reenviarlo.
    conn = get_db_connection()
    factura = conn.execute('SELECT * FROM facturas WHERE id = ?', (id,)).fetchone()
    if factura:
        conn.execute("UPDATE facturas SET estado_pago = 'Pendiente', comprobante_pago = NULL WHERE id = ?", (id,))
        conn.commit()
        flash('Pago rechazado. La factura vuelve a estado pendiente.', 'error')
    conn.close()
    return redirect(url_for('trabajador.cliente_detalle', id=factura['cliente_id']))
