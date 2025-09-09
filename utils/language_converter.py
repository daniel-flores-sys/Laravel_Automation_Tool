#!/usr/bin/env python3
"""
Utilidad para conversión de nombres de tablas/modelos entre idiomas
utils/language_converter.py
Versión actualizada con diccionario específico para db_postgrado
"""

import inflect
import re

class LanguageConverter:
    def __init__(self):
        self.inflect_engine = inflect.engine()
        
        # Diccionario de traducciones específicas basadas en la BD db_postgrado
        self.spanish_to_english = {
            # Tablas principales del sistema
            'universidades': 'universities',
            'configuraciones': 'configurations',
            'areas': 'areas',
            'facultades': 'faculties',
            'modulos': 'modules',
            'menus_principales': 'main_menus',
            'menus': 'menus',
            'roles': 'roles',
            'roles_menus_principales': 'role_main_menus',
            
            # Gestión de ambientes
            'campus': 'campuses',
            'edificios': 'buildings',
            'facultades_edificios': 'faculty_buildings',
            'bloques': 'blocks',
            'pisos': 'floors',
            'pisos_bloques': 'floor_blocks',
            'tipos_ambientes': 'environment_types',
            'ambientes': 'environments',
            
            # Ubicación geográfica
            'paises': 'countries',
            'departamentos': 'departments',
            'provincias': 'provinces',
            'localidades': 'localities',
            
            # Datos personales
            'grupos_sanguineos': 'blood_groups',
            'sexos': 'genders',
            'estados_civiles': 'marital_statuses',
            'emision_cedulas': 'id_card_issuers',
            'personas': 'persons',
            'usuarios': 'users',
            
            # Carreras y niveles
            'carreras_niveles_academicos': 'career_academic_levels',
            'niveles_academicos': 'academic_levels',
            'sedes': 'campuses',
            'modalidades': 'modalities',
            'carreras': 'careers',
            
            # Tipos de personas
            'tipos_personas': 'person_types',
            'personas_alumnos': 'student_persons',
            'personas_docentes': 'teacher_persons',
            'personas_administrativos': 'administrative_persons',
            'personas_directores_carreras': 'career_director_persons',
            'personas_decanos': 'dean_persons',
            
            # Gestiones y períodos
            'gestiones_periodos': 'management_periods',
            'tipos_evaluaciones_notas': 'grade_evaluation_types',
            'dias': 'days',
            'horas_clases': 'class_hours',
            'cuentas_conceptos': 'account_concepts',
            
            # Postgrado - Administración
            'personas_directores_posgrados': 'postgraduate_director_persons',
            'personas_facultades_administradores': 'faculty_administrator_persons',
            'personas_roles': 'person_roles',
            'posgrados_programas': 'postgraduate_programs',
            'personas_alumnos_posgrados': 'postgraduate_student_persons',
            'cuentas_cargos_posgrados': 'postgraduate_account_charges',
            'cuentas_cargos_posgrados_conceptos': 'postgraduate_account_charge_concepts',
            'cuentas_cargos_conceptos_posgrados': 'postgraduate_account_charge_concepts',
            'posgrados_contratos': 'postgraduate_contracts',
            'posgrados_contratos_detalles': 'postgraduate_contract_details',
            'posgrados_contratos_detalles_desglose': 'postgraduate_contract_detail_breakdowns',
            'posgrados_transacciones': 'postgraduate_transactions',
            'posgrados_transacciones_detalles': 'postgraduate_transaction_details',
            'posgrados_transacciones_detalles_desglose': 'postgraduate_transaction_detail_breakdowns',
            'montos_excedentes': 'excess_amounts',
            'tramites_documentos': 'document_procedures',
            'niveles_academicos_tramites_documentos': 'academic_level_document_procedures',
            'posgrado_alumnos_documentos': 'postgraduate_student_documents',
            'extractos_bancarios': 'bank_statements',
            
            # Postgrado - Académico
            'posgrado_niveles': 'postgraduate_levels',
            'posgrado_materias': 'postgraduate_subjects',
            'posgrado_tipos_evaluaciones_notas': 'postgraduate_grade_evaluation_types',
            'posgrado_asignaciones_docentes': 'postgraduate_teacher_assignments',
            'posgrado_calificaciones': 'postgraduate_grades',
            'posgrado_asignaciones_horarios': 'postgraduate_schedule_assignments',
            'posgrado_clases_videos': 'postgraduate_class_videos',
        }
        
        # Mapeo inverso
        self.english_to_spanish = {v: k for k, v in self.spanish_to_english.items()}
        
        # Palabras base para traducciones automáticas
        self.word_translations = {
            'usuario': 'user',
            'persona': 'person',
            'carrera': 'career',
            'facultad': 'faculty',
            'edificio': 'building',
            'ambiente': 'environment',
            'pais': 'country',
            'departamento': 'department',
            'provincia': 'province',
            'localidad': 'locality',
            'rol': 'role',
            'menu': 'menu',
            'modulo': 'module',
            'configuracion': 'configuration',
            'area': 'area',
            'campus': 'campus',
            'bloque': 'block',
            'piso': 'floor',
            'tipo': 'type',
            'grupo': 'group',
            'sexo': 'gender',
            'estado': 'status',
            'emision': 'issuer',
            'cedula': 'id_card',
            'nivel': 'level',
            'academico': 'academic',
            'sede': 'campus',
            'modalidad': 'modality',
            'alumno': 'student',
            'docente': 'teacher',
            'administrativo': 'administrative',
            'director': 'director',
            'decano': 'dean',
            'gestion': 'management',
            'periodo': 'period',
            'evaluacion': 'evaluation',
            'nota': 'grade',
            'dia': 'day',
            'hora': 'hour',
            'clase': 'class',
            'cuenta': 'account',
            'concepto': 'concept',
            'posgrado': 'postgraduate',
            'programa': 'program',
            'cargo': 'charge',
            'contrato': 'contract',
            'detalle': 'detail',
            'desglose': 'breakdown',
            'transaccion': 'transaction',
            'monto': 'amount',
            'excedente': 'excess',
            'tramite': 'procedure',
            'documento': 'document',
            'extracto': 'statement',
            'bancario': 'bank',
            'materia': 'subject',
            'asignacion': 'assignment',
            'calificacion': 'grade',
            'horario': 'schedule',
            'video': 'video',
        }
    
    def convert_table_to_model(self, table_name, language):
        """
        Convertir nombre de tabla a nombre de modelo
        Args:
            table_name: nombre de la tabla (ej: 'usuarios', 'user_profiles')
            language: 'español' o 'inglés'
        Returns:
            nombre del modelo en PascalCase (ej: 'Usuario', 'UserProfile')
        """
        # Remover prefijos comunes
        cleaned_name = self._remove_prefixes(table_name)
        
        # Convertir a singular
        singular_name = self._to_singular(cleaned_name, language)
        
        # Convertir snake_case a PascalCase
        pascal_name = self._snake_to_pascal(singular_name)
        
        return pascal_name
    
    def _remove_prefixes(self, table_name):
        """Remover prefijos comunes de tablas"""
        prefixes = ['tbl_', 'tb_', 't_']
        for prefix in prefixes:
            if table_name.startswith(prefix):
                return table_name[len(prefix):]
        return table_name
    
    def _to_singular(self, table_name, language):
        """Convertir nombre plural a singular"""
        if language == "español":
            return self._spanish_to_singular(table_name)
        else:  # inglés
            return self._english_to_singular(table_name)
    
    def _spanish_to_singular(self, word):
        """Convertir palabra en español de plural a singular"""
        # Si tenemos una traducción específica en nuestro diccionario
        if word in self.spanish_to_english:
            english_plural = self.spanish_to_english[word]
            english_singular = self.inflect_engine.singular_noun(english_plural)
            if english_singular:
                # Intentar traducir de vuelta
                if english_singular in self.english_to_spanish:
                    return self.english_to_spanish[english_singular]
                else:
                    # Si no tenemos traducción específica, aplicar reglas básicas
                    return self._apply_spanish_singular_rules(word)
            else:
                # Si inflect no puede singularizar, aplicar reglas básicas
                return self._apply_spanish_singular_rules(word)
        else:
            # Para palabras que no están en nuestro diccionario principal,
            # intentar traducción por partes
            return self._convert_spanish_compound_to_singular(word)
    
    def _convert_spanish_compound_to_singular(self, word):
        """Convertir palabra compuesta española a singular"""
        if '_' in word:
            parts = word.split('_')
            singular_parts = []
            for part in parts:
                # Buscar en traducciones de palabras base
                singular_part = self._apply_spanish_singular_rules(part)
                singular_parts.append(singular_part)
            return '_'.join(singular_parts)
        else:
            return self._apply_spanish_singular_rules(word)
    
    def _apply_spanish_singular_rules(self, word):
        """Aplicar reglas básicas de singularización en español"""
        # Reglas básicas de español
        if word.endswith('es'):
            # casos como 'usuarios' -> 'usuario', 'gestiones' -> 'gestion'
            if word.endswith('ones'):
                return word[:-4] + 'on'  # 'gestiones' -> 'gestion'
            elif word.endswith('nes'):
                return word[:-3] + 'n'   # 'examenes' -> 'examen'
            elif word.endswith('ies'):
                return word[:-3] + 'y'   # No común en español, pero por si acaso
            else:
                return word[:-2]  # 'usuarios' -> 'usuario'
        elif word.endswith('s') and not word.endswith('us'):
            return word[:-1]  # 'productos' -> 'producto'
        else:
            return word  # ya es singular o no sabemos cómo convertir
    
    def _english_to_singular(self, word):
        """Convertir palabra en inglés de plural a singular usando inflect"""
        # Si es una palabra compuesta con underscore
        if '_' in word:
            parts = word.split('_')
            # Singularizar la última parte
            last_part = parts[-1]
            singular_last = self.inflect_engine.singular_noun(last_part)
            if singular_last:
                parts[-1] = singular_last
                return '_'.join(parts)
            else:
                return word  # Ya es singular o no se puede convertir
        else:
            # Palabra simple
            singular = self.inflect_engine.singular_noun(word)
            return singular if singular else word
    
    def _snake_to_pascal(self, snake_str):
        """Convertir snake_case a PascalCase"""
        # Dividir por underscores y capitalizar cada parte
        parts = snake_str.split('_')
        return ''.join(word.capitalize() for word in parts)
    
    def convert_model_to_table(self, model_name, language):
        """
        Convertir nombre de modelo a nombre de tabla (proceso inverso)
        Args:
            model_name: nombre del modelo (ej: 'Usuario', 'UserProfile')
            language: 'español' o 'inglés'
        Returns:
            nombre de tabla en snake_case plural
        """
        # Convertir PascalCase a snake_case
        snake_name = self._pascal_to_snake(model_name)
        
        # Convertir a plural
        if language == "español":
            return self._to_spanish_plural(snake_name)
        else:
            return self._to_english_plural(snake_name)
    
    def _pascal_to_snake(self, pascal_str):
        """Convertir PascalCase a snake_case"""
        # Insertar underscore antes de cada letra mayúscula (excepto la primera)
        snake = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', pascal_str)
        snake = re.sub('([a-z0-9])([A-Z])', r'\1_\2', snake)
        return snake.lower()
    
    def _to_spanish_plural(self, word):
        """Convertir palabra singular a plural en español"""
        if word.endswith('on'):
            return word[:-2] + 'ones'  # 'gestion' -> 'gestiones'
        elif word.endswith(('a', 'e', 'i', 'o', 'u')):
            return word + 's'  # 'usuario' -> 'usuarios'
        else:
            return word + 'es'  # 'nivel' -> 'niveles'
    
    def _to_english_plural(self, word):
        """Convertir palabra singular a plural en inglés"""
        if '_' in word:
            parts = word.split('_')
            # Pluralizar la última parte
            last_part = parts[-1]
            plural_last = self.inflect_engine.plural_noun(last_part)
            if plural_last:
                parts[-1] = plural_last
                return '_'.join(parts)
            else:
                return word + 's'  # fallback
        else:
            plural = self.inflect_engine.plural_noun(word)
            return plural if plural else word + 's'
    
    def get_relation_name(self, table_name, language, relation_type="belongsTo"):
        """
        Generar nombre de relación basado en el nombre de tabla
        Args:
            table_name: nombre de la tabla relacionada
            language: idioma
            relation_type: tipo de relación ('belongsTo', 'hasMany', 'hasOne')
        """
        if relation_type == "belongsTo":
            # Para belongsTo usamos singular en camelCase
            singular = self._to_singular(table_name, language)
            return self._snake_to_camel(singular)
        elif relation_type in ["hasMany", "belongsToMany"]:
            # Para hasMany usamos plural en camelCase
            plural = self._to_plural(table_name, language)
            return self._snake_to_camel(plural)
        else:  # hasOne
            # Para hasOne usamos singular en camelCase
            singular = self._to_singular(table_name, language)
            return self._snake_to_camel(singular)
    
    def _to_plural(self, word, language):
        """Convertir palabra a plural según el idioma"""
        if language == "español":
            return self._to_spanish_plural(word)
        else:
            return self._to_english_plural(word)
    
    def _snake_to_camel(self, snake_str):
        """Convertir snake_case a camelCase (primera letra minúscula)"""
        parts = snake_str.split('_')
        if len(parts) == 1:
            return parts[0]
        return parts[0] + ''.join(word.capitalize() for word in parts[1:])
    
    def clean_foreign_key_name(self, fk_column):
        """
        Limpiar nombre de columna foreign key para obtener el nombre base
        Ej: 'user_id' -> 'user', 'categoria_id' -> 'categoria'
        """
        if fk_column.endswith('_id'):
            return fk_column[:-3]
        return fk_column


