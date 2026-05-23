from flask import Blueprint, render_template, session, redirect, url_for, request, flash, current_app
from werkzeug.utils import secure_filename
from db import get_db_connection
import os
import datetime

cliente_bp = Blueprint('cliente', __name__, url_prefix='/cliente')

# Directorio de subida de imágenes
UPLOAD_FOLDER = 'static/uploads/comprobantes'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@cliente_bp.before_request
def check_auth():
    if session.get('user_type') != 'cliente':
        return redirect(url_for('auth.login'))
    
    # Crear carpeta si no existe
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

@cliente_bp.route('/')
def dashboard():
    cliente_id = session.get('user_id')
    conn = get_db_connection()
    cliente = conn.execute('SELECT * FROM clientes WHERE id = ?', (cliente_id,)).fetchone()
    
    # Pendientes y En Revisión
    pendientes = conn.execute('SELECT * FROM facturas WHERE cliente_id = ? AND estado_pago != "Pagado" ORDER BY fecha_creacion DESC', (cliente_id,)).fetchall()
    # Pagadas
    pagadas = conn.execute('SELECT * FROM facturas WHERE cliente_id = ? AND estado_pago = "Pagado" ORDER BY fecha_pago DESC', (cliente_id,)).fetchall()
    
    conn.close()
    return render_template('cliente/dashboard.html', cliente=cliente, pendientes=pendientes, pagadas=pagadas)

@cliente_bp.route('/factura/<int:id>/pagar', methods=['POST'])
def subir_pago(id):
    cliente_id = session.get('user_id')
    conn = get_db_connection()
    factura = conn.execute('SELECT * FROM facturas WHERE id = ? AND cliente_id = ?', (id, cliente_id)).fetchone()
    
    if not factura:
        conn.close()
        flash('Factura no encontrada o no autorizada.', 'error')
        return redirect(url_for('cliente.dashboard'))
        
    if 'comprobante' not in request.files:
        flash('No se seleccionó ningún archivo.', 'error')
        return redirect(url_for('cliente.dashboard'))
        
    file = request.files['comprobante']
    if file.filename == '':
        flash('No se seleccionó ningún archivo.', 'error')
        return redirect(url_for('cliente.dashboard'))
        
    if file and allowed_file(file.filename):
        # Generar nombre seguro y único usando timestamp
        filename = secure_filename(file.filename)
        unique_filename = f"fac_{id}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
        
        file.save(filepath)
        
        # Actualizar base de datos
        db_path = f"/static/uploads/comprobantes/{unique_filename}"
        conn.execute("UPDATE facturas SET estado_pago = 'En Revisión', comprobante_pago = ? WHERE id = ?", (db_path, id))
        conn.commit()
        
        flash('Comprobante subido exitosamente. Un trabajador lo revisará en breve.', 'success')
    else:
        flash('Tipo de archivo no permitido. Solo se permiten imágenes (PNG, JPG, JPEG).', 'error')
        
    conn.close()
    return redirect(url_for('cliente.dashboard'))
