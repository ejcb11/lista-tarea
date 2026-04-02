import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import re

# Configuración de apariencia global
ctk.set_appearance_mode("light") 

class VentanaInput(ctk.CTkToplevel):
    def __init__(self, parent, callback, estilos):
        super().__init__(parent)
        self.title("Nueva Carpeta")
        self.geometry("400x220")
        self.configure(fg_color=estilos["bg_ventana"])
        self.transient(parent)
        self.grab_set()
        self.callback = callback
        
        self.panel = ctk.CTkFrame(self, fg_color=estilos["bg_panel"], corner_radius=15, border_width=2, border_color=estilos["acento_suave"])
        self.panel.pack(pady=20, padx=20, fill="both", expand=True)

        ctk.CTkLabel(self.panel, text="Nombre de la nueva carpeta:", font=estilos["fuente_subtitulo"], text_color="white").pack(pady=15)
        
# Validación de longitud para carpetas (Máx 20 para que quepa en el tab)
        vcmd = (self.register(lambda P: len(P) <= 20), '%P')
        self.entry = ctk.CTkEntry(self.panel, width=280, height=35, validate="key", validatecommand=vcmd)
        self.entry.pack(pady=5)

        ctk.CTkButton(self.panel, text="Crear Carpeta", font=estilos["fuente_btn"], 
                      fg_color=estilos["btn_verde"], hover_color=estilos["btn_verde_hover"], 
                      cursor="hand2", command=self.enviar).pack(pady=15)

    def enviar(self):
        nombre = self.entry.get().strip()
        if nombre:
            self.callback(nombre)
            self.destroy()

class VentanaEditar(ctk.CTkToplevel):
    def __init__(self, parent, texto, prio, carpeta_actual, lista_carpetas, info_prio, estilos, callback):
        super().__init__(parent)
        self.title("Editar Tarea")
        self.geometry("450x420")
        self.configure(fg_color=estilos["bg_ventana"])
        self.transient(parent)
        self.grab_set()
        self.callback = callback
        
        self.panel = ctk.CTkFrame(self, fg_color=estilos["bg_panel"], corner_radius=15, border_width=2, border_color=estilos["acento_suave"])
        self.panel.pack(pady=20, padx=20, fill="both", expand=True)

        ctk.CTkLabel(self.panel, text="Nueva tarea... (debe contener caracteres):", font=estilos["fuente_texto"], text_color="white").pack(pady=(15, 5))
        
# Validación de 50 caracteres
        vcmd = (self.register(lambda P: len(P) <= 50), '%P')
        self.entry = ctk.CTkEntry(self.panel, width=320, height=35, validate="key", validatecommand=vcmd)
        self.entry.insert(0, texto)
        self.entry.pack(pady=5)

        ctk.CTkLabel(self.panel, text="Prioridad:", font=estilos["fuente_texto"], text_color="white").pack(pady=(10, 5))
        self.prio_var = ctk.StringVar(value=prio)
        self.menu_prio = ctk.CTkOptionMenu(self.panel, values=list(info_prio.keys()), variable=self.prio_var)
        self.menu_prio.pack(pady=5)

        ctk.CTkLabel(self.panel, text="Mover a carpeta:", font=estilos["fuente_texto"], text_color="white").pack(pady=(10, 5))
        carpetas_validas = [c for c in lista_carpetas if c != "✅ Completados"]
        self.corp_var = ctk.StringVar(value=carpeta_actual)
        self.menu_corp = ctk.CTkOptionMenu(self.panel, values=carpetas_validas, variable=self.corp_var)
        self.menu_corp.pack(pady=5)

        ctk.CTkButton(self.panel, text="Guardar Cambios", font=estilos["fuente_btn"], 
                      fg_color=estilos["btn_azul"], hover_color=estilos["btn_azul_hover"], 
                      command=self.confirmar).pack(pady=20)

    def confirmar(self):
        texto = self.entry.get().strip()
        # Validación: No solo números
        if texto.isdigit():
            messagebox.showerror("Error", "La tarea debe contener caracteres, no solo números.")
            return
        
        if texto:
            self.callback(texto, self.prio_var.get(), self.corp_var.get())
            self.destroy()

class TodoApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Planificador Azul Ultra - Gestión Total")
        self.geometry("900x950")
        
        self.PRIO_WEIGHT = {"🔴 Alta": 3, "🟡 Media": 2, "🟢 Baja": 1}

        self.css = {
            "bg_ventana": "#1A5276", "bg_panel": "#05455E", "acento_suave": "#154360",
            "texto_oscuro": "#2C3E50", "texto_claro": "#ECF0F1",
            "btn_azul": "#3498DB", "btn_azul_hover": "#2980B9",
            "btn_verde": "#2ECC71", "btn_verde_hover": "#27AE60",
            "btn_peligro": "#E74C3C", "btn_peligro_hover": "#C0392B",
            "fuente_titulo": ("Segoe UI", 28, "bold"), "fuente_subtitulo": ("Segoe UI", 16, "bold"),
            "fuente_texto": ("Segoe UI", 14), "fuente_btn": ("Segoe UI", 14, "bold"),
            "fuente_pequena": ("Segoe UI", 11)
        }
        
        self.info_prioridades = {"🔴 Alta": {"color": "#C0392B"}, "🟡 Media": {"color": "#F39C12"}, "🟢 Baja": {"color": "#27AE60"}}
        self.iconos_categorias = {"Trabajo": "💼 Trabajo", "Escuela": "📚 Escuela", "Hogar": "🏠 Hogar"}

        self.configure(fg_color=self.css["bg_ventana"])
        self.tareas_por_carpeta = {}

# PANEL PRINCIPAL
        self.main_panel = ctk.CTkFrame(self, fg_color=self.css["bg_panel"], corner_radius=25)
        self.main_panel.pack(pady=30, padx=30, fill="both", expand=True)

        ctk.CTkLabel(self.main_panel, text="Mi Lista de Tareas", font=self.css["fuente_titulo"], text_color=self.css["texto_claro"]).pack(pady=(25, 15))

# SECCIÓN ENTRADA CON VALIDACIÓN
        self.input_container = ctk.CTkFrame(self.main_panel, fg_color="transparent")
        self.input_container.pack(pady=10, padx=30, fill="x")

        vcmd_50 = (self.register(lambda P: len(P) <= 50), '%P')
        self.entry_tarea = ctk.CTkEntry(self.input_container, placeholder_text="Nueva tarea (Máx 50)...", 
                                        height=45, font=self.css["fuente_texto"], corner_radius=10,
                                        validate="key", validatecommand=vcmd_50)
        self.entry_tarea.pack(side="left", padx=10, expand=True, fill="x")

        self.cat_var = ctk.StringVar(value="Categoría")
        self.menu_cat = ctk.CTkOptionMenu(self.input_container, values=list(self.iconos_categorias.values()), variable=self.cat_var, height=45)
        self.menu_cat.pack(side="left", padx=5)

        self.prio_var = ctk.StringVar(value="Prioridad")
        self.menu_prio = ctk.CTkOptionMenu(self.input_container, values=list(self.info_prioridades.keys()), variable=self.prio_var, height=45)
        self.menu_prio.pack(side="left", padx=5)

# BOTONES
        self.action_frame = ctk.CTkFrame(self.main_panel, fg_color="transparent")
        self.action_frame.pack(pady=20)

        self.btn_agregar = ctk.CTkButton(self.action_frame, text="➕ Agregar", font=self.css["fuente_btn"], fg_color=self.css["btn_azul"], command=self.agregar_tarea, width=150)
        self.btn_agregar.pack(side="left", padx=10)

        self.btn_nueva_carpeta = ctk.CTkButton(self.action_frame, text="📁 Nueva Carpeta", font=self.css["fuente_btn"], fg_color=self.css["btn_verde"], command=lambda: VentanaInput(self, self.crear_nueva_tab, self.css), width=150)
        self.btn_nueva_carpeta.pack(side="left", padx=10)

        self.btn_borrar_carpeta = ctk.CTkButton(self.action_frame, text="🗑️ Borrar Carpeta", font=self.css["fuente_btn"], fg_color=self.css["btn_peligro"], command=self.eliminar_carpeta_actual, width=150)
        self.btn_borrar_carpeta.pack(side="left", padx=10)

