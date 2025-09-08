#!/usr/bin/env python3
"""
Generador de Modelos Laravel para PostgreSQL
Archivo principal - main.py
"""

import tkinter as tk
from tkinter import ttk
from gui.main_window import LaravelModelGenerator

def main():
    """Función principal de la aplicación"""
    root = tk.Tk()
    app = LaravelModelGenerator(root)
    root.mainloop()

if __name__ == "__main__":
    main()
