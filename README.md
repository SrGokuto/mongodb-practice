# 🌍 Sistema de Monitoreo Ambiental IoT

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![MongoDB](https://img.shields.io/badge/MongoDB-6.0+-brightgreen.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**Aplicación web de monitoreo ambiental IoT** desarrollada con Python, Flask y MongoDB. Sistema completo de gestión de sensores y lecturas ambientales con operaciones CRUD completas.

---

## 📋 Descripción del Proyecto

Este proyecto es una aplicación web completa para el monitoreo de condiciones ambientales a través de sensores IoT. Permite registrar, consultar, actualizar y eliminar información sobre sensores y sus lecturas ambientales (temperatura, humedad, calidad del aire, etc.).

### 🎯 Características Principales

- ✅ **CRUD Completo** para sensores y lecturas
- 🗄️ **Conexión con MongoDB** con manejo de errores robusto
- 📊 **Dashboard** con estadísticas en tiempo real
- 🎨 **Interfaz moderna** con Bootstrap 5
- 📤 **Exportación de datos** a JSON y BSON
- 🌱 **Script de población** de base de datos con datos de prueba
- 📡 **API REST** para integración con dispositivos IoT
- 📝 **Código documentado** con docstrings completos

---

## 🛠️ Tecnologías Utilizadas

- **Backend:** Python 3.8+, Flask 3.0
- **Base de Datos:** MongoDB 6.0+
- **Frontend:** HTML5, CSS3, Bootstrap 5, Bootstrap Icons
- **Librerías Python:**
  - Flask - Framework web
  - pymongo - Driver de MongoDB
  - python-dotenv - Gestión de variables de entorno
  - bson - Manejo de formato BSON

---

## 📁 Estructura del Proyecto

```
proyecto_mini/
├── app.py                    # Aplicación principal Flask
├── requirements.txt          # Dependencias del proyecto
├── .env.example             # Ejemplo de variables de entorno
├── .gitignore               # Archivos ignorados por Git
├── export_database.py       # Script de exportación de BD
├── seed_database.py         # Script para poblar BD con datos de prueba
├── README.md                # Este archivo
│
├── config/                  # Configuración
│   ├── __init__.py
│   └── database.py          # Conexión a MongoDB
│
├── models/                  # Modelos de datos
│   ├── __init__.py
│   ├── sensor.py            # Modelo de Sensor
│   └── reading.py           # Modelo de Lectura
│
└── templates/               # Plantillas HTML
    ├── base.html            # Plantilla base
    ├── index.html           # Dashboard principal
    ├── sensors/             # Templates de sensores
    │   ├── list.html        # Listar sensores
    │   ├── create.html      # Crear sensor
    │   ├── view.html        # Ver detalle
    │   └── edit.html        # Editar sensor
    ├── readings/            # Templates de lecturas
    │   ├── list.html        # Listar lecturas
    │   ├── create.html      # Crear lectura
    │   ├── view.html        # Ver detalle
    │   └── edit.html        # Editar lectura
    └── errors/              # Páginas de error
        ├── 404.html         # Error 404
        └── 500.html         # Error 500
```

---

## 🚀 Instalación y Configuración

### Prerequisitos

1. **Python 3.8 o superior**
2. **MongoDB 6.0 o superior** (instalado y ejecutándose)
3. **pip** (gestor de paquetes de Python)

### Paso 1: Clonar o Descargar el Proyecto

```bash
cd proyecto_mini
```

### Paso 2: Crear Entorno Virtual (Recomendado)

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar Variables de Entorno

1. Copiar el archivo de ejemplo:
```bash
cp .env.example .env
```

2. Editar `.env` con tus configuraciones:
```bash
# Configuración de MongoDB
MONGO_URI=mongodb://localhost:27017/
MONGO_DB_NAME=monitoreo_ambiental

# Configuración de la aplicación
SECRET_KEY=tu_clave_secreta_super_segura
DEBUG=True
PORT=5000
```

### Paso 5: Iniciar MongoDB

```bash
# Linux (systemd)
sudo systemctl start mongod

# macOS (Homebrew)
brew services start mongodb-community

# Windows
# Ejecutar mongod.exe desde la carpeta de instalación
```

### Paso 6: Poblar la Base de Datos (Opcional)

Para agregar datos de prueba:

```bash
python seed_database.py
```

Este script creará:
- 6 sensores de ejemplo
- 15 lecturas por sensor (90 lecturas totales)

---

## ▶️ Ejecución de la Aplicación

### Modo Desarrollo

```bash
python app.py
```

La aplicación estará disponible en: **http://localhost:5000**

### Modo Producción

Para producción, se recomienda usar un servidor WSGI como Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

## 📖 Uso de la Aplicación

### Dashboard Principal

Accede a `http://localhost:5000` para ver:
- Total de sensores registrados
- Total de lecturas registradas
- Sensores activos
- Accesos rápidos a funcionalidades

### Gestión de Sensores

#### Crear Sensor
1. Navega a **Sensores → Nuevo Sensor**
2. Completa el formulario:
   - Nombre del sensor
   - Tipo (Temperatura, Humedad, Multisensor, etc.)
   - Ubicación
   - Coordenadas GPS (opcional)
   - Descripción
   - Estado (Activo/Inactivo)
3. Haz clic en **Guardar Sensor**

#### Ver/Editar/Eliminar Sensor
- **Ver todos:** Sensores → Ver lista completa
- **Ver detalles:** Click en cualquier sensor
- **Editar:** Click en botón **Editar**
- **Eliminar:** Click en botón **Eliminar** (confirmación requerida)

### Gestión de Lecturas

#### Crear Lectura
1. Navega a **Lecturas → Nueva Lectura**
2. Selecciona un sensor activo
3. Ingresa los datos:
   - Temperatura (°C)
   - Humedad (%)
   - Presión atmosférica (hPa)
   - Calidad del aire
   - CO₂ (ppm)
   - Partículas PM2.5 (µg/m³)
   - Observaciones
4. Haz clic en **Guardar Lectura**

#### Ver/Editar/Eliminar Lectura
- **Ver todas:** Lecturas → Ver lista completa
- **Ver detalles:** Click en ícono de ojo
- **Editar:** Click en ícono de lápiz
- **Eliminar:** Click en ícono de papelera (confirmación requerida)

---

## 💾 Exportación de Base de Datos

### Exportar a JSON y BSON

```bash
# Exportar ambos formatos
python export_database.py --format both

# Solo JSON
python export_database.py --format json

# Solo BSON
python export_database.py --format bson
```

Los archivos se guardarán en la carpeta `exports/` con timestamp:
- `sensors_YYYYMMDD_HHMMSS.json`
- `readings_YYYYMMDD_HHMMSS.json`
- `sensors_YYYYMMDD_HHMMSS.bson` (o .jsonl si mongoexport no está disponible)
- `readings_YYYYMMDD_HHMMSS.bson` (o .jsonl si mongoexport no está disponible)

---

## 🔌 API REST

La aplicación incluye endpoints REST para integración con dispositivos IoT:

### Listar Sensores
```http
GET /api/sensores
```

**Respuesta:**
```json
{
  "success": true,
  "data": [
    {
      "_id": "...",
      "nombre": "Sensor-Oficina-01",
      "tipo": "Multisensor",
      "ubicacion": "Edificio A - Piso 3",
      "activo": true
    }
  ]
}
```

### Crear Lectura desde IoT
```http
POST /api/lecturas
Content-Type: application/json

{
  "sensor_id": "60f7b3b3b3b3b3b3b3b3b3b3",
  "temperatura": 23.5,
  "humedad": 55.2,
  "presion": 1013.25,
  "calidad_aire": "Buena",
  "co2": 450,
  "particulas_pm25": 12.3
}
```

**Respuesta:**
```json
{
  "success": true,
  "reading_id": "60f7b3b3b3b3b3b3b3b3b3b4"
}
```

---

## 📊 Operaciones CRUD Implementadas

### ✅ Sensores (Sensors)

| Operación | Método | Ruta | Descripción |
|-----------|--------|------|-------------|
| **Create** | POST | `/sensores/nuevo` | Crear nuevo sensor |
| **Read** | GET | `/sensores` | Listar todos los sensores |
| **Read** | GET | `/sensores/<id>` | Ver detalles de un sensor |
| **Update** | POST | `/sensores/<id>/editar` | Actualizar sensor |
| **Delete** | POST | `/sensores/<id>/eliminar` | Eliminar sensor |

### ✅ Lecturas (Readings)

| Operación | Método | Ruta | Descripción |
|-----------|--------|------|-------------|
| **Create** | POST | `/lecturas/nueva` | Crear nueva lectura |
| **Read** | GET | `/lecturas` | Listar todas las lecturas |
| **Read** | GET | `/lecturas/<id>` | Ver detalles de una lectura |
| **Update** | POST | `/lecturas/<id>/editar` | Actualizar lectura |
| **Delete** | POST | `/lecturas/<id>/eliminar` | Eliminar lectura |

---

## 🗄️ Esquema de Base de Datos

### Colección: `sensors`

```javascript
{
  "_id": ObjectId,
  "nombre": String,
  "tipo": String,  // Temperatura, Humedad, Multisensor, etc.
  "ubicacion": String,
  "latitud": Number,
  "longitud": Number,
  "activo": Boolean,
  "descripcion": String,
  "fecha_creacion": Date,
  "fecha_actualizacion": Date
}
```

### Colección: `readings`

```javascript
{
  "_id": ObjectId,
  "sensor_id": String,  // Referencia al sensor
  "temperatura": Number,  // °C
  "humedad": Number,  // %
  "presion": Number,  // hPa
  "calidad_aire": String,  // Buena, Moderada, Dañina, etc.
  "co2": Number,  // ppm
  "particulas_pm25": Number,  // µg/m³
  "observaciones": String,
  "fecha_registro": Date
}
```

---

## 🧪 Pruebas

### Verificar Conexión a MongoDB

```python
from config.database import MongoDBConnection

db_connection = MongoDBConnection()
if db_connection.test_connection():
    print("✅ Conexión exitosa")
else:
    print("❌ Error de conexión")
```

### Probar CRUD

Usa el script `seed_database.py` para crear datos de prueba y luego accede a la aplicación web para verificar todas las operaciones CRUD.

---

## ⚠️ Solución de Problemas

### MongoDB no conecta

```bash
# Verificar que MongoDB esté ejecutándose
sudo systemctl status mongod  # Linux
brew services list  # macOS

# Verificar puerto
netstat -tuln | grep 27017
```

### Error de importación de módulos

```bash
# Reinstalar dependencias
pip install --force-reinstall -r requirements.txt
```

### Puerto 5000 en uso

Cambia el puerto en `.env`:
```bash
PORT=8000
```

---

## 📝 Documentación del Código

Todo el código está completamente documentado con docstrings siguiendo el estándar PEP 257:

```python
def create(self, sensor_data):
    """
    Crea un nuevo sensor en la base de datos.
    
    Args:
        sensor_data (dict): Diccionario con los datos del sensor
    
    Returns:
        str: ID del sensor creado
    """
```

---

## 🤝 Contribuciones

Este es un proyecto educativo. Si encuentras errores o mejoras:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/MejorFeature`)
3. Commit tus cambios (`git commit -m 'Agrega MejorFeature'`)
4. Push a la rama (`git push origin feature/MejorFeature`)
5. Abre un Pull Request

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 👥 Autor

Sistema de Monitoreo Ambiental IoT
Proyecto educativo - 2025

---

## 📚 Referencias

- [Flask Documentation](https://flask.palletsprojects.com/)
- [PyMongo Documentation](https://pymongo.readthedocs.io/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Bootstrap 5 Documentation](https://getbootstrap.com/docs/5.3/)

---

## 🎓 Requisitos del Proyecto (Cumplidos)

- ✅ **Conexión con MongoDB** - Implementada con manejo de errores
- ✅ **CRUD Completo** - Create, Read, Update, Delete para sensores y lecturas
- ✅ **Exportar base de datos** - Script de exportación a .json y .bson
- ✅ **Código documentado** - Docstrings completos en todo el código
- ✅ **Tema IoT** - Sistema de monitoreo ambiental IoT
- ✅ **Desarrollado en Python** - Python 3.8+ con Flask

---

**¡Gracias por usar el Sistema de Monitoreo Ambiental IoT! 🌍**
# mongodb-practice
