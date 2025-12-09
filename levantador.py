import tkinter as tk 
import ttkbootstrap as tb
from ttkbootstrap.dialogs import Messagebox
from tkinter import filedialog
import subprocess
import threading
import json
import os
import time

CONFIG_FILE = ".levantador_config.json"

class App(tb.Window):
    def __init__(self):
        super().__init__(themename="darkly")#"flatly", "darkly", "cyborg", minty", "superhero", "slate", "solar", "spacelab", "united"
        self.title("El Levantador de Proyectos")
        self.geometry("900x700")
        self.resizable(False, False)

        self.projects = []
        self.processes = {}
        self.project_status = {}
        self.repo_path = ""

        self.load_config()
        self.create_widgets()
        self.load_projects_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_widgets(self):
        # Ruta principal
        frm_path = tb.Frame(self)
        frm_path.pack(fill="x", padx=10, pady=5)

        tb.Label(frm_path, text="Ruta repositorio:").pack(side="left")
        self.entry_path = tb.Entry(frm_path, width=70)
        self.entry_path.pack(side="left", padx=5)
        self.entry_path.insert(0, self.repo_path)
        tb.Button(frm_path, text="Buscar", command=self.browse_repo).pack(side="left")

        # Lista de proyectos
        frm_projects = tb.Frame(self)
        frm_projects.pack(fill="both", padx=10, pady=5, expand=True)

        self.listbox = tk.Listbox(frm_projects, height=15, width=80)
        self.listbox.pack(side="left", fill="both", expand=True)

        scrollbar = tb.Scrollbar(frm_projects, command=self.listbox.yview)
        scrollbar.pack(side="left", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        self.canvas_status = tb.Canvas(frm_projects, width=40)
        self.canvas_status.pack(side="left", padx=5, pady=5, fill="y")

        # Botones
        frm_actions = tb.Frame(self)
        frm_actions.pack(padx=10, pady=5)

        tb.Button(frm_actions, text="Agregar Proyecto", command=self.add_project).grid(row=0, column=0, padx=5, pady=5)
        tb.Button(frm_actions, text="Remover Proyecto", command=self.remove_project).grid(row=0, column=1, padx=5, pady=5)
        tb.Button(frm_actions, text="Correr", command=self.run_selected_project).grid(row=0, column=2, padx=5, pady=5)
        tb.Button(frm_actions, text="Parar", command=self.stop_selected_project).grid(row=0, column=3, padx=5, pady=5)
        tb.Button(frm_actions, text="Reiniciar", command=self.restart_selected_project).grid(row=0, column=4, padx=5, pady=5)
        tb.Button(frm_actions, text="Correr Todos", command=self.run_all_projects).grid(row=0, column=5, padx=5, pady=5)
        tb.Button(frm_actions, text="Parar Todos", command=self.stop_all_projects).grid(row=0, column=6, padx=5, pady=5)

        # Consola
        self.frm_log = tb.Frame(self)
        self.frm_log.pack(fill="both", expand=True, padx=10, pady=5)

        tb.Label(self.frm_log, text="Consola:").pack(anchor="w")
        self.text_log = tb.Text(self.frm_log, height=12, wrap="word", state=tb.DISABLED)
        self.text_log.pack(side="left", fill="both", expand=True)

        scrollbar_log = tb.Scrollbar(self.frm_log, command=self.text_log.yview)
        scrollbar_log.pack(side="left", fill="y")
        self.text_log.config(yscrollcommand=scrollbar_log.set)

        self.btn_toggle_log = tb.Button(self, text="Ocultar Consola", command=self.toggle_log)
        self.btn_toggle_log.pack(pady=5)

    def browse_repo(self):
        path = filedialog.askdirectory()
        if path:
            self.repo_path = path
            self.entry_path.delete(0, tb.END)
            self.entry_path.insert(0, path)
            self.save_config()

    def toggle_log(self):
        if self.frm_log.winfo_viewable():
            self.frm_log.pack_forget()
            self.btn_toggle_log.config(text="Mostrar Consola")
        else:
            self.frm_log.pack(fill="both", expand=True, padx=10, pady=5)
            self.btn_toggle_log.config(text="Ocultar Consola")

    def append_log(self, text):
        def inner():
            self.text_log.config(state=tb.NORMAL)
            self.text_log.insert(tb.END, text + "\n")
            self.text_log.see(tb.END)
            self.text_log.config(state=tb.DISABLED)
        self.after(0, inner)

    def add_project(self):
        initial_dir = self.repo_path if os.path.isdir(self.repo_path) else os.getcwd()
        path = filedialog.askdirectory(initialdir=initial_dir)
        if path:
            name = os.path.basename(path)
            if name not in self.projects:
                self.projects.append(name)
                self.project_status[name] = "offline"
                self.save_config()
                self.load_projects_ui()

    def remove_project(self):
        sel = self.listbox.curselection()
        if sel:
            idx = sel[0]
            name = self.projects[idx]
            self.stop_process(name)
            del self.projects[idx]
            del self.project_status[name]
            self.save_config()
            self.load_projects_ui()

    def load_projects_ui(self):
        self.listbox.delete(0, tb.END)
        for p in self.projects:
            self.listbox.insert(tb.END, p)
        self.draw_status_indicators()

    def draw_status_indicators(self):
        def inner():
            self.canvas_status.delete("all")
            for idx, name in enumerate(self.projects):
                y = idx * 25 + 15
                color = {
                    "online": "green",
                    "starting": "yellow",
                    "offline": "red"
                }.get(self.project_status.get(name, "offline"), "red")
                self.canvas_status.create_oval(10, y, 25, y+15, fill=color)
        self.after(0, inner)

    def run_selected_project(self):
        sel = self.listbox.curselection()
        if sel:
            name = self.projects[sel[0]]
            threading.Thread(target=self.run_project, args=(name,), daemon=True).start()

    def stop_selected_project(self):
        sel = self.listbox.curselection()
        if sel:
            name = self.projects[sel[0]]
            self.stop_process(name)

    def restart_selected_project(self):
        sel = self.listbox.curselection()
        if sel:
            name = self.projects[sel[0]]
            self.stop_process(name)
            threading.Thread(target=self.run_project, args=(name,), daemon=True).start()

    def detect_project_type(self, path):
        """Detecta si el proyecto es Angular o Maven"""
        # Verificar si es proyecto Angular
        package_json = os.path.join(path, "package.json")
        if os.path.exists(package_json):
            try:
                with open(package_json, 'r') as f:
                    data = json.load(f)
                    # Verificar si tiene @angular/core en dependencies o devDependencies
                    deps = data.get('dependencies', {})
                    dev_deps = data.get('devDependencies', {})
                    if '@angular/core' in deps or '@angular/core' in dev_deps:
                        return 'angular'
            except:
                pass
        
        # Verificar si es proyecto Maven
        pom_xml = os.path.join(path, "pom.xml")
        if os.path.exists(pom_xml):
            return 'maven'
        
        return 'unknown'

    def run_project(self, name):
        if name in self.processes and self.processes[name].poll() is None:
            self.append_log(f"{name} ya está corriendo.")
            return True

        self.project_status[name] = "starting"
        self.draw_status_indicators()
        path = os.path.join(self.repo_path, name)

        # Detectar tipo de proyecto
        project_type = self.detect_project_type(path)
        
        # Configurar comando según el tipo de proyecto
        if project_type == 'angular':
            cmd = ["ng", "serve"]
            self.append_log(f"Iniciando proyecto Angular {name}...")
            success_keywords = ["Compiled successfully", "webpack compiled"]
        elif project_type == 'maven':
            # Configurar comandos específicos para config y eureka
            cmd = ["mvn", "spring-boot:run"]
            if "config" in name.lower():
                cmd = ["mvn", "spring-boot:run", "-Dspring-boot.run.arguments=--server.port=8888"]
                self.append_log(f"Iniciando {name} en puerto 8888...")
            elif "eureka" in name.lower():
                cmd = ["mvn", "spring-boot:run", "-Dspring-boot.run.arguments=--server.port=8761"]
                self.append_log(f"Iniciando {name} en puerto 8761...")
            else:
                self.append_log(f"Iniciando proyecto Maven {name}...")
            success_keywords = ["Started"]
        else:
            self.append_log(f"Tipo de proyecto desconocido para {name}")
            self.project_status[name] = "offline"
            self.draw_status_indicators()
            return False

        try:
            proc = subprocess.Popen(
                cmd,
                cwd=path,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            self.processes[name] = proc

            def read_output():
                try:
                    for line in proc.stdout:
                        self.append_log(f"[{name}] {line.strip()}")
                        # Verificar si el proyecto se inició correctamente
                        if any(keyword in line for keyword in success_keywords):
                            self.project_status[name] = "online"
                            self.draw_status_indicators()
                    self.project_status[name] = "offline"
                    self.draw_status_indicators()
                except Exception as e:
                    self.append_log(f"Error en hilo de {name}: {e}")

            threading.Thread(target=read_output, daemon=True).start()
            return True
        except Exception as e:
            self.append_log(f"Error al ejecutar {name}: {e}")
            self.project_status[name] = "offline"
            self.draw_status_indicators()
            return False

    def stop_process(self, name):
        if name in self.processes:
            proc = self.processes[name]
            if proc.poll() is None:
                self.append_log(f"Deteniendo {name}...")
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
            del self.processes[name]
            self.project_status[name] = "offline"
            self.draw_status_indicators()

    def run_all_projects(self):
        def runner():
            for name in self.projects:
                success = self.run_project(name)
                if not success:
                    break
                while self.project_status[name] == "starting":
                    time.sleep(1)
        threading.Thread(target=runner, daemon=True).start()

    def stop_all_projects(self):
        for name in list(self.processes.keys()):
            self.stop_process(name)

    def save_config(self):
        data = {
            "repo_path": self.entry_path.get(),
            "projects": self.projects
        }
        with open(CONFIG_FILE, "w") as f:
            json.dump(data, f)

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r") as f:
                data = json.load(f)
                self.repo_path = data.get("repo_path", "")
                self.projects = data.get("projects", [])
                for name in self.projects:
                    self.project_status[name] = "offline"

    def on_close(self):
        if self.processes:
            confirm = Messagebox.askyesno("Salir", "Hay procesos en ejecución. ¿Quieres detenerlos y salir?")
            if not confirm:
                return
            self.append_log("Deteniendo procesos activos antes de salir...")
            for name in list(self.processes.keys()):
                self.stop_process(name)
            # para esperar que terminen
            time.sleep(1)
        self.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()
