import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import time

# Configuración de apariencia
ctk.set_appearance_mode("light") 

# VENTANAS EMERGENTES

class VentanaConfiguracion(ctk.CTkToplevel):
    def __init__(self, parent, escala_actual, callback_escala, estilos):
        super().__init__(parent)
        self.title("Configuración")
        self.geometry("300x250") # Adaptado para móvil
        self.configure(fg_color=estilos["bg_ventana"])
        self.transient(parent)
        self.grab_set()
        
        panel = ctk.CTkFrame(self, fg_color=estilos["bg_panel"], corner_radius=15)
        panel.pack(pady=15, padx=15, fill="both", expand=True)

        ctk.CTkLabel(panel, text="Tamaño de la Fuente", font=estilos["fuente_subtitulo"], text_color="white").pack(pady=15)
        
        # Orientación vertical para los botones segmentados en pantallas pequeñas si es necesario
        self.seg_button = ctk.CTkSegmentedButton(panel, 
                                                values=["Pequeño", "Mediano", "Grande"],
                                                command=callback_escala)
        self.seg_button.set(escala_actual)
        self.seg_button.pack(pady=10, padx=10, fill="x")

class VentanaConfigColor(ctk.CTkToplevel):
    def __init__(self, parent, carpeta_actual, opciones_colores, estilos, callback):
        super().__init__(parent)
        self.title("Color de Carpeta")
        self.geometry("300x250") # Adaptado
        self.configure(fg_color=estilos["bg_ventana"])
        self.transient(parent)
        self.grab_set()
        self.callback = callback
        
        panel = ctk.CTkFrame(self, fg_color=estilos["bg_panel"], corner_radius=15)
        panel.pack(pady=15, padx=15, fill="both", expand=True)

        ctk.CTkLabel(panel, text=f"Color para:\n{carpeta_actual}", font=estilos["fuente_subtitulo"], text_color="white", justify="center").pack(pady=15)
        self.color_var = ctk.StringVar(value="Gris Azulado")
        self.menu_color = ctk.CTkOptionMenu(panel, values=list(opciones_colores.keys()), variable=self.color_var)
        self.menu_color.pack(pady=10, fill="x", padx=20)

        ctk.CTkButton(panel, text="Aplicar Color", font=estilos["fuente_btn"], fg_color=estilos["btn_azul"], command=self.aplicar).pack(pady=20)

    def aplicar(self):
        self.callback(self.color_var.get())
        self.destroy()

class VentanaEditar(ctk.CTkToplevel):
    def __init__(self, parent, texto, prio, carpeta_actual, lista_carpetas, info_prio, estilos, callback):
        super().__init__(parent)
        self.title("Editar Tarea")
        self.geometry("320x450") # Más alta y estrecha para teclado en pantalla
        self.configure(fg_color=estilos["bg_ventana"])
        self.transient(parent)
        self.grab_set()
        self.callback = callback
        
        panel = ctk.CTkFrame(self, fg_color=estilos["bg_panel"], corner_radius=15)
        panel.pack(pady=15, padx=15, fill="both", expand=True)

        ctk.CTkLabel(panel, text="Texto de la tarea:", font=estilos["fuente_texto"], text_color="white").pack(pady=(15, 5))
        self.entry = ctk.CTkEntry(panel, height=35)
        self.entry.insert(0, texto)
        self.entry.pack(pady=5, padx=15, fill="x")

        ctk.CTkLabel(panel, text="Prioridad:", font=estilos["fuente_texto"], text_color="white").pack(pady=(10, 5))
        self.prio_var = ctk.StringVar(value=prio)
        ctk.CTkOptionMenu(panel, values=list(info_prio.keys()), variable=self.prio_var).pack(pady=5, padx=15, fill="x")

        ctk.CTkLabel(panel, text="Mover a carpeta:", font=estilos["fuente_texto"], text_color="white").pack(pady=(10, 5))
        carpetas_validas = [c for c in lista_carpetas if c not in ["✅ Completados", "General"]]
        self.corp_var = ctk.StringVar(value=carpeta_actual)
        ctk.CTkOptionMenu(panel, values=["General"] + carpetas_validas, variable=self.corp_var).pack(pady=5, padx=15, fill="x")

        ctk.CTkButton(panel, text="Guardar Cambios", font=estilos["fuente_btn"], fg_color=estilos["btn_azul"], command=self.confirmar).pack(pady=20)

    def confirmar(self):
        if self.entry.get().strip():
            self.callback(self.entry.get(), self.prio_var.get(), self.corp_var.get())
            self.destroy()

