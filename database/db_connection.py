#!/usr/bin/env python3
"""
Manejo de conexiones a PostgreSQL
database/db_connection.py
"""

import psycopg2
from psycopg2.extras import RealDictCursor

class DatabaseConnection:
    def __init__(self):
        self.connection = None
        self.cursor = None
        
    def connect(self, host, port, database, user, password):
        """Conectar a PostgreSQL"""
        try:
            self.connection = psycopg2.connect(
                host=host,
                port=port,
                database=database,
                user=user,
                password=password,
                cursor_factory=RealDictCursor
            )
            self.cursor = self.connection.cursor()
            return True
        except Exception as e:
            print(f"Error de conexión: {e}")
            return False
    
    def disconnect(self):
        """Desconectar de la base de datos"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            
    def get_tables(self):
        """Obtener lista de tablas de la base de datos"""
        try:
            query = """
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_type = 'BASE TABLE'
                ORDER BY table_name
            """
            self.cursor.execute(query)
            result = self.cursor.fetchall()
            return [row['table_name'] for row in result]
        except Exception as e:
            print(f"Error obteniendo tablas: {e}")
            return []
    
    def get_table_columns(self, table_name):
        """Obtener información de columnas de una tabla"""
        try:
            query = """
                SELECT 
                    column_name,
                    data_type,
                    is_nullable,
                    column_default,
                    character_maximum_length,
                    numeric_precision,
                    numeric_scale
                FROM information_schema.columns 
                WHERE table_name = %s 
                AND table_schema = 'public'
                ORDER BY ordinal_position
            """
            self.cursor.execute(query, (table_name,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo columnas de {table_name}: {e}")
            return []
    
    def get_table_foreign_keys(self, table_name):
        """Obtener claves foráneas de una tabla"""
        try:
            query = """
                SELECT
                    kcu.column_name,
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name,
                    rc.constraint_name
                FROM 
                    information_schema.table_constraints AS tc 
                    JOIN information_schema.key_column_usage AS kcu
                      ON tc.constraint_name = kcu.constraint_name
                      AND tc.table_schema = kcu.table_schema
                    JOIN information_schema.constraint_column_usage AS ccu
                      ON ccu.constraint_name = tc.constraint_name
                      AND ccu.table_schema = tc.table_schema
                    JOIN information_schema.referential_constraints AS rc
                      ON tc.constraint_name = rc.constraint_name
                WHERE tc.constraint_type = 'FOREIGN KEY' 
                AND tc.table_name = %s
                AND tc.table_schema = 'public'
            """
            self.cursor.execute(query, (table_name,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo foreign keys de {table_name}: {e}")
            return []
    
    def get_table_primary_key(self, table_name):
        """Obtener clave primaria de una tabla"""
        try:
            query = """
                SELECT kcu.column_name
                FROM information_schema.table_constraints tc
                JOIN information_schema.key_column_usage kcu 
                    ON tc.constraint_name = kcu.constraint_name
                    AND tc.table_schema = kcu.table_schema
                WHERE tc.constraint_type = 'PRIMARY KEY'
                AND tc.table_name = %s
                AND tc.table_schema = 'public'
                ORDER BY kcu.ordinal_position
            """
            self.cursor.execute(query, (table_name,))
            result = self.cursor.fetchall()
            return [row['column_name'] for row in result]
        except Exception as e:
            print(f"Error obteniendo primary key de {table_name}: {e}")
            return []
    
    def get_tables_referencing(self, table_name):
        """Obtener tablas que referencian a esta tabla (para relaciones hasMany)"""
        try:
            query = """
                SELECT DISTINCT
                    tc.table_name as referencing_table,
                    kcu.column_name as referencing_column
                FROM 
                    information_schema.table_constraints AS tc 
                    JOIN information_schema.key_column_usage AS kcu
                      ON tc.constraint_name = kcu.constraint_name
                      AND tc.table_schema = kcu.table_schema
                    JOIN information_schema.constraint_column_usage AS ccu
                      ON ccu.constraint_name = tc.constraint_name
                      AND ccu.table_schema = tc.table_schema
                WHERE tc.constraint_type = 'FOREIGN KEY'
                AND ccu.table_name = %s
                AND tc.table_schema = 'public'
                AND ccu.table_schema = 'public'
            """
            self.cursor.execute(query, (table_name,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo tablas que referencian {table_name}: {e}")
            return []
    
    def table_exists(self, table_name):
        """Verificar si una tabla existe"""
        try:
            query = """
                SELECT EXISTS (
                    SELECT 1 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = %s
                )
            """
            self.cursor.execute(query, (table_name,))
            result = self.cursor.fetchone()
            return result['exists'] if result else False
        except Exception as e:
            print(f"Error verificando existencia de tabla {table_name}: {e}")
            return False
