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
            'campus': 'campus',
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
    
    def get_relationship_names(self, table_name, language):
        """
        Genera nombres sugeridos para relaciones basados en el nombre de la tabla
        """
        if not self.is_junction_table(table_name):
            return None
        
        parts = table_name.split('_')
        if len(parts) >= 2:
            # Para tabla 'roles_menus_principales'
            # Relación 1: role -> roles
            # Relación 2: menu_principal -> menus_principales
            
            relationships = []
            for i in range(len(parts)):
                part = parts[i]
                if i < len(parts) - 1:
                    # Combinar partes si es necesario
                    combined = '_'.join(parts[i:i+2])
                    if combined in self.plural_to_singular_es:
                        singular = self.plural_to_singular_es[combined]
                        model_name = self._to_pascal_case(singular)
                        relationships.append({
                            'table_part': combined,
                            'model_name': model_name,
                            'foreign_key': f"id_{singular}",
                            'relationship_name': singular
                        })
                        continue
                
                # Parte individual
                if part in self.plural_to_singular_es.values():
                    # Ya es singular
                    model_name = self._to_pascal_case(part)
                    relationships.append({
                        'table_part': part,
                        'model_name': model_name,
                        'foreign_key': f"id_{part}",
                        'relationship_name': part
                    })
                else:
                    # Buscar plural
                    singular = self.plural_to_singular_es.get(part, self._auto_convert_to_singular_spanish(part))
                    model_name = self._to_pascal_case(singular)
                    relationships.append({
                        'table_part': part,
                        'model_name': model_name,
                        'foreign_key': f"id_{singular}",
                        'relationship_name': singular
                    })
            
            return relationships
        
        return None