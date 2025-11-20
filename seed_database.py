#!/usr/bin/env python3
"""
Script para poblar la base de datos con datos de ejemplo.
Crea sensores y lecturas de prueba para el sistema de monitoreo ambiental.

Uso:
    python seed_database.py
"""

from config.database import MongoDBConnection
from models.sensor import Sensor
from models.reading import Reading
from datetime import datetime, timedelta
import random


def create_sample_sensors(sensor_model):
    """
    Crea sensores de ejemplo en la base de datos.
    
    Args:
        sensor_model: Instancia del modelo Sensor
    
    Returns:
        list: Lista de IDs de sensores creados
    """
    print("\n📡 Creando sensores de ejemplo...")
    
    sensors_data = [
        {
            'nombre': 'Sensor-Oficina-Principal',
            'tipo': 'Multisensor',
            'ubicacion': 'Edificio A - Piso 3 - Oficina Principal',
            'latitud': 40.416775,
            'longitud': -3.703790,
            'activo': True,
            'descripcion': 'Sensor principal de monitoreo ambiental en la oficina'
        },
        {
            'nombre': 'Sensor-Laboratorio-01',
            'tipo': 'Calidad Aire',
            'ubicacion': 'Edificio B - Planta Baja - Laboratorio',
            'latitud': 40.417000,
            'longitud': -3.704000,
            'activo': True,
            'descripcion': 'Monitoreo de calidad del aire en laboratorio de análisis'
        },
        {
            'nombre': 'Sensor-Sala-Reuniones',
            'tipo': 'CO2',
            'ubicacion': 'Edificio A - Piso 2 - Sala de Reuniones',
            'latitud': 40.416500,
            'longitud': -3.703500,
            'activo': True,
            'descripcion': 'Control de niveles de CO2 en sala de reuniones'
        },
        {
            'nombre': 'Sensor-Almacén',
            'tipo': 'Temperatura',
            'ubicacion': 'Edificio C - Planta Baja - Almacén',
            'latitud': 40.416200,
            'longitud': -3.703200,
            'activo': True,
            'descripcion': 'Control de temperatura en almacén de equipos'
        },
        {
            'nombre': 'Sensor-Exterior',
            'tipo': 'Multisensor',
            'ubicacion': 'Exterior - Jardín Principal',
            'latitud': 40.416900,
            'longitud': -3.703900,
            'activo': True,
            'descripcion': 'Estación meteorológica exterior para referencia ambiental'
        },
        {
            'nombre': 'Sensor-Datacenter',
            'tipo': 'Temperatura',
            'ubicacion': 'Edificio A - Sótano - Centro de Datos',
            'latitud': 40.416400,
            'longitud': -3.703400,
            'activo': False,
            'descripcion': 'Sensor de temperatura en el centro de datos (en mantenimiento)'
        }
    ]
    
    sensor_ids = []
    for sensor_data in sensors_data:
        try:
            sensor_id = sensor_model.create(sensor_data)
            sensor_ids.append(sensor_id)
            print(f"  ✅ Sensor creado: {sensor_data['nombre']} (ID: {sensor_id})")
        except Exception as e:
            print(f"  ❌ Error al crear sensor {sensor_data['nombre']}: {e}")
    
    return sensor_ids


def create_sample_readings(reading_model, sensor_ids, num_readings_per_sensor=10):
    """
    Crea lecturas de ejemplo para cada sensor.
    
    Args:
        reading_model: Instancia del modelo Reading
        sensor_ids (list): Lista de IDs de sensores
        num_readings_per_sensor (int): Número de lecturas por sensor
    """
    print(f"\n📊 Creando {num_readings_per_sensor} lecturas por sensor...")
    
    calidades_aire = ['Buena', 'Buena', 'Buena', 'Moderada', 'Moderada', 'Dañina para grupos sensibles']
    
    total_created = 0
    
    for sensor_id in sensor_ids:
        for i in range(num_readings_per_sensor):
            # Generar datos aleatorios realistas
            temperatura = round(random.uniform(18.0, 28.0), 1)
            humedad = round(random.uniform(35.0, 70.0), 1)
            presion = round(random.uniform(1010.0, 1020.0), 2)
            co2 = random.randint(350, 800)
            pm25 = round(random.uniform(5.0, 35.0), 1)
            
            # Ajustar calidad del aire según CO2 y PM2.5
            if co2 > 700 or pm25 > 25:
                calidad = 'Moderada'
            elif co2 > 600 or pm25 > 15:
                calidad = random.choice(['Buena', 'Moderada'])
            else:
                calidad = 'Buena'
            
            reading_data = {
                'sensor_id': sensor_id,
                'temperatura': temperatura,
                'humedad': humedad,
                'presion': presion,
                'calidad_aire': calidad,
                'co2': co2,
                'particulas_pm25': pm25,
                'observaciones': f'Lectura automática #{i+1}'
            }
            
            try:
                reading_id = reading_model.create(reading_data)
                total_created += 1
                
                # Actualizar la fecha de registro para simular lecturas pasadas
                # (hacemos esto después de crear para tener timestamps variados)
                days_ago = random.randint(0, 7)
                hours_ago = random.randint(0, 23)
                fake_date = datetime.now() - timedelta(days=days_ago, hours=hours_ago)
                reading_model.collection.update_one(
                    {'_id': reading_model.collection.find_one({'_id': reading_model.collection.find_one({'sensor_id': sensor_id}, sort=[('fecha_registro', -1)])['_id']})['_id']},
                    {'$set': {'fecha_registro': fake_date}}
                )
                
            except Exception as e:
                print(f"  ❌ Error al crear lectura para sensor {sensor_id}: {e}")
    
    print(f"  ✅ Total de lecturas creadas: {total_created}")


