#!/usr/bin/env python3
"""
Script para exportar la base de datos MongoDB.
Exporta las colecciones a formato JSON y BSON.

Uso:
    python export_database.py [--format json|bson|both]
"""

import os
import json
import subprocess
from datetime import datetime
from config.database import MongoDBConnection
from dotenv import load_dotenv
import argparse

# Cargar variables de entorno
load_dotenv()


def create_exports_directory():
    """
    Crea el directorio para almacenar las exportaciones.
    """
    exports_dir = 'exports'
    if not os.path.exists(exports_dir):
        os.makedirs(exports_dir)
        print(f"✅ Directorio '{exports_dir}' creado")
    return exports_dir


def export_to_json(db, collection_name, output_file):
    """
    Exporta una colección a formato JSON.
    
    Args:
        db: Objeto de base de datos
        collection_name (str): Nombre de la colección
        output_file (str): Ruta del archivo de salida
    """
    try:
        collection = db[collection_name]
        documents = list(collection.find())
        
        # Convertir ObjectId a string para serialización JSON
        for doc in documents:
            if '_id' in doc:
                doc['_id'] = str(doc['_id'])
            # Convertir fechas a string
            for key, value in doc.items():
                if isinstance(value, datetime):
                    doc[key] = value.isoformat()
        
        # Escribir al archivo JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(documents, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Exportado '{collection_name}' a {output_file} ({len(documents)} documentos)")
        return True
        
    except Exception as e:
        print(f"❌ Error al exportar '{collection_name}' a JSON: {e}")
        return False


def export_to_bson(collection_name, output_file):
    """
    Exporta una colección a formato BSON usando mongoexport.
    
    Args:
        collection_name (str): Nombre de la colección
        output_file (str): Ruta del archivo de salida
    """
    try:
        mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
        db_name = os.getenv('MONGO_DB_NAME', 'monitoreo_ambiental')
        
        # Comando mongoexport
        command = [
            'mongoexport',
            '--uri', mongo_uri,
            '--db', db_name,
            '--collection', collection_name,
            '--out', output_file
        ]
        
        # Ejecutar comando
        result = subprocess.run(command, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ Exportado '{collection_name}' a {output_file} usando mongoexport")
            return True
        else:
            print(f"⚠️  mongoexport no disponible, usando método alternativo para {collection_name}")
            return False
            
    except FileNotFoundError:
        print(f"⚠️  mongoexport no encontrado en el sistema")
        return False
    except Exception as e:
        print(f"❌ Error al exportar '{collection_name}' a BSON: {e}")
        return False


def export_collection_to_bson_manual(db, collection_name, output_file):
    """
    Exporta una colección a formato JSON simulando BSON (cuando mongoexport no está disponible).
    
    Args:
        db: Objeto de base de datos
        collection_name (str): Nombre de la colección
        output_file (str): Ruta del archivo de salida
    """
    try:
        collection = db[collection_name]
        documents = list(collection.find())
        
        # Convertir a formato JSON extendido de MongoDB
        with open(output_file, 'w', encoding='utf-8') as f:
            for doc in documents:
                # Convertir ObjectId a formato extendido
                if '_id' in doc:
                    doc['_id'] = {'$oid': str(doc['_id'])}
                # Convertir fechas a formato extendido
                for key, value in doc.items():
                    if isinstance(value, datetime):
                        doc[key] = {'$date': value.isoformat()}
                
                # Escribir cada documento en una línea (formato JSONL)
                f.write(json.dumps(doc, ensure_ascii=False) + '\n')
        
        print(f"✅ Exportado '{collection_name}' a {output_file} (formato JSONL)")
        return True
        
    except Exception as e:
        print(f"❌ Error al exportar '{collection_name}': {e}")
        return False


def main():
    """
    Función principal del script de exportación.
    """
    # Configurar argumentos de línea de comandos
    parser = argparse.ArgumentParser(description='Exportar base de datos MongoDB')
    parser.add_argument('--format', choices=['json', 'bson', 'both'], default='both',
                       help='Formato de exportación (json, bson o both)')
    args = parser.parse_args()
    
    print("=" * 70)
    print("🗄️  EXPORTACIÓN DE BASE DE DATOS - Sistema de Monitoreo Ambiental")
    print("=" * 70)
    
    # Conectar a MongoDB
    try:
        db_connection = MongoDBConnection()
        db = db_connection.get_database()
        print(f"✅ Conectado a MongoDB\n")
    except Exception as e:
        print(f"❌ Error al conectar con MongoDB: {e}")
        return
    
    # Crear directorio de exportaciones
    exports_dir = create_exports_directory()
    
    # Timestamp para nombres de archivo
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Colecciones a exportar
    collections = ['sensors', 'readings']
    
    # Contadores
    success_count = 0
    total_operations = 0
    
    print("\n📦 Iniciando exportación...\n")
    
    for collection in collections:
        # Verificar si la colección existe y tiene datos
        if collection not in db.list_collection_names():
            print(f"⚠️  Colección '{collection}' no existe, saltando...")
            continue
        
        count = db[collection].count_documents({})
        if count == 0:
            print(f"⚠️  Colección '{collection}' está vacía, saltando...")
            continue
        
        print(f"\n--- Exportando '{collection}' ({count} documentos) ---")
        
        # Exportar a JSON
        if args.format in ['json', 'both']:
            json_file = os.path.join(exports_dir, f'{collection}_{timestamp}.json')
            total_operations += 1
            if export_to_json(db, collection, json_file):
                success_count += 1
        
        # Exportar a BSON
        if args.format in ['bson', 'both']:
            bson_file = os.path.join(exports_dir, f'{collection}_{timestamp}.bson')
            total_operations += 1
            
            # Intentar con mongoexport primero
            if not export_to_bson(collection, bson_file):
                # Si falla, usar método manual (JSONL)
                jsonl_file = os.path.join(exports_dir, f'{collection}_{timestamp}.jsonl')
                if export_collection_to_bson_manual(db, collection, jsonl_file):
                    success_count += 1
            else:
                success_count += 1
    
    # Resumen final
    print("\n" + "=" * 70)
    print(f"📊 RESUMEN DE EXPORTACIÓN")
    print("=" * 70)
    print(f"✅ Operaciones exitosas: {success_count}/{total_operations}")
    print(f"📁 Archivos guardados en: {os.path.abspath(exports_dir)}")
    print(f"🕐 Timestamp: {timestamp}")
    print("=" * 70)
    
    # Cerrar conexión
    db_connection.close_connection()
    print("\n✅ Exportación completada")


if __name__ == '__main__':
    main()
