# Laravel Automation Tool

## Descripción
**Versión 1.0.0**  
Este proyecto busca automatizar la creación del backend de Laravel a partir de una base de datos bien estructurada.  
Es un **generador de código automático** que facilita el desarrollo en proyectos con una gran cantidad de tablas, ahorrando tiempo y esfuerzo a los desarrolladores.

---

## Requisitos
- Python
- pip (gestor de paquetes de Python)

---

## Instalación

```bash
# Clona el repositorio
git clone https://github.com/daniel-flores-sys/Laravel_Automation_Tool.git
cd Laravel_Automation_Tool

# (Opcional) Crear y activar un entorno virtual
python -m venv venv
# En Windows PowerShell
.\env\Scripts\activate
# En macOS/Linux
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

---

## Uso

Para ejecutar el proyecto:

```bash
python ./main.py
```

---

## Estructura del proyecto

```
database/     # Configuración y manejo de base de datos
generators/   # Generadores automáticos de código para Laravel
gui/          # Interfaz de usuario
utils/        # Funciones auxiliares
main.py       # Script principal
requirements.txt  # Dependencias de Python
```

---

## Licencia

Este proyecto es de **código abierto** y está licenciado bajo los términos de la licencia **MIT**.
