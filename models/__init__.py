"""
Paquete de modelos.
Contiene las clases para interactuar con las colecciones de MongoDB.
"""

from .sensor import Sensor
from .reading import Reading

__all__ = ['Sensor', 'Reading']
