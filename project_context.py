#!/usr/bin/env python3
import os
import customtkinter as ctk
from tkinter import filedialog
import fnmatch

# --- Configuration ---
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class CodeContextApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("Project Context Extractor")
        self.geometry("900x800")

        self.selected_path = ""
        self.files_to_read = []

        # --- UI Layout ---
        self.label_title = ctk.CTkLabel(
            self, text="Project Context Extractor", font=("Roboto", 20, "bold"))
        self.label_title.pack(pady=10)

        # Controls Container
        self.frame_controls = ctk.CTkFrame(self)
        self.frame_controls.pack(pady=5, padx=20, fill="x")

        # Row 0: Folder Selection
        self.btn_select = ctk.CTkButton(
            self.frame_controls, text="Seleccionar Carpeta", command=self.select_folder)
        self.btn_select.grid(row=0, column=0, padx=10, pady=10)

        self.lbl_path = ctk.CTkLabel(
            self.frame_controls, text="Ruta: Ninguna", text_color="gray", anchor="w")
        self.lbl_path.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # Row 1: Ignore Folders
        self.lbl_ignore_dirs = ctk.CTkLabel(
            self.frame_controls, text="Ignorar Carpetas:", anchor="e")
        self.lbl_ignore_dirs.grid(
            row=1, column=0, padx=10, pady=(0, 5), sticky="e")

        self.entry_ignore_dirs = ctk.CTkEntry(
            self.frame_controls, placeholder_text="node_modules, .git")
        self.entry_ignore_dirs.grid(
            row=1, column=1, padx=10, pady=(0, 5), sticky="ew")

        # Row 2: Ignore Files
        self.lbl_ignore_files = ctk.CTkLabel(
            self.frame_controls, text="Ignorar Archivos:", anchor="e")
        self.lbl_ignore_files.grid(
            row=2, column=0, padx=10, pady=(0, 10), sticky="e")

        self.entry_ignore_files = ctk.CTkEntry(
            self.frame_controls, placeholder_text="*.lock, .env")
        self.entry_ignore_files.grid(
            row=2, column=1, padx=10, pady=(0, 10), sticky="ew")

        # Grid config
        self.frame_controls.grid_columnconfigure(1, weight=1)

        # Action Buttons
        self.frame_actions = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_actions.pack(pady=5)

        self.btn_run = ctk.CTkButton(self.frame_actions, text="Generar Contexto Completo",
                                     command=self.generate_full_context, fg_color="green", state="disabled")
        self.btn_run.pack(side="left", padx=5)

        self.btn_copy = ctk.CTkButton(self.frame_actions, text="Copiar al Portapapeles",
                                      command=self.copy_to_clipboard, fg_color="#E07A5F", state="disabled")
        self.btn_copy.pack(side="left", padx=5)

        # Output Textbox
        self.textbox = ctk.CTkTextbox(self, font=("Consolas", 12))
        self.textbox.pack(pady=10, padx=20, fill="both", expand=True)

        # Set Defaults (Generic for GitHub)
        default_dirs = ".git, node_modules, venv, __pycache__, .idea, .vscode, dist, build, coverage"
        default_files = ".env, .DS_Store, *.pyc, *.png, *.jpg, *.jpeg, *.gif, *.ico, *.svg, *.lock, package-lock.json, yarn.lock"

        self.entry_ignore_dirs.insert(0, default_dirs)
        self.entry_ignore_files.insert(0, default_files)

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.selected_path = folder
            self.lbl_path.configure(
                text=f".../{os.path.basename(folder)}", text_color=("black", "white"))
            self.btn_run.configure(state="normal")

    def copy_to_clipboard(self):
        content = self.textbox.get("0.0", "end")
        self.clipboard_clear()
        self.clipboard_append(content)
        self.btn_copy.configure(text="¡Copiado!", fg_color="gray")
        self.after(2000, lambda: self.btn_copy.configure(
            text="Copiar al Portapapeles", fg_color="#E07A5F"))

    def generate_full_context(self):
        if not self.selected_path:
            return

        # Reset UI
        self.textbox.delete("0.0", "end")
        self.files_to_read = []

        # Parse patterns
        raw_ignore_dirs = self.entry_ignore_dirs.get()
        ignored_folders = [x.strip()
                           for x in raw_ignore_dirs.split(",") if x.strip()]

        raw_ignore_files = self.entry_ignore_files.get()
        ignored_files_patterns = [
            x.strip() for x in raw_ignore_files.split(",") if x.strip()]

        # Security: Always force ignore .env files to prevent leaking keys
        if ".env" not in ignored_files_patterns:
            ignored_files_patterns.append(".env")

        self.textbox.insert("end", "GENERANDO ESTRUCTURA...\n")
        self.update()  # Refresh UI

        try:
            # 1. Generate Tree
            tree_str = self._get_tree_string(
                self.selected_path,
                ignored_folders=ignored_folders,
                ignored_files_patterns=ignored_files_patterns
            )

            final_output = "================ ESTADO DEL PROYECTO ================\n"
            final_output += f"Raíz: {self.selected_path}\n\n"
            final_output += "--- ESTRUCTURA DE DIRECTORIOS ---\n"
            final_output += tree_str
            final_output += "\n\n--- CONTENIDO DE LOS ARCHIVOS ---\n"

            self.textbox.insert("end", tree_str + "\nLeyendo archivos...\n")
            self.update()

            # 2. Read Files
            for file_path in self.files_to_read:
                rel_path = os.path.relpath(file_path, self.selected_path)
                content = self._read_file_safe(file_path)

                final_output += f"\n\n🔻 ARCHIVO: {rel_path}\n"
                final_output += "--------------------------------------------------\n"
                final_output += content
                final_output += "\n--------------------------------------------------\n"

            # Display Result
            self.textbox.delete("0.0", "end")
            self.textbox.insert("0.0", final_output)
            self.btn_copy.configure(state="normal")

        except Exception as e:
            self.textbox.insert("end", f"\nError Fatal: {str(e)}")

    def _get_tree_string(self, dir_path, prefix="", ignored_folders=[], ignored_files_patterns=[]):
        output = ""
        try:
            contents = os.listdir(dir_path)
            contents.sort()
            pointer_mid, pointer_last = "├── ", "└── "
            count = len(contents)

            for i, item in enumerate(contents):
                path = os.path.join(dir_path, item)
                is_last = (i == count - 1)
                connector = pointer_last if is_last else pointer_mid

                output += f"{prefix}{connector}{item}"

                if os.path.isdir(path):
                    output += "\n"
                    extension = "    " if is_last else "│   "
                    if item in ignored_folders:
                        output += f"{prefix}{extension}└── [Contenido Ignorado]\n"
                    else:
                        output += self._get_tree_string(
                            path, prefix + extension, ignored_folders, ignored_files_patterns)
                else:
                    # File Logic
                    should_ignore = False
                    for pattern in ignored_files_patterns:
                        if fnmatch.fnmatch(item, pattern):
                            should_ignore = True
                            break

                    if should_ignore:
                        output += " (Ignorado)\n"
                    else:
                        output += "\n"
                        self.files_to_read.append(path)

        except PermissionError:
            output += f"{prefix}[Acceso Denegado]\n"
        return output

    def _read_file_safe(self, filepath):
        """Intenta leer archivo como texto. Si es binario, lo salta."""
        ignore_exts = {'.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf',
                       '.exe', '.dll', '.zip', '.tar', '.gz', '.svg', '.pyc'}
        _, ext = os.path.splitext(filepath)
        if ext.lower() in ignore_exts:
            return "[Archivo binario o multimedia omitido]"

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            return "[Error: Archivo binario o codificación no soportada]"
        except Exception as e:
            return f"[Error al leer archivo: {str(e)}]"


if __name__ == "__main__":
    app = CodeContextApp()
    app.mainloop()
