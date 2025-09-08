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
        
        # Diccionarios de traducción básica
        self.spanish_to_english = {
            'usuarios': 'users',
            'productos': 'products',
            'categorias': 'categories',
            'ordenes': 'orders',
            'pedidos': 'orders',
            'clientes': 'customers',
            'proveedores': 'suppliers',
            'empleados': 'employees',
            'ventas': 'sales',
            'compras': 'purchases',
            'facturas': 'invoices',
            'pagos': 'payments',
            'articulos': 'articles',
            'noticias': 'news',
            'comentarios': 'comments',
            'roles': 'roles',
            'permisos': 'permissions',
            'configuraciones': 'settings',
            'logs': 'logs',
            'archivos': 'files',
            'imagenes': 'images',
            'documentos': 'documents',
            'contactos': 'contacts',
            'direcciones': 'addresses',
            'telefonos': 'phones',
            'emails': 'emails',
            'paises': 'countries',
            'estados': 'states',
            'ciudades': 'cities',
            'departamentos': 'departments',
            'empresas': 'companies'
        }
        
        # Mapeo inverso
        self.english_to_spanish = {v: k for k, v in self.spanish_to_english.items()}
    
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
        # Si tenemos una traducción específica
        if word in self.spanish_to_english:
            english_plural = self.spanish_to_english[word]
            english_singular = self.inflect_engine.singular_noun(english_plural)
            if english_singular:
                # Intentar traducir de vuelta
                if english_singular in self.english_to_spanish:
                    return self.english_to_spanish[english_singular]
                else:
                    # Si no tenemos traducción, aplicar reglas básicas
                    return self._apply_spanish_singular_rules(word)
        else:
            return self._apply_spanish_singular_rules(word)
    
    def _apply_spanish_singular_rules(self, word):
        """Aplicar reglas básicas de singularización en español"""
        # Reglas básicas de español
        if word.endswith('es'):
            # casos como 'usuarios' -> 'usuario', 'ordenes' -> 'orden'
            if word.endswith('ones'):
                return word[:-4] + 'on'  # 'ordenes' -> 'orden'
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
            return word[:-2] + 'ones'  # 'orden' -> 'ordenes'
        elif word.endswith(('a', 'e', 'i', 'o', 'u')):
            return word + 's'  # 'usuario' -> 'usuarios'
        else:
            return word + 'es'  # 'orden' -> 'ordenes' (ya cubierto arriba)
    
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