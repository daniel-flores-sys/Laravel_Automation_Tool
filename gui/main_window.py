#!/usr/bin/env python3
"""
GUI Principal del Generador de Modelos Laravel
gui/main_window.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
from database.db_connection import DatabaseConnection
from generators.model_generator import ModelGenerator
from utils.language_converter import LanguageConverter
import os

class LaravelModelGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de Modelos Laravel - PostgreSQL")
        self.root.geometry("900x700")
        
        # Variables de conexión a BD
        self.host_var = tk.StringVar(value="localhost")
        self.port_var = tk.StringVar(value="5450")
        self.db_var = tk.StringVar(value="postgrado_seguro")
        self.user_var = tk.StringVar(value="postgres")
        self.password_var = tk.StringVar(value="postgrado")
        
        # Variables del proyecto
        self.project_path_var = tk.StringVar()
        self.language_var = tk.StringVar(value="español")
        
        # Instancias de clases
        self.db_connection = DatabaseConnection()
        self.model_generator = None
        self.language_converter = LanguageConverter()
        
        # Variables de estado
        self.tables_data = []
        self.existing_models = []
        
        self.setup_ui()
        
    def setup_ui(self):
        """Configurar la interfaz de usuario"""
        # Crear notebook para pestañas
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Pestaña de configuración
        self.setup_config_tab(notebook)
        
        # Pestaña de generación
        self.setup_generation_tab(notebook)
        
        # Pestaña de consola
        self.setup_console_tab(notebook)
        
    def setup_config_tab(self, notebook):
        """Configurar pestaña de configuración"""
        config_frame = ttk.Frame(notebook)
        notebook.add(config_frame, text="Configuración")
        
        # Frame de conexión a BD
        db_frame = ttk.LabelFrame(config_frame, text="Conexión PostgreSQL", padding=10)
        db_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Campos de conexión
        ttk.Label(db_frame, text="Host:").grid(row=0, column=0, sticky=tk.W, padx=(0,10))
        ttk.Entry(db_frame, textvariable=self.host_var, width=20).grid(row=0, column=1, padx=(0,20))
        
        ttk.Label(db_frame, text="Puerto:").grid(row=0, column=2, sticky=tk.W, padx=(0,10))
        ttk.Entry(db_frame, textvariable=self.port_var, width=10).grid(row=0, column=3)
        
        ttk.Label(db_frame, text="Base de Datos:").grid(row=1, column=0, sticky=tk.W, padx=(0,10))
        ttk.Entry(db_frame, textvariable=self.db_var, width=20).grid(row=1, column=1, padx=(0,20))
        
        ttk.Label(db_frame, text="Usuario:").grid(row=1, column=2, sticky=tk.W, padx=(0,10))
        ttk.Entry(db_frame, textvariable=self.user_var, width=10).grid(row=1, column=3)
        
        ttk.Label(db_frame, text="Contraseña:").grid(row=2, column=0, sticky=tk.W, padx=(0,10))
        ttk.Entry(db_frame, textvariable=self.password_var, width=20, show="*").grid(row=2, column=1)
        
        # Botón de prueba de conexión
        ttk.Button(db_frame, text="Probar Conexión", 
                  command=self.test_connection).grid(row=2, column=2, columnspan=2, pady=10)
        
        # Frame del proyecto
        project_frame = ttk.LabelFrame(config_frame, text="Configuración del Proyecto", padding=10)
        project_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(project_frame, text="Carpeta del Proyecto Laravel:").pack(anchor=tk.W)
        path_frame = ttk.Frame(project_frame)
        path_frame.pack(fill=tk.X, pady=5)
        
        ttk.Entry(path_frame, textvariable=self.project_path_var, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(path_frame, text="Seleccionar", command=self.select_project_folder).pack(side=tk.RIGHT, padx=(10,0))
        
        # Selección de idioma
        language_frame = ttk.Frame(project_frame)
        language_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(language_frame, text="Idioma de las tablas:").pack(side=tk.LEFT)
        ttk.Combobox(language_frame, textvariable=self.language_var, 
                    values=["español", "inglés"], state="readonly", width=15).pack(side=tk.LEFT, padx=(10,0))
        
    def setup_generation_tab(self, notebook):
        """Configurar pestaña de generación"""
        gen_frame = ttk.Frame(notebook)
        notebook.add(gen_frame, text="Generación de Modelos")
        
        # Frame de control
        control_frame = ttk.Frame(gen_frame)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(control_frame, text="Escanear Tablas", 
                  command=self.scan_tables).pack(side=tk.LEFT, padx=(0,10))
        ttk.Button(control_frame, text="Generar Modelos Seleccionados", 
                  command=self.generate_models).pack(side=tk.LEFT)
        
        # Lista de tablas con scrollbars
        list_frame = ttk.LabelFrame(gen_frame, text="Tablas Disponibles para Generar Modelos", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame contenedor para treeview y scrollbars
        tree_container = ttk.Frame(list_frame)
        tree_container.pack(fill=tk.BOTH, expand=True)
        
        # Treeview para mostrar tablas
        self.tables_tree = ttk.Treeview(tree_container, columns=("table", "model", "status"), show="tree headings")
        self.tables_tree.heading("#0", text="Seleccionar")
        self.tables_tree.heading("table", text="Tabla")
        self.tables_tree.heading("model", text="Modelo Generado")
        self.tables_tree.heading("status", text="Estado")
        
        self.tables_tree.column("#0", width=100, minwidth=80)
        self.tables_tree.column("table", width=200, minwidth=150)
        self.tables_tree.column("model", width=200, minwidth=150)
        self.tables_tree.column("status", width=150, minwidth=100)
        
        # Scrollbars para el treeview
        tree_scroll_v = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.tables_tree.yview)
        tree_scroll_h = ttk.Scrollbar(tree_container, orient=tk.HORIZONTAL, command=self.tables_tree.xview)
        
        # Configurar treeview con scrollbars
        self.tables_tree.configure(yscrollcommand=tree_scroll_v.set, xscrollcommand=tree_scroll_h.set)
        
        # Posicionar treeview y scrollbars usando grid para mejor control
        self.tables_tree.grid(row=0, column=0, sticky="nsew")
        tree_scroll_v.grid(row=0, column=1, sticky="ns")
        tree_scroll_h.grid(row=1, column=0, sticky="ew")
        
        # Configurar pesos para que se expanda correctamente
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
    def setup_console_tab(self, notebook):
        """Configurar pestaña de consola"""
        console_frame = ttk.Frame(notebook)
        notebook.add(console_frame, text="Consola")
        
        # Área de texto para mensajes
        self.console_text = scrolledtext.ScrolledText(console_frame, wrap=tk.WORD, height=30)
        self.console_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Botón para limpiar consola
        clear_frame = ttk.Frame(console_frame)
        clear_frame.pack(fill=tk.X, padx=10, pady=(0,10))
        
        ttk.Button(clear_frame, text="Limpiar Consola", 
                  command=self.clear_console).pack(side=tk.RIGHT)
        
    def log_message(self, message, level="INFO"):
        """Agregar mensaje a ambas consolas (configuración y consola dedicada)"""
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted_message = f"[{timestamp}] [{level}] {message}\n"
        
        # Log en la consola principal (pestaña Consola)
        if hasattr(self, 'console_text'):
            self.console_text.insert(tk.END, formatted_message)
            self.console_text.see(tk.END)
        
        # Log en la consola de configuración (pestaña Configuración)
        if hasattr(self, 'config_log'):
            self.config_log.insert(tk.END, formatted_message, level)
            self.config_log.see(tk.END)
        
        self.root.update_idletasks()
        
    def clear_console(self):
        """Limpiar la consola principal"""
        if hasattr(self, 'console_text'):
            self.console_text.delete(1.0, tk.END)
            
    def clear_config_log(self):
        """Limpiar el log de configuración"""
        if hasattr(self, 'config_log'):
            self.config_log.delete(1.0, tk.END)
        
    def test_connection(self):
        """Probar conexión a la base de datos"""
        self.log_message("Probando conexión a la base de datos...")
        
        def test_db():
            try:
                success = self.db_connection.connect(
                    host=self.host_var.get(),
                    port=self.port_var.get(),
                    database=self.db_var.get(),
                    user=self.user_var.get(),
                    password=self.password_var.get()
                )
                
                if success:
                    self.log_message("✓ Conexión exitosa a PostgreSQL", "SUCCESS")
                    messagebox.showinfo("Conexión", "Conexión exitosa a la base de datos")
                else:
                    self.log_message("✗ Error al conectar a PostgreSQL", "ERROR")
                    messagebox.showerror("Error", "No se pudo conectar a la base de datos")
                    
            except Exception as e:
                self.log_message(f"✗ Error de conexión: {str(e)}", "ERROR")
                messagebox.showerror("Error", f"Error de conexión: {str(e)}")
        
        # Ejecutar en hilo separado
        threading.Thread(target=test_db, daemon=True).start()
        
    def select_project_folder(self):
        """Seleccionar carpeta del proyecto Laravel"""
        folder = filedialog.askdirectory(title="Seleccionar carpeta del proyecto Laravel")
        if folder:
            # Verificar que sea un proyecto Laravel válido
            models_path = os.path.join(folder, "app", "Models")
            if not os.path.exists(models_path):
                create = messagebox.askyesno(
                    "Carpeta Models no encontrada",
                    f"No se encontró la carpeta 'app/Models' en {folder}.\n¿Desea crearla?"
                )
                if create:
                    os.makedirs(models_path, exist_ok=True)
                    self.log_message(f"Carpeta creada: {models_path}")
                else:
                    return
                    
            self.project_path_var.set(folder)
            self.log_message(f"Proyecto seleccionado: {folder}")
            
    def scan_tables(self):
        """Escanear tablas de la base de datos"""
        if not self.project_path_var.get():
            messagebox.showerror("Error", "Debe seleccionar la carpeta del proyecto primero")
            return
            
        self.log_message("Iniciando escaneo de tablas...")
        
        def scan_db():
            try:
                # Conectar a la BD
                success = self.db_connection.connect(
                    host=self.host_var.get(),
                    port=self.port_var.get(),
                    database=self.db_var.get(),
                    user=self.user_var.get(),
                    password=self.password_var.get()
                )
                
                if not success:
                    self.log_message("✗ Error: No se pudo conectar a la base de datos", "ERROR")
                    return
                
                # Obtener tablas
                tables = self.db_connection.get_tables()
                self.log_message(f"Encontradas {len(tables)} tablas en total")
                
                # Filtrar tablas de auditoría
                filtered_tables = [t for t in tables if not t.startswith('aud_')]
                self.log_message(f"Tablas después de filtrar auditoría: {len(filtered_tables)}")
                
                # Obtener modelos existentes
                models_path = os.path.join(self.project_path_var.get(), "app", "Models")
                self.existing_models = self.get_existing_models(models_path)
                self.log_message(f"Modelos existentes encontrados: {len(self.existing_models)}")
                
                # Actualizar lista en UI
                self.update_tables_list(filtered_tables)
                
            except Exception as e:
                self.log_message(f"✗ Error durante el escaneo: {str(e)}", "ERROR")
                messagebox.showerror("Error", f"Error durante el escaneo: {str(e)}")
        
        threading.Thread(target=scan_db, daemon=True).start()
        
    def get_existing_models(self, models_path):
        """Obtener lista de modelos existentes"""
        existing = []
        if os.path.exists(models_path):
            for file in os.listdir(models_path):
                if file.endswith('.php'):
                    model_name = file.replace('.php', '')
                    existing.append(model_name)
        return existing
        
    def update_tables_list(self, tables):
        """Actualizar la lista de tablas en el TreeView"""
        # Limpiar árbol existente
        for item in self.tables_tree.get_children():
            self.tables_tree.delete(item)
            
        self.tables_data = []
        
        for table in tables:
            # Convertir nombre de tabla a nombre de modelo
            model_name = self.language_converter.convert_table_to_model(
                table, self.language_var.get()
            )
            
            # Verificar si el modelo ya existe
            status = "Ya existe" if model_name in self.existing_models else "Pendiente"
            
            if status == "Pendiente":
                # Solo agregar tablas sin modelo
                item_id = self.tables_tree.insert("", tk.END, text="☐", 
                                                 values=(table, model_name, status))
                self.tables_data.append({
                    'id': item_id,
                    'table': table,
                    'model': model_name,
                    'selected': False
                })
        
        # Bind para seleccionar/deseleccionar
        self.tables_tree.bind('<Button-1>', self.toggle_table_selection)
        
        self.log_message(f"Se encontraron {len(self.tables_data)} tablas disponibles para generar modelos")
        
    def toggle_table_selection(self, event):
        """Alternar selección de tabla"""
        region = self.tables_tree.identify("region", event.x, event.y)
        if region == "cell":
            item = self.tables_tree.identify_row(event.y)
            if item:
                # Encontrar en nuestros datos
                for table_data in self.tables_data:
                    if table_data['id'] == item:
                        table_data['selected'] = not table_data['selected']
                        new_text = "☑" if table_data['selected'] else "☐"
                        self.tables_tree.item(item, text=new_text)
                        break
                        
    def generate_models(self):
        """Generar modelos seleccionados"""
        selected_tables = [t for t in self.tables_data if t['selected']]
        
        if not selected_tables:
            messagebox.showwarning("Advertencia", "No hay tablas seleccionadas")
            return
            
        self.log_message(f"Iniciando generación de {len(selected_tables)} modelos...")
        
        def generate():
            try:
                # Crear generador de modelos
                self.model_generator = ModelGenerator(
                    self.db_connection,
                    self.project_path_var.get(),
                    self.language_converter,
                    self.language_var.get()
                )
                
                success_count = 0
                for table_data in selected_tables:
                    table_name = table_data['table']
                    model_name = table_data['model']
                    
                    self.log_message(f"Generando modelo {model_name} para tabla {table_name}...")
                    
                    if self.model_generator.generate_model(table_name, model_name):
                        success_count += 1
                        self.log_message(f"✓ Modelo {model_name} generado exitosamente", "SUCCESS")
                    else:
                        self.log_message(f"✗ Error generando modelo {model_name}", "ERROR")
                
                self.log_message(f"Proceso completado: {success_count}/{len(selected_tables)} modelos generados", "SUCCESS")
                messagebox.showinfo("Completado", f"Se generaron {success_count} de {len(selected_tables)} modelos")
                
                # Reescanear para actualizar la lista
                self.scan_tables()
                
            except Exception as e:
                self.log_message(f"✗ Error durante la generación: {str(e)}", "ERROR")
                messagebox.showerror("Error", f"Error durante la generación: {str(e)}")
        
        threading.Thread(target=generate, daemon=True).start()
    
    def quick_generate_all(self):
        """Generar automáticamente modelos para todas las tablas disponibles"""
        if not self.project_path_var.get():
            messagebox.showerror("Error", "Debe seleccionar la carpeta del proyecto primero")
            return
            
        self.log_message("Iniciando generación automática de todos los modelos...")
        
        def auto_generate():
            try:
                # Primero escanear tablas
                success = self.db_connection.connect(
                    host=self.host_var.get(),
                    port=self.port_var.get(),
                    database=self.db_var.get(),
                    user=self.user_var.get(),
                    password=self.password_var.get()
                )
                
                if not success:
                    self.log_message("✗ Error: No se pudo conectar a la base de datos", "ERROR")
                    return
                
                # Obtener tablas
                tables = self.db_connection.get_tables()
                filtered_tables = [t for t in tables if not t.startswith('aud_')]
                
                # Obtener modelos existentes
                models_path = os.path.join(self.project_path_var.get(), "app", "Models")
                self.existing_models = self.get_existing_models(models_path)
                
                # Crear generador de modelos
                self.model_generator = ModelGenerator(
                    self.db_connection,
                    self.project_path_var.get(),
                    self.language_converter,
                    self.language_var.get()
                )
                
                # Generar modelos para todas las tablas que no existen
                success_count = 0
                skipped_count = 0
                
                for table in filtered_tables:
                    model_name = self.language_converter.convert_table_to_model(
                        table, self.language_var.get()
                    )
                    
                    if model_name in self.existing_models:
                        skipped_count += 1
                        self.log_message(f"⚠ Saltando {model_name} - Ya existe")
                        continue
                    
                    self.log_message(f"Generando modelo {model_name} para tabla {table}...")
                    
                    if self.model_generator.generate_model(table, model_name):
                        success_count += 1
                        self.log_message(f"✓ Modelo {model_name} generado exitosamente", "SUCCESS")
                    else:
                        self.log_message(f"✗ Error generando modelo {model_name}", "ERROR")
                
                self.log_message(f"Proceso automático completado: {success_count} generados, {skipped_count} saltados", "SUCCESS")
                messagebox.showinfo("Completado", 
                    f"Generación automática completada:\n{success_count} modelos generados\n{skipped_count} modelos ya existían")
                
            except Exception as e:
                self.log_message(f"✗ Error durante la generación automática: {str(e)}", "ERROR")
                messagebox.showerror("Error", f"Error durante la generación automática: {str(e)}")
        
        threading.Thread(target=auto_generate, daemon=True).start()
    
    def go_to_generation_tab(self):
        """Cambiar a la pestaña de generación de modelos"""
        # Buscar el notebook y cambiar a la pestaña de generación
        notebook = None
        for child in self.root.winfo_children():
            if isinstance(child, ttk.Notebook):
                notebook = child
                break
        
        if notebook:
            notebook.select(1)  # Índice 1 = segunda pestaña (Generación de Modelos)
            self.log_message("Cambiando a selección manual de modelos...")