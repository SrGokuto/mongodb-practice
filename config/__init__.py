"""
Paquete de configuración.
Contiene módulos para la configuración de la base de datos y la aplicación.
"""

from .database import MongoDBConnection, get_db

__all__ = ['MongoDBConnection', 'get_db']