# TABS
        self.tab_view = ctk.CTkTabview(self.main_panel, fg_color="#14618B", segmented_button_selected_color=self.css["btn_azul"], corner_radius=15)
        self.tab_view.pack(pady=(10, 20), padx=30, fill="both", expand=True)
        
        self.scroll_folders = {}
        self.crear_nueva_tab("General")
        self.crear_nueva_tab("✅ Completados")

    def crear_nueva_tab(self, nombre):
        if nombre in self.scroll_folders: return
        self.tab_view.add(nombre)
        scroll = ctk.CTkScrollableFrame(self.tab_view.tab(nombre), fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self.scroll_folders[nombre] = scroll
        self.tareas_por_carpeta[nombre] = []
        self.tab_view.set(nombre)

    def eliminar_carpeta_actual(self):
        nombre_actual = self.tab_view.get()
        if nombre_actual in ["General", "✅ Completados"]:
            messagebox.showwarning("Atención", f"No puedes eliminar la carpeta '{nombre_actual}'")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar '{nombre_actual}'?"):
            self.tab_view.delete(nombre_actual)
            del self.scroll_folders[nombre_actual]
            del self.tareas_por_carpeta[nombre_actual]
            self.tab_view.set("General")

    def ordenar_tareas(self, carpeta):
        self.tareas_por_carpeta[carpeta].sort(key=lambda x: x['peso'], reverse=True)
        for item in self.tareas_por_carpeta[carpeta]:
            item['frame'].pack_forget()
        for item in self.tareas_por_carpeta[carpeta]:
            item['frame'].pack(pady=8, fill="x", padx=5)

    def agregar_tarea(self):
        t, c, p, carpeta = self.entry_tarea.get().strip(), self.cat_var.get(), self.prio_var.get(), self.tab_view.get()
        
 # Validaciones de Seguridad Originales
        if not t or c == "Categoría" or p == "Prioridad" or carpeta == "✅ Completados":
            messagebox.showwarning("Atención", "Completa todos los campos y elige una carpeta válida")
            return
        
        if t.isdigit():
            messagebox.showerror("Error", "El nombre de la tarea no puede ser solo números.")
            return

        self.crear_item_tarea(t, c, p, carpeta, datetime.now().strftime("%H:%M"))
        self.entry_tarea.delete(0, 'end')

    def crear_item_tarea(self, texto, cat, prio, carpeta, hora, completada=False):
        parent = self.scroll_folders[carpeta]
        frame = ctk.CTkFrame(parent, fg_color="white", border_width=2, border_color="#D6EAF8", corner_radius=12)
        
        if not completada:
            self.tareas_por_carpeta[carpeta].append({"frame": frame, "peso": self.PRIO_WEIGHT.get(prio, 0)})

        ctk.CTkLabel(frame, text=prio, font=self.css["fuente_texto"], fg_color=self.info_prioridades[prio]["color"], text_color="white", corner_radius=8, width=90).pack(side="left", padx=15, pady=15)
        info_f = ctk.CTkFrame(frame, fg_color="transparent"); info_f.pack(side="left", padx=10, expand=True, fill="x")
        lbl_t = ctk.CTkLabel(info_f, text=f"{texto} | {cat}", text_color=self.css["texto_oscuro"], font=self.css["fuente_subtitulo"], anchor="w"); lbl_t.pack(fill="x")
        lbl_h = ctk.CTkLabel(info_f, text=f"Hora: {hora}", text_color="#7F8C8D", font=self.css["fuente_pequena"], anchor="w"); lbl_h.pack(fill="x")

        if not completada:
            ctk.CTkButton(frame, text="✅", width=40, fg_color=self.css["btn_verde"], command=lambda: self.completar_y_limpiar(frame, texto, cat, prio, carpeta)).pack(side="right", padx=5)
            ctk.CTkButton(frame, text="✎", width=40, fg_color="#F1C40F", text_color="black", command=lambda: VentanaEditar(self, texto, prio, carpeta, list(self.scroll_folders.keys()), self.info_prioridades, self.css, lambda nt, np, nc: self.actualizar_tarea(frame, nt, np, nc, cat, lbl_t, lbl_h, carpeta))).pack(side="right", padx=5)

        ctk.CTkButton(frame, text="✕", width=40, fg_color=self.css["btn_peligro"], command=lambda: self.eliminar_item_lista(frame, carpeta)).pack(side="right", padx=(5, 15))

        if not completada:
            self.ordenar_tareas(carpeta)
        else:
            frame.pack(pady=8, fill="x", padx=5)

    def eliminar_item_lista(self, frame, carpeta):
        if carpeta in self.tareas_por_carpeta:
            self.tareas_por_carpeta[carpeta] = [i for i in self.tareas_por_carpeta[carpeta] if i['frame'] != frame]
        frame.destroy()

    def completar_y_limpiar(self, frame, t, c, p, carpeta):
        self.eliminar_item_lista(frame, carpeta)
        self.crear_item_tarea(t, c, p, "✅ Completados", self.obtener_tiempo(), True)

    def actualizar_tarea(self, frame_viejo, nt, np, nc, cat, lbl_t, lbl_h, carpeta_origen):
        self.eliminar_item_lista(frame_viejo, carpeta_origen)
        self.crear_item_tarea(nt, cat, np, nc, f"{self.obtener_tiempo()} (Editado)")

    def obtener_tiempo(self): return datetime.now().strftime("%H:%M")

if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()