class VentanaInput(ctk.CTkToplevel):
    def __init__(self, parent, callback, estilos):
        super().__init__(parent)
        self.title("Nueva Carpeta")
        self.geometry("300x220") # Adaptado
        self.configure(fg_color=estilos["bg_ventana"])
        self.transient(parent)
        self.grab_set()
        self.callback = callback
        
        panel = ctk.CTkFrame(self, fg_color=estilos["bg_panel"], corner_radius=15)
        panel.pack(pady=15, padx=15, fill="both", expand=True)

        ctk.CTkLabel(panel, text="Nombre de carpeta:", font=estilos["fuente_subtitulo"], text_color="white").pack(pady=15)
        self.entry = ctk.CTkEntry(panel)
        self.entry.pack(pady=5, padx=20, fill="x")

        ctk.CTkButton(panel, text="Crear Carpeta", font=estilos["fuente_btn"], fg_color=estilos["btn_verde"], command=self.enviar).pack(pady=15)

    def enviar(self):
        if self.entry.get().strip():
            self.callback(self.entry.get().strip())
            self.destroy()

# PRINCIPAL

class TodoApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Planificador Azul Ultra Pro")
        self.geometry("380x800") # Formato celular estándar (ej. 9:16)
        
        self.escala_fuente = "Mediano"
        self.PRIO_WEIGHT = {"🔴 Alta": 3, "🟡 Media": 2, "🟢 Baja": 1}

        # Paleta de colores original
        self.css = {
            "bg_ventana": "#1A5276", "bg_panel": "#05455E", "acento_suave": "#154360",
            "texto_oscuro": "#2C3E50", "texto_claro": "#ECF0F1",
            "btn_azul": "#3498DB", "btn_azul_hover": "#2980B9",
            "btn_verde": "#2ECC71", "btn_verde_hover": "#27AE60",
            "btn_peligro": "#E74C3C", "btn_peligro_hover": "#C0392B",
        }
        
        self.actualizar_estilos_fuente("Mediano")
        
        self.info_prioridades = {"🔴 Alta": {"color": "#943126"}, "🟡 Media": {"color": "#B7950B"}, "🟢 Baja": {"color": "#1D8348"}}
        self.iconos_categorias = {"Trabajo": "💼 Trabajo", "Escuela": "📚 Escuela", "Hogar": "🏠 Hogar"}
        
        self.opciones_colores = {
            "Gris Azulado": "#CFD8DC", "Azul Acero": "#85C1E9", "Verde Esmeralda": "#82E0AA",
            "Ocre Intenso": "#F7DC6F", "Rojo Terracota": "#E6B0AA", "Púrpura Profundo": "#C39BD3"
        }
        self.colores_carpetas = {}
        self.tareas_por_carpeta = {}
        self.modo_vista = "lista"

        self.configure(fg_color=self.css["bg_ventana"])

        # PANEL PRINCIPAL (márgenes reducidos para celular)
        self.main_panel = ctk.CTkFrame(self, fg_color=self.css["bg_panel"], corner_radius=20)
        self.main_panel.pack(pady=10, padx=10, fill="both", expand=True)

        # BARRA SUPERIOR (⚙️ + Título)
        self.top_bar = ctk.CTkFrame(self.main_panel, fg_color="transparent")
        self.top_bar.pack(fill="x", padx=10, pady=(15, 5))

        self.btn_config = ctk.CTkButton(self.top_bar, text="⚙️", width=40, height=40, 
                                    fg_color=self.css["acento_suave"], hover_color=self.css["btn_azul"],
                                    font=("Segoe UI", 18), command=self.abrir_configuracion)
        self.btn_config.pack(side="left")

        # Ajuste en título para que no desborde
        self.lbl_titulo = ctk.CTkLabel(self.top_bar, text="Dashboard", font=self.css["fuente_titulo"], text_color=self.css["texto_claro"])
        self.lbl_titulo.pack(expand=True)

        # SECCIÓN DE ENTRADA COMPLETA (Apilada verticalmente para móvil)
        self.input_frame = ctk.CTkFrame(self.main_panel, fg_color="transparent")
        self.input_frame.pack(pady=5, padx=15, fill="x")

        self.entry_tarea = ctk.CTkEntry(self.input_frame, placeholder_text="Nueva tarea...", height=40, font=self.css["fuente_texto"])
        self.entry_tarea.pack(pady=5, fill="x")

        # Menús en una fila para ahorrar espacio si cabe, o apilados
        self.menus_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.menus_frame.pack(fill="x")
        self.menus_frame.grid_columnconfigure((0, 1), weight=1)

        self.menu_cat = ctk.CTkOptionMenu(self.menus_frame, values=list(self.iconos_categorias.values()), height=40, font=self.css["fuente_texto"])
        self.menu_cat.set("Categoría")
        self.menu_cat.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        self.menu_prio = ctk.CTkOptionMenu(self.menus_frame, values=list(self.info_prioridades.keys()), height=40, font=self.css["fuente_texto"])
        self.menu_prio.set("Prioridad")
        self.menu_prio.grid(row=0, column=1, padx=(5, 0), sticky="ew")

        # BOTONES DE ACCIÓN (En cuadrícula para adaptarse al ancho celular)
        self.btn_frame = ctk.CTkFrame(self.main_panel, fg_color="transparent")
        self.btn_frame.pack(pady=5, padx=15, fill="x")
        self.btn_frame.grid_columnconfigure((0, 1), weight=1)

        self.btn_agregar = ctk.CTkButton(self.btn_frame, text="➕ Agregar", font=self.css["fuente_btn"], fg_color=self.css["btn_azul"], command=self.agregar_tarea, height=40)
        self.btn_agregar.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.btn_nueva_carpeta = ctk.CTkButton(self.btn_frame, text="📁 Nueva", font=self.css["fuente_btn"], fg_color=self.css["btn_verde"], command=lambda: VentanaInput(self, self.crear_nueva_tab, self.css), height=40)
        self.btn_nueva_carpeta.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.btn_borrar_carpeta = ctk.CTkButton(self.btn_frame, text="🗑️ Borrar", font=self.css["fuente_btn"], fg_color=self.css["btn_peligro"], command=self.eliminar_carpeta_actual, height=40)
        self.btn_borrar_carpeta.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        self.btn_color_carpeta = ctk.CTkButton(self.btn_frame, text="🎨 Color", font=self.css["fuente_btn"], fg_color="#9B59B6", command=self.abrir_config_color, height=40)
        self.btn_color_carpeta.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        self.btn_vista = ctk.CTkButton(self.btn_frame, text="🔲 Vista", font=self.css["fuente_btn"], fg_color="#E67E22", command=self.alternar_vista, height=40)
        self.btn_vista.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky="ew")

        # TABS (Ajustado el padding)
        self.tab_view = ctk.CTkTabview(self.main_panel, fg_color="#14618B", segmented_button_selected_color=self.css["btn_azul"], corner_radius=15)
        self.tab_view._segmented_button.configure(font=self.css["fuente_texto"])
        self.tab_view.pack(pady=5, padx=10, fill="both", expand=True)
        
        self.scroll_folders = {}
        self.crear_nueva_tab("General")
        self.crear_nueva_tab("✅ Completados")

    def actualizar_estilos_fuente(self, nivel):
        # Fuentes ligeramente más pequeñas para encajar en el móvil
        escl = {"Pequeño": 0.80, "Mediano": 0.95, "Grande": 1.15}[nivel]
        self.css.update({
            "fuente_titulo": ("Segoe UI", int(24 * escl), "bold"),
            "fuente_subtitulo": ("Segoe UI", int(15 * escl), "bold"),
            "fuente_texto": ("Segoe UI", int(13 * escl)),
            "fuente_btn": ("Segoe UI", int(13 * escl), "bold"),
            "fuente_pequena": ("Segoe UI", int(11 * escl))
        })

    def cambiar_escala_global(self, nivel):
        self.escala_fuente = nivel
        self.actualizar_estilos_fuente(nivel)
        
        # Actualizar UI estática
        self.lbl_titulo.configure(font=self.css["fuente_titulo"])
        self.entry_tarea.configure(font=self.css["fuente_texto"])
        self.menu_cat.configure(font=self.css["fuente_texto"])
        self.menu_prio.configure(font=self.css["fuente_texto"])
        for btn in [self.btn_agregar, self.btn_nueva_carpeta, self.btn_borrar_carpeta, self.btn_color_carpeta, self.btn_vista]:
            btn.configure(font=self.css["fuente_btn"])
        self.tab_view._segmented_button.configure(font=self.css["fuente_texto"])
        
        # Actualizar tareas dinámicas
        for carpeta in self.tareas_por_carpeta:
            for item in self.tareas_por_carpeta[carpeta]:
                item['lbl_t'].configure(font=self.css["fuente_subtitulo"])
                item['lbl_prio'].configure(font=self.css["fuente_pequena"])
                item['lbl_h'].configure(font=self.css["fuente_pequena"])
            self.aplicar_layout(carpeta)

    def abrir_configuracion(self):
        VentanaConfiguracion(self, self.escala_fuente, self.cambiar_escala_global, self.css)

    def abrir_config_color(self):
        n = self.tab_view.get()
        if n in ["General", "✅ Completados"]: return
        VentanaConfigColor(self, n, self.opciones_colores, self.css, self.aplicar_color_a_carpeta)

    def aplicar_color_a_carpeta(self, nombre_color):
        n, hex_c = self.tab_view.get(), self.opciones_colores[nombre_color]
        self.colores_carpetas[n] = hex_c
        for it in self.tareas_por_carpeta[n]: it['frame'].configure(fg_color=hex_c)
        for it in self.tareas_por_carpeta["General"]:
            if it.get('origen') == n: it['frame'].configure(fg_color=hex_c)

    def crear_nueva_tab(self, nombre):
        if nombre in self.scroll_folders: return
        self.tab_view.add(nombre)
        scroll = ctk.CTkScrollableFrame(self.tab_view.tab(nombre), fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=5, pady=5)
        self.scroll_folders[nombre], self.tareas_por_carpeta[nombre] = scroll, []
        self.colores_carpetas[nombre] = "#CFD8DC"
        self.tab_view.set(nombre)

    def agregar_tarea(self):
        t, c, p, carp = self.entry_tarea.get().strip(), self.menu_cat.get(), self.menu_prio.get(), self.tab_view.get()
        if not t or c == "Categoría" or p == "Prioridad" or carp == "✅ Completados":
            messagebox.showwarning("Atención", "Completa todos los campos")
            return
        
        tid = time.time()
        self.crear_item_tarea(t, c, p, carp, datetime.now().strftime("%H:%M"), task_id=tid)
        if carp != "General":
            self.crear_item_tarea(t, c, p, "General", datetime.now().strftime("%H:%M"), task_id=tid, color_override=self.colores_carpetas[carp], origen=carp)
        self.entry_tarea.delete(0, 'end')

    def crear_item_tarea(self, texto, cat, prio, carpeta, hora, completada=False, task_id=None, color_override=None, origen=None):
        parent = self.scroll_folders[carpeta]
        color_f = color_override if color_override else self.colores_carpetas.get(carpeta, "#CFD8DC")
        
        # Estructura adaptada: Info arriba, botones de control abajo para fácil acceso táctil
        frame = ctk.CTkFrame(parent, fg_color=color_f, border_width=2, border_color="#BDC3C7", corner_radius=12)
        frame.grid_columnconfigure(1, weight=1)

        prio_lbl = ctk.CTkLabel(frame, text=prio, font=self.css["fuente_pequena"], fg_color=self.info_prioridades[prio]["color"], text_color="white", corner_radius=8, width=70)
        prio_lbl.grid(row=0, column=0, padx=10, pady=(15, 0), sticky="n")
        
        info_f = ctk.CTkFrame(frame, fg_color="transparent")
        info_f.grid(row=0, column=1, padx=5, pady=(5, 0), sticky="nsew")
        
        disp_text = f"{texto} | {cat}" + (f" ({origen})" if carpeta == "General" and origen else "")
        lbl_t = ctk.CTkLabel(info_f, text=disp_text, text_color=self.css["texto_oscuro"], font=self.css["fuente_subtitulo"], anchor="w", justify="left")
        lbl_t.pack(fill="x", pady=(5, 0))
        
        lbl_h = ctk.CTkLabel(info_f, text=f"🕒 {hora}", text_color="#7F8C8D", font=self.css["fuente_pequena"], anchor="w")
        lbl_h.pack(fill="x", pady=(0, 5))

        # Botones en una nueva fila, abarcando columnas para mejor touch
        btn_f = ctk.CTkFrame(frame, fg_color="transparent")
        btn_f.grid(row=1, column=0, columnspan=2, pady=(0, 10), padx=10, sticky="e")

        if not completada:
            ctk.CTkButton(btn_f, text="✓", width=40, height=35, fg_color=self.css["btn_verde"], command=lambda: self.completar_sincronizado(task_id, texto, cat, prio)).pack(side="left", padx=5)
            ctk.CTkButton(btn_f, text="✎", width=40, height=35, fg_color="#F1C40F", text_color="black", command=lambda: VentanaEditar(self, texto, prio, carpeta, list(self.scroll_folders.keys()), self.info_prioridades, self.css, lambda nt, np, nc: self.actualizar_tarea_sincronizada(task_id, nt, np, nc, cat))).pack(side="left", padx=5)

        ctk.CTkButton(btn_f, text="✕", width=40, height=35, fg_color=self.css["btn_peligro"], command=lambda: self.eliminar_sincronizado(task_id)).pack(side="left", padx=5)

        self.tareas_por_carpeta[carpeta].append({"frame": frame, "id": task_id, "lbl_t": lbl_t, "lbl_prio": prio_lbl, "lbl_h": lbl_h, "peso": self.PRIO_WEIGHT[prio], "origen": origen})
        self.aplicar_layout(carpeta)

    def eliminar_sincronizado(self, task_id):
        for c in list(self.tareas_por_carpeta.keys()):
            self.tareas_por_carpeta[c] = [item for item in self.tareas_por_carpeta[c] if not (item.get("id") == task_id and [item["frame"].destroy(), False][1])]
            self.aplicar_layout(c)

    def completar_sincronizado(self, tid, t, c, p):
        self.eliminar_sincronizado(tid)
        self.crear_item_tarea(t, c, p, "✅ Completados", datetime.now().strftime("%H:%M"), completada=True)

    def actualizar_tarea_sincronizada(self, tid, nt, np, nc, cat):
        self.eliminar_sincronizado(tid)
        self.crear_item_tarea(nt, cat, np, nc, f"{datetime.now().strftime('%H:%M')} (Editado)", task_id=tid)
        if nc != "General":
            self.crear_item_tarea(nt, cat, np, "General", f"{datetime.now().strftime('%H:%M')} (Editado)", task_id=tid, color_override=self.colores_carpetas[nc], origen=nc)

    def alternar_vista(self):
        self.modo_vista = "cuadricula" if self.modo_vista == "lista" else "lista"
        self.btn_vista.configure(text="📄 Lista" if self.modo_vista == "cuadricula" else "🔲 Vista")
        for carp in self.scroll_folders.keys(): self.aplicar_layout(carp)

    def aplicar_layout(self, carpeta):
        if carpeta not in self.tareas_por_carpeta: return
        scroll = self.scroll_folders[carpeta]
        for it in self.tareas_por_carpeta[carpeta]:
            it['frame'].pack_forget(); it['frame'].grid_forget()

        if self.modo_vista == "lista":
            for it in self.tareas_por_carpeta[carpeta]:
                it['frame'].pack(pady=6, fill="x", padx=2)
                # Ajuste de ancho de texto para lista móvil
                w_map_lista = {"Pequeño": 260, "Mediano": 240, "Grande": 220}
                it['lbl_t'].configure(wraplength=w_map_lista[self.escala_fuente])
        else:
            scroll.grid_columnconfigure((0, 1), weight=1)
            for i, it in enumerate(self.tareas_por_carpeta[carpeta]):
                it['frame'].grid(row=i // 2, column=i % 2, padx=4, pady=6, sticky="nsew")
                # Ajuste drástico de wraplength para que encajen dos columnas en celular
                w_map_grid = {"Pequeño": 110, "Mediano": 90, "Grande": 70}
                it['lbl_t'].configure(wraplength=w_map_grid[self.escala_fuente])

    def eliminar_carpeta_actual(self):
        n = self.tab_view.get()
        if n in ["General", "✅ Completados"]: return
        if messagebox.askyesno("Confirmar", f"¿Eliminar '{n}'?"):
            self.tareas_por_carpeta["General"] = [t for t in self.tareas_por_carpeta["General"] if t.get('origen') != n]
            self.tab_view.delete(n)
            del self.scroll_folders[n], self.tareas_por_carpeta[n]
            self.aplicar_layout("General")

if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()