from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from db import get_db_connection

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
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
        # Primero buscar en trabajadores
        trabajador = conn.execute('SELECT * FROM trabajadores WHERE correo = ?', (correo,)).fetchone()
        
        if trabajador and check_password_hash(trabajador['password'], password):
            session['user_id'] = trabajador['id']
            session['user_type'] = 'trabajador'
            session['user_nombre'] = trabajador['nombre']
            conn.close()
            return redirect(url_for('trabajador.dashboard'))
            
        # Si no, buscar en clientes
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
    session.clear()
    return redirect(url_for('auth.login'))
