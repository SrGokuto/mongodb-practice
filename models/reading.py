"""
Modelo para gestionar las lecturas de los sensores ambientales.
Implementa operaciones CRUD completas sobre la colección de lecturas.
"""

from bson import ObjectId
from datetime import datetime


class Reading:
    """
    Clase para gestionar lecturas de sensores ambientales en MongoDB.
    
    Atributos:
        collection: Colección de MongoDB para lecturas
    """
    
    def __init__(self, db):
        """
        Inicializa el modelo de Reading.
        
        Args:
            db: Objeto de base de datos de pymongo
        """
        self.collection = db['readings']
    
    def create(self, reading_data):
        """
        Crea una nueva lectura en la base de datos.
        
        Args:
            reading_data (dict): Diccionario con los datos de la lectura
                - sensor_id (str): ID del sensor que generó la lectura
                - temperatura (float): Temperatura en grados Celsius
                - humedad (float): Humedad relativa en porcentaje
                - presion (float): Presión atmosférica en hPa
                - calidad_aire (str): Calidad del aire (Buena, Moderada, Mala, etc.)
                - co2 (float): Nivel de CO2 en ppm
                - particulas_pm25 (float): Partículas PM2.5 en µg/m³
                - observaciones (str): Observaciones adicionales
        
        Returns:
            str: ID de la lectura creada
        """
        # Agregar timestamp de registro
        reading_data['fecha_registro'] = datetime.now()
        
        # Insertar en la base de datos
        result = self.collection.insert_one(reading_data)
        return str(result.inserted_id)
    
    def find_all(self, limit=100):
        """
        Obtiene todas las lecturas de la base de datos.
        
        Args:
            limit (int): Número máximo de lecturas a retornar
        
        Returns:
            list: Lista de lecturas ordenadas por fecha (más recientes primero)
        """
        readings = list(
            self.collection.find()
            .sort('fecha_registro', -1)
            .limit(limit)
        )
        
        # Convertir ObjectId a string
        for reading in readings:
            reading['_id'] = str(reading['_id'])
        
        return readings
    
    def find_by_id(self, reading_id):
        """
        Busca una lectura por su ID.
        
        Args:
            reading_id (str): ID de la lectura
        
        Returns:
            dict: Datos de la lectura o None si no existe
        """
        try:
            reading = self.collection.find_one({'_id': ObjectId(reading_id)})
            if reading:
                reading['_id'] = str(reading['_id'])
            return reading
        except Exception as e:
            print(f"Error al buscar lectura: {e}")
            return None
    
    def find_by_sensor(self, sensor_id, limit=50):
        """
        Obtiene todas las lecturas de un sensor específico.
        
        Args:
            sensor_id (str): ID del sensor
            limit (int): Número máximo de lecturas a retornar
        
        Returns:
            list: Lista de lecturas del sensor
        """
        readings = list(
            self.collection.find({'sensor_id': sensor_id})
            .sort('fecha_registro', -1)
            .limit(limit)
        )
        
        for reading in readings:
            reading['_id'] = str(reading['_id'])
        
        return readings
    
    def find_by_date_range(self, start_date, end_date, sensor_id=None):
        """
        Busca lecturas en un rango de fechas.
        
        Args:
            start_date (datetime): Fecha inicial
            end_date (datetime): Fecha final
            sensor_id (str, optional): ID del sensor (opcional)
        
        Returns:
            list: Lista de lecturas en el rango especificado
        """
        query = {
            'fecha_registro': {
                '$gte': start_date,
                '$lte': end_date
            }
        }
        
        if sensor_id:
            query['sensor_id'] = sensor_id
        
        readings = list(
            self.collection.find(query)
            .sort('fecha_registro', -1)
        )
        
        for reading in readings:
            reading['_id'] = str(reading['_id'])
        
        return readings
    
    def update(self, reading_id, update_data):
        """
        Actualiza una lectura existente.
        
        Args:
            reading_id (str): ID de la lectura a actualizar
            update_data (dict): Diccionario con los datos a actualizar
        
        Returns:
            bool: True si se actualizó correctamente, False en caso contrario
        """
        try:
            # Agregar fecha de modificación
            update_data['fecha_modificacion'] = datetime.now()
            
            result = self.collection.update_one(
                {'_id': ObjectId(reading_id)},
                {'$set': update_data}
            )
            
            return result.modified_count > 0
        except Exception as e:
            print(f"Error al actualizar lectura: {e}")
            return False
    
    def delete(self, reading_id):
        """
        Elimina una lectura de la base de datos.
        
        Args:
            reading_id (str): ID de la lectura a eliminar
        
        Returns:
            bool: True si se eliminó correctamente, False en caso contrario
        """
        try:
            result = self.collection.delete_one({'_id': ObjectId(reading_id)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error al eliminar lectura: {e}")
            return False
    
    def delete_by_sensor(self, sensor_id):
        """
        Elimina todas las lecturas de un sensor específico.
        Útil cuando se elimina un sensor.
        
        Args:
            sensor_id (str): ID del sensor
        
        Returns:
            int: Número de lecturas eliminadas
        """
        try:
            result = self.collection.delete_many({'sensor_id': sensor_id})
            return result.deleted_count
        except Exception as e:
            print(f"Error al eliminar lecturas del sensor: {e}")
            return 0
    
    def count_all(self):
        """
        Cuenta el total de lecturas en la base de datos.
        
        Returns:
            int: Número total de lecturas
        """
        return self.collection.count_documents({})
    
    def count_by_sensor(self, sensor_id):
        """
        Cuenta el número de lecturas de un sensor específico.
        
        Args:
            sensor_id (str): ID del sensor
        
        Returns:
            int: Número de lecturas del sensor
        """
        return self.collection.count_documents({'sensor_id': sensor_id})
    
    def get_latest_by_sensor(self, sensor_id):
        """
        Obtiene la lectura más reciente de un sensor.
        
        Args:
            sensor_id (str): ID del sensor
        
        Returns:
            dict: Última lectura del sensor o None si no hay lecturas
        """
        reading = self.collection.find_one(
            {'sensor_id': sensor_id},
            sort=[('fecha_registro', -1)]
        )
        
        if reading:
            reading['_id'] = str(reading['_id'])
        
        return reading
    
    def get_statistics_by_sensor(self, sensor_id):
        """
        Obtiene estadísticas de las lecturas de un sensor.
        
        Args:
            sensor_id (str): ID del sensor
        
        Returns:
            dict: Estadísticas calculadas (promedios, máximos, mínimos)
        """
        try:
            pipeline = [
                {'$match': {'sensor_id': sensor_id}},
                {'$group': {
                    '_id': '$sensor_id',
                    'temperatura_promedio': {'$avg': '$temperatura'},
                    'temperatura_max': {'$max': '$temperatura'},
                    'temperatura_min': {'$min': '$temperatura'},
                    'humedad_promedio': {'$avg': '$humedad'},
                    'humedad_max': {'$max': '$humedad'},
                    'humedad_min': {'$min': '$humedad'},
                    'presion_promedio': {'$avg': '$presion'},
                    'co2_promedio': {'$avg': '$co2'},
                    'pm25_promedio': {'$avg': '$particulas_pm25'},
                    'total_lecturas': {'$sum': 1}
                }}
            ]
            
            result = list(self.collection.aggregate(pipeline))
            
            if result:
                return result[0]
            return None
            
        except Exception as e:
            print(f"Error al calcular estadísticas: {e}")
            return None
