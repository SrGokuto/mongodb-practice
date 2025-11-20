"""
Módulo de configuración de la base de datos MongoDB.
Maneja la conexión y proporciona acceso a las colecciones.
"""

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import os
from dotenv import load_dotenv
import sys

# Cargar variables de entorno
load_dotenv()


class MongoDBConnection:
    """
    Clase para gestionar la conexión con MongoDB.
    Implementa el patrón Singleton para mantener una única conexión.
    """
    
    _instance = None
    _client = None
    _database = None
    
    def __new__(cls):
        """
        Implementación del patrón Singleton.
        Asegura que solo exista una instancia de la conexión.
        """
        if cls._instance is None:
            cls._instance = super(MongoDBConnection, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """
        Inicializa la conexión a MongoDB si aún no existe.
        """
        if self._client is None:
            self._connect()
    
    def _connect(self):
        """
        Establece la conexión con MongoDB.
        Lee la configuración desde variables de entorno.
        """
        try:
            # Obtener configuración desde variables de entorno
            mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
            db_name = os.getenv('MONGO_DB_NAME', 'monitoreo_ambiental')
            
            # Crear cliente de MongoDB con timeout
            self._client = MongoClient(
                mongo_uri,
                serverSelectionTimeoutMS=5000,  # Timeout de 5 segundos
                connectTimeoutMS=5000
            )
            
            # Verificar la conexión
            self._client.admin.command('ping')
            
            # Obtener la base de datos
            self._database = self._client[db_name]
            
            print(f"✅ Conexión exitosa a MongoDB: {db_name}")
            
        except ConnectionFailure as e:
            print(f"❌ Error de conexión a MongoDB: {e}")
            print("⚠️  Asegúrate de que MongoDB esté ejecutándose.")
            print("💡 Puedes iniciar MongoDB con: sudo systemctl start mongod")
            sys.exit(1)
            
        except ServerSelectionTimeoutError as e:
            print(f"❌ Timeout al conectar con MongoDB: {e}")
            print("⚠️  Verifica que MongoDB esté ejecutándose y accesible.")
            sys.exit(1)
            
        except Exception as e:
            print(f"❌ Error inesperado al conectar con MongoDB: {e}")
            sys.exit(1)
    
    def get_database(self):
        """
        Retorna la instancia de la base de datos.
        
        Returns:
            Database: Objeto de base de datos de pymongo
        """
        if self._database is None:
            self._connect()
        return self._database
    
    def get_collection(self, collection_name):
        """
        Retorna una colección específica de la base de datos.
        
        Args:
            collection_name (str): Nombre de la colección
            
        Returns:
            Collection: Objeto de colección de pymongo
        """
        return self._database[collection_name]
    
    def close_connection(self):
        """
        Cierra la conexión con MongoDB.
        Útil para limpieza al finalizar la aplicación.
        """
        if self._client is not None:
            self._client.close()
            print("🔌 Conexión a MongoDB cerrada.")
            self._client = None
            self._database = None
    
    def test_connection(self):
        """
        Prueba la conexión con MongoDB.
        
        Returns:
            bool: True si la conexión es exitosa, False en caso contrario
        """
        try:
            self._client.admin.command('ping')
            return True
        except Exception as e:
            print(f"❌ Error al probar conexión: {e}")
            return False
    
    def get_collections_list(self):
        """
        Obtiene la lista de todas las colecciones en la base de datos.
        
        Returns:
            list: Lista de nombres de colecciones
        """
        try:
            return self._database.list_collection_names()
        except Exception as e:
            print(f"❌ Error al obtener colecciones: {e}")
            return []
    
    def create_indexes(self):
        """
        Crea índices para mejorar el rendimiento de las consultas.
        """
        try:
            # Índices para la colección de sensores
            sensors_collection = self.get_collection('sensors')
            sensors_collection.create_index('nombre')
            sensors_collection.create_index('tipo')
            sensors_collection.create_index('activo')
            
            # Índices para la colección de lecturas
            readings_collection = self.get_collection('readings')
            readings_collection.create_index('sensor_id')
            readings_collection.create_index('fecha_registro')
            readings_collection.create_index([('sensor_id', 1), ('fecha_registro', -1)])
            
            print("✅ Índices creados exitosamente")
            
        except Exception as e:
            print(f"⚠️  Error al crear índices: {e}")


# Función de utilidad para obtener la base de datos
def get_db():
    """
    Función de utilidad para obtener la instancia de la base de datos.
    
    Returns:
        Database: Objeto de base de datos de pymongo
    """
    connection = MongoDBConnection()
    return connection.get_database()


# Configuración adicional de MongoDB
MONGODB_CONFIG = {
    'max_pool_size': 50,
    'min_pool_size': 10,
    'max_idle_time_ms': 30000,
    'wait_queue_timeout_ms': 5000
}
