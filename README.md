# Extractor de Contexto de Proyecto para LLMs

Una herramienta sencilla con interfaz gráfica (GUI) construida en Python y CustomTkinter. Esta aplicación permite seleccionar una carpeta de un proyecto, visualizar su estructura de árbol y extraer el código fuente de todos los archivos relevantes en un solo texto formateado.

Ideal para copiar y pegar el contexto de un proyecto completo en ChatGPT, Claude, DeepSeek u otros modelos de IA.

## 🚀 Características

- **Interfaz Moderna:** GUI oscura/clara usando `customtkinter`.
- **Filtros Personalizables:** Ignora carpetas (ej: `node_modules`, `.git`) y archivos por extensión o nombre (ej: `*.lock`, `.env`).
- **Seguridad:** Bloqueo automático de lectura para archivos `.env` y binarios/imágenes.
- **Visualización de Árbol:** Muestra la estructura del directorio gráficamente.
- **Portapapeles:** Copia todo el resultado con un solo clic.

## 📦 Instalación

1. Clona el repositorio:
   ```bash
   git clone [https://github.com/s4mbu/project_context.git](https://github.com/s4mbu/project_context.git)
   cd context-extractor
   ```

2. Instala las dependencias:

  pip install -r requirements.txt

3. 🛠️ Uso:
   
Ejecuta el script principal:

python main.py

Haz clic en "Seleccionar Carpeta".

Ajusta las carpetas o archivos que quieras ignorar en los campos de texto.

Haz clic en "Generar Contexto Completo".

Usa el botón "Copiar al Portapapeles" y pégalo en tu IA favorita.