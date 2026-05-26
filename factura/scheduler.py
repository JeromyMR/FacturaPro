import sqlite3
import datetime
from db import get_db_connection

def daily_billing_job():
    # Tarea diaria que automatiza la facturación y el cálculo de multas.
    print(f"[{datetime.datetime.now()}] Ejecutando revisión diaria de facturación...")
    conn = get_db_connection()
    today = datetime.date.today()
    day_of_month = today.day
    
    # 1. Generar facturas y suspender clientes en su fecha de corte
    if day_of_month in [15, 29]:
        clientes_corte = conn.execute('SELECT id FROM clientes WHERE fecha_corte = ? AND estado != ?', (day_of_month, 'Retirado')).fetchall()
        for c in clientes_corte:
            # Revisar si ya tiene una factura generada hoy para no duplicar (por si se reinicia el server)
            factura_hoy = conn.execute('SELECT id FROM facturas WHERE cliente_id = ? AND fecha_creacion = ?', (c['id'], today.strftime('%Y-%m-%d'))).fetchone()
            if not factura_hoy:
                conn.execute('INSERT INTO facturas (cliente_id, fecha_creacion, monto_base, multa, estado_pago) VALUES (?, ?, ?, ?, ?)',
                             (c['id'], today.strftime('%Y-%m-%d'), 35.0, 0.0, 'Pendiente'))
                # Se suspende automáticamente en la fecha de corte
                conn.execute('UPDATE clientes SET estado = ? WHERE id = ?', ('Suspendido', c['id']))
    
    # 2. Recalcular la multa de todas las facturas no pagadas según los días transcurridos.
    facturas_pendientes = conn.execute("SELECT id, fecha_creacion FROM facturas WHERE estado_pago != 'Pagado'").fetchall()
    for f in facturas_pendientes:
        try:
            f_date = datetime.datetime.strptime(f['fecha_creacion'], '%Y-%m-%d').date()
            dias_retraso = (today - f_date).days
            if dias_retraso > 0:
                nueva_multa = dias_retraso * 2.0
                conn.execute('UPDATE facturas SET multa = ? WHERE id = ?', (nueva_multa, f['id']))
        except ValueError:
            pass # Ignorar formatos de fecha inválidos en BD de prueba
            
    conn.commit()
    conn.close()
    print("Revisión diaria finalizada.")

def start_scheduler():
    from apscheduler.schedulers.background import BackgroundScheduler
    scheduler = BackgroundScheduler()
    # Ejecutar todos los días a medianoche
    scheduler.add_job(func=daily_billing_job, trigger="cron", hour=0, minute=0)
    # Ejecutar una vez al inicio asegura que el estado se sincronice aunque el servidor haya estado apagado.
    daily_billing_job()
    scheduler.start()
