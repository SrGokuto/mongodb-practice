"""
Aplicación Web de Monitoreo Ambiental IoT
==========================================
Sistema para gestionar sensores ambientales y sus lecturas.
Permite operaciones CRUD completas sobre sensores y mediciones.

Autor: Sistema de Monitoreo Ambiental
Fecha: 20 de noviembre de 2025
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from config.database import MongoDBConnection
from models.sensor import Sensor
from models.reading import Reading
from bson import ObjectId
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Inicializar aplicación Flask
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'clave_secreta_desarrollo_2025')

# Inicializar conexión a MongoDB
db_connection = MongoDBConnection()
db = db_connection.get_database()

# Inicializar modelos
sensor_model = Sensor(db)
reading_model = Reading(db)


@app.route('/')
def index():
    """
    Página principal de la aplicación.
    Muestra un dashboard con estadísticas generales.
    """
    try:
        total_sensors = sensor_model.count_all()
        total_readings = reading_model.count_all()
        active_sensors = sensor_model.count_active()
        
        return render_template('index.html',
                             total_sensors=total_sensors,
                             total_readings=total_readings,
                             active_sensors=active_sensors)
    except Exception as e:
        flash(f'Error al cargar el dashboard: {str(e)}', 'error')
        return render_template('index.html', 
                             total_sensors=0, 
                             total_readings=0, 
                             active_sensors=0)


# ============================================================================
# RUTAS CRUD PARA SENSORES
# ============================================================================

@app.route('/sensores')
def list_sensors():
    """
    Lista todos los sensores registrados en el sistema.
    """
    try:
        sensors = sensor_model.find_all()
        return render_template('sensors/list.html', sensors=sensors)
    except Exception as e:
        flash(f'Error al obtener sensores: {str(e)}', 'error')
        return render_template('sensors/list.html', sensors=[])


@app.route('/sensores/nuevo', methods=['GET', 'POST'])
def create_sensor():
    """
    Crear un nuevo sensor.
    GET: Muestra el formulario de creación.
    POST: Procesa y guarda el nuevo sensor.
    """
    if request.method == 'POST':
        try:
            sensor_data = {
                'nombre': request.form.get('nombre'),
                'tipo': request.form.get('tipo'),
                'ubicacion': request.form.get('ubicacion'),
                'latitud': float(request.form.get('latitud', 0)),
                'longitud': float(request.form.get('longitud', 0)),
                'activo': request.form.get('activo') == 'on',
                'descripcion': request.form.get('descripcion', '')
            }
            
            sensor_id = sensor_model.create(sensor_data)
            flash(f'Sensor creado exitosamente con ID: {sensor_id}', 'success')
            return redirect(url_for('list_sensors'))
        except Exception as e:
            flash(f'Error al crear sensor: {str(e)}', 'error')
    
    return render_template('sensors/create.html')


@app.route('/sensores/<sensor_id>')
def view_sensor(sensor_id):
    """
    Ver detalles de un sensor específico y sus últimas lecturas.
    """
    try:
        sensor = sensor_model.find_by_id(sensor_id)
        if not sensor:
            flash('Sensor no encontrado', 'error')
            return redirect(url_for('list_sensors'))
        
        # Obtener últimas 10 lecturas del sensor
        readings = reading_model.find_by_sensor(sensor_id, limit=10)
        
        return render_template('sensors/view.html', sensor=sensor, readings=readings)
    except Exception as e:
        flash(f'Error al obtener sensor: {str(e)}', 'error')
        return redirect(url_for('list_sensors'))


@app.route('/sensores/<sensor_id>/editar', methods=['GET', 'POST'])
def update_sensor(sensor_id):
    """
    Actualizar un sensor existente.
    GET: Muestra el formulario con los datos actuales.
    POST: Procesa y actualiza el sensor.
    """
    try:
        sensor = sensor_model.find_by_id(sensor_id)
        if not sensor:
            flash('Sensor no encontrado', 'error')
            return redirect(url_for('list_sensors'))
        
        if request.method == 'POST':
            update_data = {
                'nombre': request.form.get('nombre'),
                'tipo': request.form.get('tipo'),
                'ubicacion': request.form.get('ubicacion'),
                'latitud': float(request.form.get('latitud', 0)),
                'longitud': float(request.form.get('longitud', 0)),
                'activo': request.form.get('activo') == 'on',
                'descripcion': request.form.get('descripcion', '')
            }
            
            sensor_model.update(sensor_id, update_data)
            flash('Sensor actualizado exitosamente', 'success')
            return redirect(url_for('view_sensor', sensor_id=sensor_id))
        
        return render_template('sensors/edit.html', sensor=sensor)
    except Exception as e:
        flash(f'Error al actualizar sensor: {str(e)}', 'error')
        return redirect(url_for('list_sensors'))


@app.route('/sensores/<sensor_id>/eliminar', methods=['POST'])
def delete_sensor(sensor_id):
    """
    Eliminar un sensor del sistema.
    También elimina todas las lecturas asociadas.
    """
    try:
        # Eliminar lecturas asociadas
        reading_model.delete_by_sensor(sensor_id)
        
        # Eliminar sensor
        result = sensor_model.delete(sensor_id)
        if result:
            flash('Sensor y sus lecturas eliminados exitosamente', 'success')
        else:
            flash('No se pudo eliminar el sensor', 'error')
    except Exception as e:
        flash(f'Error al eliminar sensor: {str(e)}', 'error')
    
    return redirect(url_for('list_sensors'))


# ============================================================================
# RUTAS CRUD PARA LECTURAS
# ============================================================================

@app.route('/lecturas')
def list_readings():
    """
    Lista todas las lecturas registradas en el sistema.
    """
    try:
        readings = reading_model.find_all(limit=50)
        sensors = sensor_model.find_all()
        return render_template('readings/list.html', readings=readings, sensors=sensors)
    except Exception as e:
        flash(f'Error al obtener lecturas: {str(e)}', 'error')
        return render_template('readings/list.html', readings=[], sensors=[])


@app.route('/lecturas/nueva', methods=['GET', 'POST'])
def create_reading():
    """
    Crear una nueva lectura.
    GET: Muestra el formulario de creación.
    POST: Procesa y guarda la nueva lectura.
    """
    try:
        sensors = sensor_model.find_all()
        
        if request.method == 'POST':
            reading_data = {
                'sensor_id': request.form.get('sensor_id'),
                'temperatura': float(request.form.get('temperatura', 0)),
                'humedad': float(request.form.get('humedad', 0)),
                'presion': float(request.form.get('presion', 0)),
                'calidad_aire': request.form.get('calidad_aire', 'Buena'),
                'co2': float(request.form.get('co2', 0)),
                'particulas_pm25': float(request.form.get('particulas_pm25', 0)),
                'observaciones': request.form.get('observaciones', '')
            }
            
            reading_id = reading_model.create(reading_data)
            flash(f'Lectura registrada exitosamente con ID: {reading_id}', 'success')
            return redirect(url_for('list_readings'))
        
        return render_template('readings/create.html', sensors=sensors)
    except Exception as e:
        flash(f'Error al crear lectura: {str(e)}', 'error')
        return render_template('readings/create.html', sensors=[])


@app.route('/lecturas/<reading_id>')
def view_reading(reading_id):
    """
    Ver detalles de una lectura específica.
    """
    try:
        reading = reading_model.find_by_id(reading_id)
        if not reading:
            flash('Lectura no encontrada', 'error')
            return redirect(url_for('list_readings'))
        
        # Obtener información del sensor asociado
        sensor = sensor_model.find_by_id(reading['sensor_id'])
        
        return render_template('readings/view.html', reading=reading, sensor=sensor)
    except Exception as e:
        flash(f'Error al obtener lectura: {str(e)}', 'error')
        return redirect(url_for('list_readings'))


@app.route('/lecturas/<reading_id>/editar', methods=['GET', 'POST'])
def update_reading(reading_id):
    """
    Actualizar una lectura existente.
    GET: Muestra el formulario con los datos actuales.
    POST: Procesa y actualiza la lectura.
    """
    try:
        reading = reading_model.find_by_id(reading_id)
        if not reading:
            flash('Lectura no encontrada', 'error')
            return redirect(url_for('list_readings'))
        
        sensors = sensor_model.find_all()
        
        if request.method == 'POST':
            update_data = {
                'sensor_id': request.form.get('sensor_id'),
                'temperatura': float(request.form.get('temperatura', 0)),
                'humedad': float(request.form.get('humedad', 0)),
                'presion': float(request.form.get('presion', 0)),
                'calidad_aire': request.form.get('calidad_aire', 'Buena'),
                'co2': float(request.form.get('co2', 0)),
                'particulas_pm25': float(request.form.get('particulas_pm25', 0)),
                'observaciones': request.form.get('observaciones', '')
            }
            
            reading_model.update(reading_id, update_data)
            flash('Lectura actualizada exitosamente', 'success')
            return redirect(url_for('view_reading', reading_id=reading_id))
        
        return render_template('readings/edit.html', reading=reading, sensors=sensors)
    except Exception as e:
        flash(f'Error al actualizar lectura: {str(e)}', 'error')
        return redirect(url_for('list_readings'))


@app.route('/lecturas/<reading_id>/eliminar', methods=['POST'])
def delete_reading(reading_id):
    """
    Eliminar una lectura del sistema.
    """
    try:
        result = reading_model.delete(reading_id)
        if result:
            flash('Lectura eliminada exitosamente', 'success')
        else:
            flash('No se pudo eliminar la lectura', 'error')
    except Exception as e:
        flash(f'Error al eliminar lectura: {str(e)}', 'error')
    
    return redirect(url_for('list_readings'))


# ============================================================================
# API REST (opcional para integración con dispositivos IoT)
# ============================================================================

@app.route('/api/sensores', methods=['GET'])
def api_list_sensors():
    """
    API: Obtener lista de sensores en formato JSON.
    """
    try:
        sensors = sensor_model.find_all()
        return jsonify({'success': True, 'data': sensors})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/lecturas', methods=['POST'])
def api_create_reading():
    """
    API: Crear nueva lectura desde dispositivo IoT.
    Espera datos en formato JSON.
    """
    try:
        data = request.get_json()
        reading_id = reading_model.create(data)
        return jsonify({'success': True, 'reading_id': str(reading_id)}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


# ============================================================================
# MANEJO DE ERRORES
# ============================================================================

@app.errorhandler(404)
def page_not_found(e):
    """Manejador para páginas no encontradas."""
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def internal_error(e):
    """Manejador para errores internos del servidor."""
    return render_template('errors/500.html'), 500


# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == '__main__':
    # Modo de desarrollo - cambiar a False en producción
    debug_mode = os.getenv('DEBUG', 'True') == 'True'
    port = int(os.getenv('PORT', 5000))
    
    print("=" * 60)
    print("🌍 Sistema de Monitoreo Ambiental IoT")
    print("=" * 60)
    print(f"📡 Servidor ejecutándose en: http://localhost:{port}")
    print(f"🔧 Modo debug: {debug_mode}")
    print("=" * 60)
    
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
