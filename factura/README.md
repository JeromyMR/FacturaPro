# 💳 FacturaPro - Sistema de Facturación y Cobro Automatizado

FacturaPro es un sistema web de facturación y cobranza recurrente desarrollado con **Flask**, **SQLite** y **Tailwind CSS**. Está diseñado para optimizar el flujo de trabajo de los empleados al buscar clientes, registrar nuevos abonados y verificar comprobantes de pago de forma interactiva; al mismo tiempo, permite a los clientes consultar su estado de cuenta, visualizar desgloses de deudas y multas, y cargar comprobantes bancarios, y automatiza las tareas críticas de cobro con un motor de procesos en segundo plano.

---

## 🚀 Características Principales

### 1. Panel Administrativo (Trabajador/Empleado)
* **Dashboard Estadístico**: Indicadores clave (Total de clientes, Activos, Suspendidos y Retirados) y tablas categorizadas con paginación integrada para consultar listas de clientes masivas de forma fluida.
* **Menú Lateral (Sidebar)**: Estructura de navegación profesional que permite alternar cómodamente entre el Panel de Control y el Directorio.
* **Directorio de Clientes**: Buscador reactivo en tiempo real por nombre o cédula. Para optimizar el rendimiento, las tarjetas se cargan condicionalmente conforme se escribe.
* **Verificación de Pagos**: Ventana interactiva (Modal) que permite al trabajador visualizar el comprobante cargado por el cliente, y aprobarlo o rechazarlo directamente con un solo clic.

### 2. Portal del Cliente
* **Mi Estado de Cuenta**: Información resumida de contacto, dirección, día de corte asignado (15 o 29) y estado de servicio actual.
* **Desglose de Deuda Detallada**: El modal de pago desglosa detalladamente el **Costo del Plan ($35.00)**, la **Multa acumulada por mora ($2.00/día)** y calcula dinámicamente el **Total a pagar**.
* **Carga de Recibos**: Formulario seguro con validación de extensiones de imagen para cargar la captura del comprobante bancario.

### 3. Automatización de Procesos (Background Scheduler)
* **Detección de Cortes**: Cada medianoche, el scheduler verifica los clientes cuya fecha de corte es el día actual. Si tienen facturas pendientes, los suspende automáticamente.
* **Generación de Facturas**: Crea de forma automática facturas nuevas por el monto mensual básico ($35.00).
* **Multas Diarias**: Suma automáticamente $2.00 diarios por penalización por mora a todas las facturas que continúen en estado 'Pendiente' pasada su fecha de corte.

---

## 📁 Estructura del Proyecto

### 📁 Raíz del Proyecto
* **`app.py`**: Punto de entrada de la aplicación. Inicializa Flask, configura el servidor, registra los blueprints de rutas y arranca el planificador de tareas en segundo plano.
* **`db.py`**: Módulo que centraliza y facilita la conexión segura a la base de datos SQLite.
* **`init_db.py`**: Script de inicialización de la base de datos. Crea las tablas (`trabajadores`, `clientes`, `facturas`) y añade un administrador y un cliente de pruebas iniciales.
* **`generate_mock_clients.py`**: Script de generación masiva. Introduce de forma óptima 3000 clientes simulados (Activos, Suspendidos y Retirados) y les genera facturas de prueba para evaluar la velocidad del sistema.
* **`scheduler.py`**: Lógica de tareas automatizadas en segundo plano mediante `APScheduler`.
* **`schema.sql`**: Definición estructural (esquema DDL) de la base de datos SQLite.
* **`requirements.txt`**: Librerías de Python requeridas para la ejecución.

### 📁 Rutas y Controladores (`routes/`)
* **`auth.py`**: Maneja el login y logout de usuarios, administrando los datos de sesión y hash de contraseñas.
* **`cliente.py`**: Lógica del portal del cliente (dashboard, desglose de deudas y subida segura de archivos).
* **`trabajador.py`**: API y lógica del portal administrativo (estadísticas, paginación, buscador asíncrono y aprobación de pagos).
* **`__init__.py`**: Define la carpeta como paquete de Python.

### 📁 Plantillas de Interfaz (`templates/`)
* **`base.html`**: Estructura base común del sitio web (Tailwind CSS, favicon, tipografías y alertas generales).
* **`login.html`**: Pantalla unificada de acceso.
* **`cliente/`**
  * **`dashboard.html`**: Vista personal del cliente con el desglose de planes y multas, historial y modales de pago interactivos.
* **`trabajador/`**
  * **`base_trabajador.html`**: Layout maestro que implementa el menú lateral (Sidebar) para el trabajador.
  * **`dashboard.html`**: Tablero estadístico con KPIs y listas tabuladas paginadas de clientes.
  * **`clientes.html`**: Directorio de búsqueda condicional y registro de nuevos clientes.
  * **`cliente_detalle.html`**: Perfil detallado del cliente donde se auditan sus facturas y se aprueban/rechazan los pagos.
  * **`nuevo_cliente.html`**: Formulario de alta para nuevos suscriptores.

### 📁 Archivos Estáticos (`static/`)
* **`uploads/comprobantes/`**: Directorio donde se guardan de forma permanente las imágenes de comprobantes que suben los clientes.

---

## 🛠️ Guía de Instalación y Ejecución

Sigue estos pasos para desplegar el proyecto localmente en tu sistema Windows:

### Paso 1: Instalar dependencias
Asegúrate de contar con Python y ejecuta en tu terminal para instalar las dependencias requeridas (Flask, APScheduler, Werkzeug):
```bash
pip install -r requirements.txt
```

### Paso 2: Inicializar la Base de Datos
Crea el esquema inicial de la base de datos y los accesos de prueba iniciales:
```bash
python init_db.py
```

### Paso 3: Generar 3000 Clientes de Prueba (Datos Masivos)
Ejecuta el script generador para poblar las tablas con 3000 clientes simulados y comprobar el funcionamiento del buscador rápido y las pestañas paginadas:
```bash
python generate_mock_clients.py
```

### Paso 4: Arrancar el Servidor
Inicia la aplicación de Flask:
```bash
python app.py
```
Abre tu navegador e ingresa a: **`http://127.0.0.1:5000`**

---

## 🔑 Cuentas de Acceso para Pruebas

| Rol de Usuario | Correo Electrónico | Contraseña | Detalle / Estado |
| :--- | :--- | :--- | :--- |
| **Trabajador (Admin)** | `admin@empresa.com` | `admin123` | Permite administrar clientes, buscar registros y validar deudas. |
| **Cliente de Prueba 1** | `cliente1@empresa.com` | `cliente123` | Estado: **Activo**. Fecha de corte: 15. |
| **Cliente de Prueba 2** | `cliente2@empresa.com` | `cliente123` | Estado: **Suspendido**. Fecha de corte: 29 (Tiene deudas acumuladas). |
| **Otros 3000 Clientes** | *Ver base de datos* | `cliente123` | Clientes aleatorios creados con el generador para pruebas masivas. |