"""
Modelo para gestionar los sensores ambientales.
Implementa operaciones CRUD completas sobre la colección de sensores.
"""

from bson import ObjectId
from datetime import datetime


class Sensor:
    """
    Clase para gestionar sensores ambientales en MongoDB.
    
    Atributos:
        collection: Colección de MongoDB para sensores
    """
    
    def __init__(self, db):
        """
        Inicializa el modelo de Sensor.
        
        Args:
            db: Objeto de base de datos de pymongo
        """
        self.collection = db['sensors']
    
    def create(self, sensor_data):
        """
        Crea un nuevo sensor en la base de datos.
        
        Args:
            sensor_data (dict): Diccionario con los datos del sensor
                - nombre (str): Nombre del sensor
                - tipo (str): Tipo de sensor (temperatura, humedad, etc.)
                - ubicacion (str): Ubicación física del sensor
                - latitud (float): Coordenada de latitud
                - longitud (float): Coordenada de longitud
                - activo (bool): Estado del sensor
                - descripcion (str): Descripción adicional
        
        Returns:
            str: ID del sensor creado
        """
        # Agregar metadatos de creación
        sensor_data['fecha_creacion'] = datetime.now()
        sensor_data['fecha_actualizacion'] = datetime.now()
        
        # Valores por defecto
        if 'activo' not in sensor_data:
            sensor_data['activo'] = True
        
        # Insertar en la base de datos
        result = self.collection.insert_one(sensor_data)
        return str(result.inserted_id)
    
    def find_all(self, active_only=False):
        """
        Obtiene todos los sensores de la base de datos.
        
        Args:
            active_only (bool): Si es True, solo retorna sensores activos
        
        Returns:
            list: Lista de sensores
        """
        query = {}
        if active_only:
            query['activo'] = True
        
        sensors = list(self.collection.find(query).sort('nombre', 1))
        
        # Convertir ObjectId a string para serialización JSON
        for sensor in sensors:
            sensor['_id'] = str(sensor['_id'])
        
        return sensors
    
    def find_by_id(self, sensor_id):
        """
        Busca un sensor por su ID.
        
        Args:
            sensor_id (str): ID del sensor
        
        Returns:
            dict: Datos del sensor o None si no existe
        """
        try:
            sensor = self.collection.find_one({'_id': ObjectId(sensor_id)})
            if sensor:
                sensor['_id'] = str(sensor['_id'])
            return sensor
        except Exception as e:
            print(f"Error al buscar sensor: {e}")
            return None
    
    def find_by_type(self, sensor_type):
        """
        Busca sensores por tipo.
        
        Args:
            sensor_type (str): Tipo de sensor
        
        Returns:
            list: Lista de sensores del tipo especificado
        """
        sensors = list(self.collection.find({'tipo': sensor_type}).sort('nombre', 1))
        
        for sensor in sensors:
            sensor['_id'] = str(sensor['_id'])
        
        return sensors
    
    def find_by_location(self, location):
        """
        Busca sensores por ubicación.
        
        Args:
            location (str): Ubicación a buscar
        
        Returns:
            list: Lista de sensores en la ubicación especificada
        """
        sensors = list(self.collection.find({'ubicacion': location}).sort('nombre', 1))
        
        for sensor in sensors:
            sensor['_id'] = str(sensor['_id'])
        
        return sensors
    
    def update(self, sensor_id, update_data):
        """
        Actualiza un sensor existente.
        
        Args:
            sensor_id (str): ID del sensor a actualizar
            update_data (dict): Diccionario con los datos a actualizar
        
        Returns:
            bool: True si se actualizó correctamente, False en caso contrario
        """
        try:
            # Agregar fecha de actualización
            update_data['fecha_actualizacion'] = datetime.now()
            
            result = self.collection.update_one(
                {'_id': ObjectId(sensor_id)},
                {'$set': update_data}
            )
            
            return result.modified_count > 0
        except Exception as e:
            print(f"Error al actualizar sensor: {e}")
            return False
    
    def delete(self, sensor_id):
        """
        Elimina un sensor de la base de datos.
        
        Args:
            sensor_id (str): ID del sensor a eliminar
        
        Returns:
            bool: True si se eliminó correctamente, False en caso contrario
        """
        try:
            result = self.collection.delete_one({'_id': ObjectId(sensor_id)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error al eliminar sensor: {e}")
            return False
    
    def count_all(self):
        """
        Cuenta el total de sensores en la base de datos.
        
        Returns:
            int: Número total de sensores
        """
        return self.collection.count_documents({})
    
    def count_active(self):
        """
        Cuenta el número de sensores activos.
        
        Returns:
            int: Número de sensores activos
        """
        return self.collection.count_documents({'activo': True})
    
    def toggle_active(self, sensor_id):
        """
        Cambia el estado activo/inactivo de un sensor.
        
        Args:
            sensor_id (str): ID del sensor
        
        Returns:
            bool: True si se actualizó correctamente, False en caso contrario
        """
        try:
            sensor = self.find_by_id(sensor_id)
            if sensor:
                new_status = not sensor.get('activo', False)
                return self.update(sensor_id, {'activo': new_status})
            return False
        except Exception as e:
            print(f"Error al cambiar estado del sensor: {e}")
            return False
    
    def search(self, search_term):
        """
        Busca sensores por nombre, tipo o ubicación.
        
        Args:
            search_term (str): Término de búsqueda
        
        Returns:
            list: Lista de sensores que coinciden con la búsqueda
        """
        regex_pattern = {'$regex': search_term, '$options': 'i'}
        query = {
            '$or': [
                {'nombre': regex_pattern},
                {'tipo': regex_pattern},
                {'ubicacion': regex_pattern},
                {'descripcion': regex_pattern}
            ]
        }
        
        sensors = list(self.collection.find(query).sort('nombre', 1))
        
        for sensor in sensors:
            sensor['_id'] = str(sensor['_id'])
        
        return sensors