def clear_database(db):
    """
    Limpia todas las colecciones de la base de datos.
    
    Args:
        db: Objeto de base de datos
    """
    print("\n🗑️  Limpiando base de datos...")
    
    try:
        db['sensors'].delete_many({})
        db['readings'].delete_many({})
        print("  ✅ Base de datos limpiada")
    except Exception as e:
        print(f"  ❌ Error al limpiar base de datos: {e}")


def display_summary(db):
    """
    Muestra un resumen de los datos en la base de datos.
    
    Args:
        db: Objeto de base de datos
    """
    print("\n" + "=" * 70)
    print("📊 RESUMEN DE DATOS")
    print("=" * 70)
    
    total_sensors = db['sensors'].count_documents({})
    active_sensors = db['sensors'].count_documents({'activo': True})
    total_readings = db['readings'].count_documents({})
    
    print(f"  🔹 Total de sensores: {total_sensors}")
    print(f"  🔹 Sensores activos: {active_sensors}")
    print(f"  🔹 Total de lecturas: {total_readings}")
    
    if total_sensors > 0:
        print("\n  📡 Sensores registrados:")
        sensors = db['sensors'].find()
        for sensor in sensors:
            status = "🟢" if sensor.get('activo', False) else "🔴"
            print(f"    {status} {sensor['nombre']} - {sensor['tipo']}")
    
    print("=" * 70)


def main():
    """
    Función principal del script de población de datos.
    """
    print("=" * 70)
    print("🌱 POBLACIÓN DE BASE DE DATOS - Sistema de Monitoreo Ambiental")
    print("=" * 70)
    
    # Conectar a MongoDB
    try:
        db_connection = MongoDBConnection()
        db = db_connection.get_database()
        print("✅ Conectado a MongoDB")
    except Exception as e:
        print(f"❌ Error al conectar con MongoDB: {e}")
        print("⚠️  Asegúrate de que MongoDB esté ejecutándose")
        return
    
    # Preguntar si desea limpiar la base de datos
    print("\n⚠️  ¿Deseas limpiar la base de datos antes de poblarla?")
    print("   Esto eliminará TODOS los sensores y lecturas existentes.")
    response = input("   Escribe 'si' para confirmar: ").lower().strip()
    
    if response in ['si', 'sí', 's', 'yes', 'y']:
        clear_database(db)
    else:
        print("  ℹ️  Se agregarán datos a los existentes")
    
    # Inicializar modelos
    sensor_model = Sensor(db)
    reading_model = Reading(db)
    
    # Crear datos de ejemplo
    sensor_ids = create_sample_sensors(sensor_model)
    
    if sensor_ids:
        create_sample_readings(reading_model, sensor_ids, num_readings_per_sensor=15)
    
    # Crear índices para mejorar rendimiento
    print("\n🔧 Creando índices...")
    try:
        db_connection.create_indexes()
    except Exception as e:
        print(f"⚠️  Advertencia al crear índices: {e}")
    
    # Mostrar resumen
    display_summary(db)
    
    # Cerrar conexión
    db_connection.close_connection()
    
    print("\n✅ Población de base de datos completada exitosamente")
    print("🚀 Ahora puedes ejecutar la aplicación con: python app.py")


if __name__ == '__main__':
    main()
