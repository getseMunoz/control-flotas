import os
from flask import Flask, render_template, request, jsonify
from models import db, Vehiculo, Viaje, Mantenimiento
from datetime import datetime

# Configuración inicial de la App
app = Flask(__name__)

# Configuración de la Base de Datos SQLite
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'vehiculos.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar la base de datos con la app
db.init_app(app)

# --- Creación de la Base de Datos (solo la primera vez) ---
@app.before_request
def create_tables():
    # Este 'hook' se asegura de que las tablas estén creadas
    # antes de la primera solicitud.
    if not hasattr(app, 'tables_created'):
        with app.app_context():
            db.create_all()
        app.tables_created = True

# --- Ruta Principal (Frontend) ---
@app.route('/')
def index():
    """Sirve la interfaz web principal."""
    return render_template('index.html')

# --- API Endpoints ---

# 1. GET /api/vehiculos (Listar todos)
@app.route('/api/vehiculos', methods=['GET'])
def listar_vehiculos():
    """
    Ruta: /api/vehiculos
    Función: listar_vehiculos
    Descripción: Lista todos los vehículos
    """
    try:
        vehiculos = Vehiculo.query.all()
        return jsonify([v.to_dict() for v in vehiculos]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Endpoint Adicional para registrar vehículos (Rol Administrador)
@app.route('/api/vehiculos', methods=['POST'])
def registrar_vehiculo():
    """Registra un nuevo vehículo."""
    data = request.json
    if not data or 'placas' not in data or 'modelo' not in data:
        return jsonify({'error': 'Faltan datos (placas, modelo)'}), 400
    
    try:
        nuevo_vehiculo = Vehiculo(
            placas=data['placas'],
            modelo=data['modelo'],
            conductor_asignado=data.get('conductor_asignado', '')
        )
        db.session.add(nuevo_vehiculo)
        db.session.commit()
        return jsonify(nuevo_vehiculo.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# 2. POST /api/viajes (Registrar viaje)
@app.route('/api/viajes', methods=['POST'])
def registrar_viaje():
    """
    Ruta: /api/viajes
    Función: registrar_viaje
    Descripción: Registra un nuevo viaje
    """
    data = request.json
    try:
        # Validación básica
        required_fields = ['vehiculo_id', 'fecha', 'destino', 'km_inicial', 'km_final']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Faltan campos obligatorios'}), 400
        
        # Convertir fecha de string a objeto date
        fecha_viaje = datetime.strptime(data['fecha'], '%Y-%m-%d').date()

        nuevo_viaje = Viaje(
            vehiculo_id=data['vehiculo_id'],
            fecha=fecha_viaje,
            destino=data['destino'],
            km_inicial=float(data['km_inicial']),
            km_final=float(data['km_final']),
            combustible_usado=data.get('combustible_usado')
        )
        db.session.add(nuevo_viaje)
        db.session.commit()
        return jsonify(nuevo_viaje.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# 3. GET /api/viajes/<vehiculo_id> (Viajes por vehículo)
@app.route('/api/viajes/<int:vehiculo_id>', methods=['GET'])
def viajes_por_vehiculo(vehiculo_id):
    """
    Ruta: /api/viajes/<vehiculo_id>
    Función: viajes_por_vehiculo
    Descripción: Muestra viajes de un vehículo
    """
    try:
        vehiculo = Vehiculo.query.get(vehiculo_id)
        if not vehiculo:
            return jsonify({'error': 'Vehículo no encontrado'}), 404
        
        viajes = Viaje.query.filter_by(vehiculo_id=vehiculo_id).all()
        return jsonify([v.to_dict() for v in viajes]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 4. POST /api/mantenimientos (Registrar mantenimiento)
@app.route('/api/mantenimientos', methods=['POST'])
def registrar_mantenimiento():
    """
    Ruta: /api/mantenimientos
    Función: registrar_mantenimiento
    Descripción: Registra mantenimiento
    """
    data = request.json
    try:
        required_fields = ['vehiculo_id', 'fecha', 'tipo', 'costo']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Faltan campos obligatorios'}), 400
        
        fecha_mantenimiento = datetime.strptime(data['fecha'], '%Y-%m-%d').date()

        nuevo_mantenimiento = Mantenimiento(
            vehiculo_id=data['vehiculo_id'],
            fecha=fecha_mantenimiento,
            tipo=data['tipo'],
            costo=float(data['costo']),
            observaciones=data.get('observaciones', '')
        )
        db.session.add(nuevo_mantenimiento)
        db.session.commit()
        return jsonify(nuevo_mantenimiento.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# 5. GET /api/reportes (Estadísticas generales)
@app.route('/api/reportes', methods=['GET'])
def generar_reporte():
    """
    Ruta: /api/reportes
    Función: generar_reporte
    Descripción: Estadísticas generales
    """
    try:
        total_vehiculos = Vehiculo.query.count()
        total_viajes = Viaje.query.count()
        total_mantenimientos = Mantenimiento.query.count()

        # Suma de costos de mantenimiento
        costo_total_mantenimiento = db.session.query(db.func.sum(Mantenimiento.costo)).scalar() or 0
        
        # Suma de KM recorridos
        # Nota: Esto es más complejo, podría requerir un cálculo vehículo por vehículo
        # o un cálculo simple de todas las diferencias km_final - km_inicial
        total_km = 0
        viajes = Viaje.query.all()
        for viaje in viajes:
            total_km += (viaje.km_final - viaje.km_inicial)

        reporte = {
            'total_vehiculos': total_vehiculos,
            'total_viajes_registrados': total_viajes,
            'total_mantenimientos_registrados': total_mantenimientos,
            'costo_total_mantenimiento': round(costo_total_mantenimiento, 2),
            'total_km_recorridos': round(total_km, 2)
        }
        return jsonify(reporte), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- Ejecución de la App ---
if __name__ == '__main__':
    # Nota: db.create_all() es llamado por el before_request
    app.run(debug=True, port=5000)