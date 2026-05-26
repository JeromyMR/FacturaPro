from flask import Flask
from routes.auth import auth_bp
from routes.trabajador import trabajador_bp
from routes.cliente import cliente_bp

# Punto de entrada de la aplicación web.
# Aquí se crea la app, se registran los módulos de rutas y se inicia el scheduler.
app = Flask(__name__)
app.secret_key = 'super_secret_key' # Cambiar en produccion

# Cada blueprint agrupa rutas por responsabilidad: autenticación, trabajador y cliente.
app.register_blueprint(auth_bp)
app.register_blueprint(trabajador_bp)
app.register_blueprint(cliente_bp)

from scheduler import start_scheduler
# El scheduler corre tareas automáticas diarias como generación de facturas y multas.
start_scheduler()

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False) # Desactivar reloader para no duplicar el scheduler
