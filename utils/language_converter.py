#!/usr/bin/env python3
"""
Utilidad para conversión de nombres de tablas/modelos entre idiomas
utils/language_converter.py
"""

import inflect
import re

class LanguageConverter:
    def __init__(self):
        self.inflect_engine = inflect.engine()
        
        # Mapeo específico para tu base de datos de postgrado
        self.plural_to_singular_es = {
            # Tablas principales del sistema
            'universidades': 'universidad',
            'configuraciones': 'configuracion',
            'areas': 'area',
            'facultades': 'facultad',
            'modulos': 'modulo',
            'menus_principales': 'menu_principal',
            'menus': 'menu',
            'roles': 'rol',
            'roles_menus_principales': 'rol_menu_principal',
            
            # Gestión de ambientes
            'campus': 'campu',  # Nota: en tu DB usas 'campu' como singular
            'edificios': 'edificio',
            'facultades_edificios': 'facultad_edificio',
            'bloques': 'bloque',
            'pisos': 'piso',
            'pisos_bloques': 'piso_bloque',
            'tipos_ambientes': 'tipo_ambiente',
            'ambientes': 'ambiente',
            
            # Ubicaciones geográficas
            'paises': 'pais',
            'departamentos': 'departamento',
            'provincias': 'provincia',
            'localidades': 'localidad',
            
            # Datos de personas
            'grupos_sanguineos': 'grupo_sanguineo',
            'sexos': 'sexo',
            'estados_civiles': 'estado_civil',
            'emision_cedulas': 'emision_cedula',
            'personas': 'persona',
            'usuarios': 'usuario',
            
            # Sistema académico
            'carreras_niveles_academicos': 'carrera_nivel_academico',
            'niveles_academicos': 'nivel_academico',
            'sedes': 'sede',
            'modalidades': 'modalidad',
            'carreras': 'carrera',
            
            # Tipos de personas
            'tipos_personas': 'tipo_persona',
            'personas_alumnos': 'persona_alumno',
            'personas_docentes': 'persona_docente',
            'personas_administrativos': 'persona_administrativo',
            'personas_directores_carreras': 'persona_director_carrera',
            'personas_decanos': 'persona_decano',
            
            # Gestiones y períodos
            'gestiones_periodos': 'gestion_periodo',
            'tipos_evaluaciones_notas': 'tipo_evaluacion_nota',
            'dias': 'dia',
            'horas_clases': 'hora_clase',
            
            # Conceptos financieros
            'cuentas_conceptos': 'cuenta_concepto',
            
            # Postgrado administrativo
            'personas_directores_posgrados': 'persona_director_posgrado',
            'personas_facultades_administradores': 'persona_facultad_administrador',
            'personas_roles': 'persona_rol',
            'posgrados_programas': 'posgrado_programa',
            'personas_alumnos_posgrados': 'persona_alumno_posgrado',
            'cuentas_cargos_posgrados': 'cuenta_cargo_posgrado',
            'cuentas_cargos_posgrados_conceptos': 'cuenta_cargo_posgrado_concepto',
            'cuentas_cargos_conceptos_posgrados': 'cuenta_cargo_concepto_posgrado',
            'posgrados_contratos': 'posgrado_contrato',
            'posgrados_contratos_detalles': 'posgrado_contrato_detalle',
            'posgrados_contratos_detalles_desglose': 'posgrado_contrato_detalle_desglose',
            'posgrados_transacciones': 'posgrado_transaccion',
            'posgrados_transacciones_detalles': 'posgrado_transaccion_detalle',
            'posgrados_transacciones_detalles_desglose': 'posgrado_transaccion_detalle_desglose',
            'montos_excedentes': 'monto_excedente',
            'tramites_documentos': 'tramite_documento',
            'niveles_academicos_tramites_documentos': 'nivel_academico_tramite_documento',
            'posgrado_alumnos_documentos': 'posgrado_alumno_documento',
            'extractos_bancarios': 'extracto_bancario',
            
            # Postgrado académico
            'posgrado_niveles': 'posgrado_nivel',
            'posgrado_materias': 'posgrado_materia',
            'posgrado_tipos_evaluaciones_notas': 'posgrado_tipo_evaluacion_nota',
            'posgrado_asignaciones_docentes': 'posgrado_asignacion_docente',
            'posgrado_calificaciones': 'posgrado_calificacion',
            'posgrado_asignaciones_horarios': 'posgrado_asignacion_horario',
            'posgrado_clases_videos': 'posgrado_clase_video',
        }
        
        # Mapeo para inglés (usando inflect para la mayoría)
        self.plural_to_singular_en = {
            'users': 'user',
            'products': 'product',
            'categories': 'category',
            'orders': 'order',
            'customers': 'customer',
            'companies': 'company',
            'countries': 'country',
            'cities': 'city',
            'universities': 'university',
            'faculties': 'faculty',
            'students': 'student',
            'teachers': 'teacher',
            'courses': 'course',
            'subjects': 'subject',
            'grades': 'grade',
            'schedules': 'schedule',
        }
        
    def convert_table_to_model(self, table_name, language):
        """
        Convierte nombre de tabla a nombre de modelo
        """
        if language == "español":
            return self._convert_spanish_table_to_model(table_name)
        elif language == "inglés":
            return self._convert_english_table_to_model(table_name)
        else:
            raise ValueError(f"Idioma no soportado: {language}")
    
    def _convert_spanish_table_to_model(self, table_name):
        """
        Convierte tabla en español a modelo
        Ej: 'personas_alumnos' -> 'PersonaAlumno'
        """
        # Buscar en el mapeo específico
        if table_name in self.plural_to_singular_es:
            singular = self.plural_to_singular_es[table_name]
        else:
            # Intentar conversión automática para casos no mapeados
            singular = self._auto_convert_to_singular_spanish(table_name)
        
        # Convertir a PascalCase
        return self._to_pascal_case(singular)
    
    def _convert_english_table_to_model(self, table_name):
        """
        Convierte tabla en inglés a modelo
        Ej: 'user_profiles' -> 'UserProfile'
        """
        # Buscar en el mapeo específico
        if table_name in self.plural_to_singular_en:
            singular = self.plural_to_singular_en[table_name]
        else:
            # Usar inflect para convertir a singular
            words = table_name.split('_')
            singular_words = []
            for word in words:
                singular_word = self.inflect_engine.singular_noun(word)
                if singular_word:
                    singular_words.append(singular_word)
                else:
                    singular_words.append(word)
            singular = '_'.join(singular_words)
        
        # Convertir a PascalCase
        return self._to_pascal_case(singular)
    
    def _auto_convert_to_singular_spanish(self, table_name):
        """
        Conversión automática de plural a singular en español
        """
        # Reglas básicas del español
        if table_name.endswith('es'):
            # casos, clases -> caso, clase
            return table_name[:-2]
        elif table_name.endswith('s') and not table_name.endswith('_s'):
            # productos -> producto
            return table_name[:-1]
        else:
            # Si no termina en 's', probablemente ya es singular o es un caso especial
            return table_name
    
    def _to_pascal_case(self, snake_case_str):
        """
        Convierte snake_case a PascalCase
        Ej: 'persona_alumno' -> 'PersonaAlumno'
        """
        words = snake_case_str.split('_')
        return ''.join(word.capitalize() for word in words)
    
    def _to_snake_case(self, pascal_case_str):
        """
        Convierte PascalCase a snake_case
        Ej: 'PersonaAlumno' -> 'persona_alumno'
        """
        # Insertar guión bajo antes de letras mayúsculas
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', pascal_case_str)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()
    
    def _to_camel_case(self, snake_case_str):
        """
        Convierte snake_case a camelCase
        Ej: 'tipo_ambiente' -> 'tipoAmbiente'
        """
        words = snake_case_str.split('_')
        if len(words) == 0:
            return snake_case_str
        
        # Primera palabra en minúscula, resto en capitalize
        return words[0].lower() + ''.join(word.capitalize() for word in words[1:])
    
    def get_table_name_from_model(self, model_name, language):
        """
        Convierte nombre de modelo a nombre de tabla
        """
        snake_case = self._to_snake_case(model_name)
        
        if language == "español":
            return self._convert_singular_to_plural_spanish(snake_case)
        elif language == "inglés":
            return self._convert_singular_to_plural_english(snake_case)
        else:
            raise ValueError(f"Idioma no soportado: {language}")
    
    def _convert_singular_to_plural_spanish(self, singular):
        """
        Convierte singular a plural en español
        """
        # Buscar en el mapeo inverso
        for plural, sing in self.plural_to_singular_es.items():
            if sing == singular:
                return plural
        
        # Aplicar reglas básicas
        if singular.endswith(('a', 'e', 'i', 'o', 'u')):
            return singular + 's'
        elif singular.endswith('z'):
            return singular[:-1] + 'ces'
        else:
            return singular + 'es'
    
    def _convert_singular_to_plural_english(self, singular):
        """
        Convierte singular a plural en inglés usando inflect
        """
        # Buscar en el mapeo inverso
        for plural, sing in self.plural_to_singular_en.items():
            if sing == singular:
                return plural
        
        # Usar inflect para generar plural
        words = singular.split('_')
        plural_words = []
        for word in words:
            plural_word = self.inflect_engine.plural(word)
            plural_words.append(plural_word)
        
        return '_'.join(plural_words)
    
    def get_model_properties(self, table_name, language):
        """
        Obtiene propiedades del modelo basadas en el nombre de la tabla
        """
        model_name = self.convert_table_to_model(table_name, language)
        
        return {
            'class_name': model_name,
            'table_name': table_name,
            'variable_name': self._to_snake_case(model_name).lower(),
            'collection_name': self.inflect_engine.plural(model_name.lower()) if language == "inglés" else f"{model_name.lower()}s"
        }
    
    def is_junction_table(self, table_name):
        """
        Determina si una tabla es una tabla de unión (muchos a muchos)
        """
        # Patrones comunes para tablas de unión
        junction_patterns = [
            '_',  # Contiene guión bajo (ej: roles_menus_principales)
            'persona_',  # Tablas de personas con roles
            'posgrado_',  # Tablas de postgrado con relaciones
            'cuenta_cargo_',  # Tablas de cuentas y cargos
        ]
        
        # Contar guiones bajos
        underscore_count = table_name.count('_')
        
        # Si tiene más de 2 guiones bajos, probablemente es tabla de unión
        if underscore_count >= 2:
            return True
            
        # Verificar patrones específicos
        for pattern in junction_patterns:
            if pattern in table_name and underscore_count >= 1:
                return True
        
        return False
    
    def clean_foreign_key_name(self, foreign_key):
        """
        Limpia el nombre de la clave foránea para generar nombres de relación
        """
        # Remover el prefijo 'id_' si existe
        if foreign_key.startswith('id_'):
            clean_name = foreign_key[3:]
        else:
            clean_name = foreign_key
        
        # Convertir a camelCase para nombres de relación
        return self._to_camel_case(clean_name)
    
    def get_foreign_key_relationship_name(self, foreign_key, language="español"):
        """
        Genera nombre de relación basado en clave foránea
        """
        if foreign_key.startswith('id_'):
            base_name = foreign_key[3:]  # Remover 'id_'
        else:
            base_name = foreign_key
        
        # Convertir a camelCase para el nombre de la relación
        return self._to_camel_case(base_name)
    
    def get_model_name_from_foreign_key(self, foreign_key, language="español"):
        """
        Obtiene el nombre del modelo basado en la clave foránea
        """
        if foreign_key.startswith('id_'):
            table_part = foreign_key[3:]  # Remover 'id_'
        else:
            table_part = foreign_key
        
        # Buscar en el mapeo de singular a modelo
        if language == "español":
            # Si ya está en singular en nuestro mapeo, usarlo
            if table_part in self.plural_to_singular_es.values():
                return self._to_pascal_case(table_part)
            
            # Buscar si es plural y convertir a singular
            for plural, singular in self.plural_to_singular_es.items():
                if table_part == plural:
                    return self._to_pascal_case(singular)
            
            # Si no se encuentra, asumir que ya es singular
            return self._to_pascal_case(table_part)
        
        elif language == "inglés":
            # Usar inflect para convertir a singular si es necesario
            singular = self.inflect_engine.singular_noun(table_part)
            if singular:
                return self._to_pascal_case(singular)
            else:
                return self._to_pascal_case(table_part)
        
        return self._to_pascal_case(table_part)
    
    def get_inverse_relationship_name(self, model_name, foreign_key, language="español"):
        """
        Genera nombre para la relación inversa
        """
        # Convertir modelo a snake_case y pluralizar
        snake_model = self._to_snake_case(model_name)
        
        if language == "español":
            # Buscar el plural en nuestro mapeo
            for plural, singular in self.plural_to_singular_es.items():
                if singular == snake_model:
                    return self._to_camel_case(plural)
            
            # Si no se encuentra, aplicar reglas básicas
            return self._to_camel_case(self._convert_singular_to_plural_spanish(snake_model))
        
        elif language == "inglés":
            plural = self.inflect_engine.plural(snake_model)
            return self._to_camel_case(plural)
        
        return self._to_camel_case(snake_model + 's')
    
    def clean_column_name(self, column_name):
        """
        Limpia nombres de columnas para usar en modelos
        """
        # Remover prefijos comunes
        if column_name.startswith('id_'):
            return column_name  # Mantener claves foráneas como están
        
        # Convertir a snake_case limpio
        return column_name.lower().strip()
    
    def is_foreign_key_column(self, column_name):
        """
        Determina si una columna es clave foránea
        """
        return column_name.startswith('id_') and column_name != 'id'
    
    def get_fillable_columns(self, columns):
        """
        Filtra columnas para el array fillable de Laravel
        """
        excluded = ['id', 'created_at', 'updated_at', 'deleted_at']
        return [col for col in columns if col not in excluded]
    
    def get_hidden_columns(self, columns):
        """
        Obtiene columnas que deberían estar ocultas
        """
        hidden_patterns = ['password', 'token', 'secret', 'hash']
        return [col for col in columns if any(pattern in col.lower() for pattern in hidden_patterns)]
    
    def get_date_columns(self, columns):
        """
        Identifica columnas de fecha para el array dates de Laravel
        """
        date_patterns = ['fecha', 'date', '_at']
        date_columns = []
        
        for col in columns:
            col_lower = col.lower()
            if any(pattern in col_lower for pattern in date_patterns):
                date_columns.append(col)
        
        return date_columns
    
    def get_cast_columns(self, column_info):
        """
        Genera array de casts para Laravel basado en tipos de columna
        """
        casts = {}
        
        for col_name, col_info in column_info.items():
            data_type = col_info.get('data_type', '').lower()
            
            if data_type in ['boolean', 'bool']:
                casts[col_name] = 'boolean'
            elif data_type in ['integer', 'int', 'serial']:
                casts[col_name] = 'integer'
            elif data_type in ['float', 'double', 'decimal', 'numeric']:
                casts[col_name] = 'float'
            elif data_type in ['json', 'jsonb']:
                casts[col_name] = 'array'
            elif 'date' in data_type:
                casts[col_name] = 'date'
            elif 'timestamp' in data_type:
                casts[col_name] = 'datetime'
        
        return casts
    
    def get_relation_name(self, foreign_key, language="español", relation_type=None):
        """
        Genera el nombre de la relación basado en la clave foránea
        Este es el método principal usado por el ModelGenerator
        
        Args:
            foreign_key: Nombre de la clave foránea
            language: Idioma de conversión
            relation_type: Tipo de relación (belongsTo, hasMany, etc.) - opcional
        """
        # Remover el prefijo 'id_' si existe
        if foreign_key.startswith('id_'):
            relation_base = foreign_key[3:]
        else:
            relation_base = foreign_key
        
        # Convertir a camelCase para nombres de relación
        relation_name = self._to_camel_case(relation_base)
        
        # Si es hasMany, pluralizar el nombre de la relación
        if relation_type == "hasMany":
            if language == "español":
                # Buscar el plural en nuestro mapeo
                for plural, singular in self.plural_to_singular_es.items():
                    if singular == relation_base:
                        return self._to_camel_case(plural)
                
                # Si no se encuentra, aplicar reglas básicas de pluralización
                plural_base = self._convert_singular_to_plural_spanish(relation_base)
                return self._to_camel_case(plural_base)
            
            elif language == "inglés":
                plural_base = self.inflect_engine.plural(relation_base)
                return self._to_camel_case(plural_base)
        
        return relation_name
    
    def get_relation_model(self, foreign_key, language="español"):
        """
        Obtiene el nombre del modelo relacionado basado en la clave foránea
        """
        return self.get_model_name_from_foreign_key(foreign_key, language)
    
    def get_relation_type(self, foreign_key, table_name, related_table=None):
        """
        Determina el tipo de relación (belongsTo, hasMany, etc.)
        """
        # Por defecto, una clave foránea indica una relación belongsTo
        if foreign_key.startswith('id_') and foreign_key != 'id':
            return 'belongsTo'
        
        # Si es tabla de unión, podría ser belongsToMany
        if self.is_junction_table(table_name):
            return 'belongsToMany'
        
        return 'belongsTo'
    
    def generate_relationship_methods(self, table_name, foreign_keys, language="español"):
        """
        Genera métodos de relación completos para un modelo
        """
        relationships = []
        
        for fk in foreign_keys:
            relation_name = self.get_relation_name(fk, language)
            model_name = self.get_relation_model(fk, language)
            relation_type = self.get_relation_type(fk, table_name)
            
            # Generar método de relación
            method_code = self._generate_relation_method(
                relation_name, model_name, relation_type, fk
            )
            
            relationships.append({
                'name': relation_name,
                'model': model_name,
                'type': relation_type,
                'foreign_key': fk,
                'method_code': method_code
            })
        
        return relationships
    
    def _generate_relation_method(self, relation_name, model_name, relation_type, foreign_key):
        """
        Genera el código del método de relación
        """
        if relation_type == 'belongsTo':
            method_code = f"""
    public function {relation_name}()
    {{
        return $this->belongsTo({model_name}::class, '{foreign_key}');
    }}"""
        elif relation_type == 'hasMany':
            method_code = f"""
    public function {relation_name}()
    {{
        return $this->hasMany({model_name}::class, '{foreign_key}');
    }}"""
        elif relation_type == 'belongsToMany':
            method_code = f"""
    public function {relation_name}()
    {{
        return $this->belongsToMany({model_name}::class, '{foreign_key}');
    }}"""
        else:
            method_code = f"""
    public function {relation_name}()
    {{
        return $this->{relation_type}({model_name}::class);
    }}"""
        
        return method_code
    
    def get_table_singular_name(self, table_name, language="español"):
        """
        Obtiene el nombre singular de una tabla
        """
        if language == "español":
            return self.plural_to_singular_es.get(table_name, 
                self._auto_convert_to_singular_spanish(table_name))
        elif language == "inglés":
            singular = self.inflect_engine.singular_noun(table_name)
            return singular if singular else table_name
        
        return table_name
    
    def validate_model_name(self, model_name):
        """
        Valida que el nombre del modelo sea válido para PHP/Laravel
        """
        # Verificar que empiece con mayúscula
        if not model_name[0].isupper():
            return False
        
        # Verificar que no contenga caracteres especiales
        if not re.match(r'^[A-Za-z][A-Za-z0-9]*$', model_name):
            return False
        
        # Verificar que no sea una palabra reservada de PHP
        php_reserved = [
            'Abstract', 'And', 'Array', 'As', 'Break', 'Case', 'Catch', 'Class',
            'Clone', 'Const', 'Continue', 'Declare', 'Default', 'Do', 'Else',
            'Elseif', 'Enddeclare', 'Endfor', 'Endforeach', 'Endif', 'Endswitch',
            'Endwhile', 'Extends', 'Final', 'For', 'Foreach', 'Function', 'Global',
            'Goto', 'If', 'Implements', 'Include', 'Interface', 'Instanceof',
            'Namespace', 'New', 'Or', 'Private', 'Protected', 'Public', 'Return',
            'Static', 'Switch', 'Throw', 'Try', 'Use', 'Var', 'While', 'Xor'
        ]
        
        if model_name in php_reserved:
            return False
        
        return True