#!/usr/bin/env python3
"""
Generador de modelos Laravel
generators/model_generator.py
"""

import os
from datetime import datetime

class ModelGenerator:
    def __init__(self, db_connection, project_path, language_converter, language):
        self.db = db_connection
        self.project_path = project_path
        self.converter = language_converter
        self.language = language
        self.models_path = os.path.join(project_path, "app", "Models")
        
    def generate_model(self, table_name, model_name):
        """Generar un modelo Laravel para una tabla"""
        try:
            # Obtener información de la tabla
            columns = self.db.get_table_columns(table_name)
            foreign_keys = self.db.get_table_foreign_keys(table_name)
            primary_keys = self.db.get_table_primary_key(table_name)
            referencing_tables = self.db.get_tables_referencing(table_name)
            
            # Generar contenido del modelo
            model_content = self._generate_model_content(
                table_name, model_name, columns, foreign_keys, 
                primary_keys, referencing_tables
            )
            
            # Escribir archivo
            model_file_path = os.path.join(self.models_path, f"{model_name}.php")
            
            with open(model_file_path, 'w', encoding='utf-8') as f:
                f.write(model_content)
                
            print(f"Modelo {model_name} generado exitosamente")
            return True
            
        except Exception as e:
            print(f"Error generando modelo {model_name}: {e}")
            return False
    
    def _generate_model_content(self, table_name, model_name, columns, 
                              foreign_keys, primary_keys, referencing_tables):
        """Generar el contenido PHP del modelo"""
        
        # Obtener información procesada
        fillable_fields = self._get_fillable_fields(columns, primary_keys)
        casts = self._get_casts(columns)
        dates = self._get_dates(columns)
        belongs_to_relations = self._get_belongs_to_relations(foreign_keys)
        has_many_relations = self._get_has_many_relations(referencing_tables)
        
        # Plantilla del modelo
        template = self._get_model_template()
        
        # Reemplazar placeholders
        content = template.format(
            model_name=model_name,
            table_name=table_name,
            fillable=self._format_array(fillable_fields),
            casts=self._format_associative_array(casts),
            dates=self._format_array(dates),
            primary_key=self._get_primary_key_definition(primary_keys),
            belongs_to_relations=belongs_to_relations,
            has_many_relations=has_many_relations,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        return content
    
    def _get_fillable_fields(self, columns, primary_keys):
        """Obtener campos que pueden ser llenados masivamente"""
        fillable = []
        excluded_fields = {'created_at', 'updated_at', 'deleted_at'} | set(primary_keys)
        
        for column in columns:
            column_name = column['column_name']
            if column_name not in excluded_fields:
                fillable.append(column_name)
                
        return fillable
    
    def _get_casts(self, columns):
        """Obtener casteos de tipos de datos"""
        casts = {}
        
        type_mapping = {
            'boolean': 'boolean',
            'json': 'array',
            'jsonb': 'array',
            'date': 'date',
            'timestamp': 'datetime',
            'timestamptz': 'datetime',
            'time': 'time',
            'decimal': 'decimal:2',
            'numeric': 'decimal:2',
            'integer': 'integer',
            'bigint': 'integer',
            'smallint': 'integer'
        }
        
        for column in columns:
            column_name = column['column_name']
            data_type = column['data_type'].lower()
            
            if data_type in type_mapping:
                casts[column_name] = type_mapping[data_type]
                
        return casts
    
    def _get_dates(self, columns):
        """Obtener campos de fecha que deben ser tratados como Carbon"""
        dates = []
        date_types = {'date', 'timestamp', 'timestamptz', 'datetime'}
        
        for column in columns:
            column_name = column['column_name']
            data_type = column['data_type'].lower()
            
            if data_type in date_types and column_name not in ['created_at', 'updated_at', 'deleted_at']:
                dates.append(column_name)
                
        return dates
    
    def _get_belongs_to_relations(self, foreign_keys):
        """Generar relaciones belongsTo"""
        relations = []
        
        for fk in foreign_keys:
            fk_column = fk['column_name']
            foreign_table = fk['foreign_table_name']
            
            # Generar nombre de la relación
            base_name = self.converter.clean_foreign_key_name(fk_column)
            relation_name = self.converter.get_relation_name(base_name, self.language, "belongsTo")
            
            # Generar nombre del modelo relacionado
            related_model = self.converter.convert_table_to_model(foreign_table, self.language)
            
            relation_code = f"""
    /**
     * Relación belongsTo con {related_model}
     */
    public function {relation_name}()
    {{
        return $this->belongsTo({related_model}::class, '{fk_column}');
    }}"""
            
            relations.append(relation_code)
            
        return "\n".join(relations)
    
    def _get_has_many_relations(self, referencing_tables):
        """Generar relaciones hasMany"""
        relations = []
        
        for ref in referencing_tables:
            referencing_table = ref['referencing_table']
            referencing_column = ref['referencing_column']
            
            # Generar nombre de la relación
            relation_name = self.converter.get_relation_name(referencing_table, self.language, "hasMany")
            
            # Generar nombre del modelo relacionado
            related_model = self.converter.convert_table_to_model(referencing_table, self.language)
            
            relation_code = f"""
    /**
     * Relación hasMany con {related_model}
     */
    public function {relation_name}()
    {{
        return $this->hasMany({related_model}::class, '{referencing_column}');
    }}"""
            
            relations.append(relation_code)
            
        return "\n".join(relations)
    
    def _get_primary_key_definition(self, primary_keys):
        """Generar definición de clave primaria"""
        if not primary_keys:
            return ""
        
        if len(primary_keys) == 1:
            pk = primary_keys[0]
            if pk != 'id':
                return f"\n    protected $primaryKey = '{pk}';"
        else:
            # Clave primaria compuesta
            keys_str = "', '".join(primary_keys)
            return f"\n    protected $primaryKey = ['{keys_str}'];\n    public $incrementing = false;"
            
        return ""
    
    def _format_array(self, items):
        """Formatear array PHP"""
        if not items:
            return "[]"
        
        formatted_items = ["'" + item + "'" for item in items]
        return "[\n        " + ",\n        ".join(formatted_items) + "\n    ]"
    
    def _format_associative_array(self, items):
        """Formatear array asociativo PHP"""
        if not items:
            return "[]"
        
        formatted_items = [f"'{key}' => '{value}'" for key, value in items.items()]
        return "[\n        " + ",\n        ".join(formatted_items) + "\n    ]"
    
    def _get_model_template(self):
        """Obtener plantilla base del modelo Laravel"""
        return '''<?php

namespace App\\Models;

use Illuminate\\Database\\Eloquent\\Factories\\HasFactory;
use Illuminate\\Database\\Eloquent\\Model;
use Illuminate\\Database\\Eloquent\\SoftDeletes;

/**
 * Modelo {model_name}
 * 
 * @package App\\Models
 * @author Generador de Modelos Laravel
 * @created {timestamp}
 */
class {model_name} extends Model
{{
    use HasFactory;
    // use SoftDeletes; // Descomenta si la tabla tiene deleted_at

    /**
     * Nombre de la tabla asociada al modelo.
     */
    protected $table = '{table_name}';{primary_key}

    /**
     * Los atributos que se pueden asignar masivamente.
     */
    protected $fillable = {fillable};

    /**
     * Los atributos que deben ser ocultados para arrays.
     */
    protected $hidden = [
        // 'password', 'remember_token',
    ];

    /**
     * Los atributos que deben ser casteados.
     */
    protected $casts = {casts};

    /**
     * Los atributos que deben ser tratados como fechas.
     */
    protected $dates = {dates};

    // ========================================
    // RELACIONES
    // ========================================
{belongs_to_relations}
{has_many_relations}

    // ========================================
    // SCOPES
    // ========================================

    /**
     * Scope para filtrar registros activos
     */
    public function scopeActive($query)
    {{
        return $query->where('active', true);
    }}

    // ========================================
    // MUTADORES Y ACCESSORS
    // ========================================

    // Ejemplo de mutador
    // public function setNombreAttribute($value)
    // {{
    //     $this->attributes['nombre'] = strtoupper($value);
    // }}

    // Ejemplo de accessor
    // public function getNombreCompletoAttribute()
    // {{
    //     return $this->nombre . ' ' . $this->apellido;
    // }}

    // ========================================
    // MÉTODOS PERSONALIZADOS
    // ========================================

    /**
     * Buscar por ID o fallar
     */
    public static function findOrFailWithMessage($id, $message = 'Registro no encontrado')
    {{
        $instance = static::find($id);
        if (!$instance) {{
            abort(404, $message);
        }}
        return $instance;
    }}
}}
'''