# Función de compatibilidad para obtener todos los modelos
def get_all_table_to_model_mappings(language='español'):
    """
    Función helper para obtener todas las conversiones de tabla a modelo
    Args:
        language: 'español' o 'inglés'
    Returns:
        dict con {table_name: model_name}
    """
    converter = LanguageConverter()
    
    # Lista de todas las tablas del sistema
    all_tables = list(converter.spanish_to_english.keys())
    
    models_dict = {}
    for table_name in all_tables:
        model_name = converter.convert_table_to_model(table_name, language)
        models_dict[table_name] = model_name
    
    return models_dict


# Ejemplo de uso
if __name__ == "__main__":
    converter = LanguageConverter()
    
    # Ejemplos de conversión
    test_tables = ['usuarios', 'posgrados_programas', 'personas_alumnos_posgrados', 'roles_menus_principales']
    
    print("=== CONVERSIONES INDIVIDUALES ===")
    for table in test_tables:
        print(f"{table}:")
        print(f"  Español: {converter.convert_table_to_model(table, 'español')}")
        print(f"  Inglés: {converter.convert_table_to_model(table, 'inglés')}")
        print()
    
    print("=== TODOS LOS MODELOS EN ESPAÑOL ===")
    spanish_models = get_all_table_to_model_mappings('español')
    for table, model in list(spanish_models.items())[:10]:  # Mostrar solo los primeros 10
        print(f"{table} -> {model}")