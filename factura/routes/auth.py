from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from db import get_db_connection

# Blueprint responsable del acceso al sistema y del cierre de sesión.
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    # Si ya existe una sesión activa, redirige al panel que corresponde según el rol.
    if 'user_type' in session:
        if session['user_type'] == 'trabajador':
            return redirect(url_for('trabajador.dashboard'))
        elif session['user_type'] == 'cliente':
            return redirect(url_for('cliente.dashboard'))
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        correo = request.form['correo']
        password = request.form['password']
        
        conn = get_db_connection()
        # Primero intenta autenticar como trabajador.
        trabajador = conn.execute('SELECT * FROM trabajadores WHERE correo = ?', (correo,)).fetchone()
        
        if trabajador and check_password_hash(trabajador['password'], password):
            # La sesión guarda el id, el tipo de usuario y el nombre a mostrar.
            session['user_id'] = trabajador['id']
            session['user_type'] = 'trabajador'
            session['user_nombre'] = trabajador['nombre']
            conn.close()
            return redirect(url_for('trabajador.dashboard'))
            
        # Si no coincide con un trabajador, intenta autenticar como cliente.
        cliente = conn.execute('SELECT * FROM clientes WHERE correo = ?', (correo,)).fetchone()
        
        if cliente and check_password_hash(cliente['password'], password):
            session['user_id'] = cliente['id']
            session['user_type'] = 'cliente'
            session['user_nombre'] = cliente['nombre']
            conn.close()
            return redirect(url_for('cliente.dashboard'))
            
        conn.close()
        flash('Correo o contraseña incorrectos.', 'error')
        
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    # Elimina todos los datos de sesión y obliga a iniciar sesión otra vez.
    session.clear()
    return redirect(url_for('auth.login'))
