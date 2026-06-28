# vista.py
import tkinter as tk
from tkinter import Canvas, messagebox
from tkinter import ttk

class PlanificadorVista(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("INF310 - Malla Curricular Interactiva")
        self.geometry("900x650")
        self.config(bg="#f4f6f9")
        self.materia_seleccionada = None
        self._crear_componentes()

    def _crear_componentes(self):
        # Panel Superior de Control
        panel_control = tk.Frame(self, bg="#2c3e50", height=60)
        panel_control.pack(fill=tk.X, side=tk.TOP)

        lbl_titulo = tk.Label(
            panel_control, text="Malla Curricular Dinámica", 
            font=("Arial", 14, "bold"), fg="white", bg="#2c3e50"
        )
        lbl_titulo.pack(side=tk.LEFT, padx=20, pady=15)

        self.btn_procesar = tk.Button(
            panel_control, text="⚙️ Generar Malla Gráfica", font=("Arial", 10, "bold"),
            bg="#2ecc71", fg="white", relief="flat", padx=15, pady=5, cursor="hand2"
        )
        self.btn_definir_prerequisitos = tk.Button(
            panel_control, text="🔗 Definir Prerrequisitos", font=("Arial", 9, "bold"),
            bg="#9b59b6", fg="white", relief="flat", padx=12, pady=5, cursor="hand2"
        )
        self.btn_definir_prerequisitos.pack(side=tk.RIGHT, padx=5, pady=12)

        self.btn_agregar_materia = tk.Button(
            panel_control, text="➕ Agregar Materia", font=("Arial", 9, "bold"),
            bg="#3498db", fg="white", relief="flat", padx=12, pady=5, cursor="hand2"
        )
        self.btn_agregar_materia.pack(side=tk.RIGHT, padx=5, pady=12)

        self.btn_restaurar = tk.Button(
            panel_control, text="↩️ Restaurar CSVs", font=("Arial", 9, "bold"),
            bg="#e74c3c", fg="white", relief="flat", padx=12, pady=5, cursor="hand2"
        )
        self.btn_restaurar.pack(side=tk.RIGHT, padx=5, pady=12)

        self.btn_procesar.pack(side=tk.RIGHT, padx=20, pady=12)

        # Contenedor principal para el Canvas y sus Scrollbars
        contenedor = tk.Frame(self, bg="#f4f6f9")
        contenedor.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # El Lienzo (Canvas) donde dibujaremos la malla
        self.canvas = tk.Canvas(contenedor, bg="white", highlightthickness=1, highlightbackground="#cbd5e1")
        
        # Scrollbars para movernos por la malla (horizontal y vertical)
        scroll_y = tk.Scrollbar(contenedor, orient=tk.VERTICAL, command=self.canvas.yview)
        scroll_x = tk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.canvas.xview)
        
        self.canvas.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.canvas.bind("<Button-1>", self._on_canvas_click)

        # Empaquetado de la estructura del Canvas
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

    def dibujar_malla(self, plan_semestral: list, nombres_map: dict, adyacencia_grafo: dict):
        """
        Dibuja de forma geométrica las materias organizadas en columnas por semestres
        y traza las flechas de prerrequisitos conectándolas.
        """
        self.canvas.delete("all")  # Limpiar lienzos anteriores
        self.flechas = []

        # Dimensiones de diseño de las tarjetas (Nodos)
        ANCHO_CARD = 130
        ALTO_CARD = 60
        DISTANCIA_X = 200  # Separación entre columnas de semestres
        DISTANCIA_Y = 90   # Separación vertical entre materias del mismo semestre
        X_INICIAL = 50
        Y_INICIAL = 80

        # Diccionario para guardar las coordenadas del centro de cada tarjeta { "INF110": (x, y) }
        coordenadas_nodos = {}

        # 1. PASO: Dibujar los títulos de los Semestres y las Tarjetas de las Materias
        for num_col, semestre_materias in enumerate(plan_semestral):
            x = X_INICIAL + (num_col * DISTANCIA_X)
            
            # Dibujar encabezado del semestre
            self.canvas.create_text(
                x + (ANCHO_CARD // 2), Y_INICIAL - 40,
                text=f"SEMESTRE {num_col + 1}", font=("Arial", 11, "bold"), fill="#34495e"
            )
            self.canvas.create_line(x, Y_INICIAL - 25, x + ANCHO_CARD, Y_INICIAL - 25, fill="#bdc3c7")

            for num_fila, materia in enumerate(semestre_materias):
                y = Y_INICIAL + (num_fila * DISTANCIA_Y)

                # Calcular puntos cardinales de la tarjeta para las flechas
                coordenadas_nodos[materia] = {
                    "izq": (x, y + (ALTO_CARD // 2)),
                    "der": (x + ANCHO_CARD, y + (ALTO_CARD // 2)),
                    "top": (x + (ANCHO_CARD // 2), y),
                    "bot": (x + (ANCHO_CARD // 2), y + ALTO_CARD)
                }

                # Dibujar el contenedor de la materia (Rectángulo con sombra simulada)
                self.canvas.create_rectangle(x+2, y+2, x + ANCHO_CARD+2, y + ALTO_CARD+2, fill="#e2e8f0", outline="")
                self.canvas.create_rectangle(
                    x, y, x + ANCHO_CARD, y + ALTO_CARD, fill="#ffffff",
                    outline="#3498db", width=2, tags=(f"card_{materia}", "card")
                )

                # Código de la materia (Sigla)
                self.canvas.create_text(
                    x + 10, y + 15, text=materia, font=("Arial", 10, "bold"),
                    anchor="w", fill="#2c3e50", tags=(f"card_{materia}", "card")
                )
                
                # Nombre de la materia (recortado si es muy largo para que no se salga)
                nombre_completo = nombres_map.get(materia, "")
                nombre_corto = nombre_completo[:18] + ".." if len(nombre_completo) > 18 else nombre_completo
                self.canvas.create_text(
                    x + 10, y + 38, text=nombre_corto, font=("Arial", 8),
                    anchor="w", fill="#7f8c8d", tags=(f"card_{materia}", "card")
                )

        # 2. PASO: Dibujar las Flechas de Prerrequisitos (Relaciones Dirigidas)
        # Cada materia prerrequisito tiene su propio color para distinguir las flechas
        COLORES_PALETA = [
            "#e74c3c", "#2980b9", "#27ae60", "#f39c12", "#8e44ad",
            "#1abc9c", "#d35400", "#2c3e50", "#c0392b", "#16a085",
            "#e67e22", "#3498db"
        ]
        color_por_origen = {}
        idx_color = 0
        for u in adyacencia_grafo:
            if u in coordenadas_nodos:
                color_por_origen[u] = COLORES_PALETA[idx_color % len(COLORES_PALETA)]
                idx_color += 1

        for u, vecinos in adyacencia_grafo.items():
            if u not in coordenadas_nodos:
                continue
            color = color_por_origen.get(u, "#e74c3c")
            origen = coordenadas_nodos[u]
            for v in vecinos:
                if v not in coordenadas_nodos:
                    continue
                destino = coordenadas_nodos[v]

                # Misma columna → flecha vertical recta (borde inferior → superior)
                if origen["izq"][0] == destino["izq"][0]:
                    x1, y1 = origen["bot"]
                    x2, y2 = destino["top"]
                    points = [x1, y1, x2, y2]
                    label_x = x1 + 8
                    label_y = (y1 + y2) / 2
                    offset_y = 0
                else:
                    x1, y1 = origen["der"]
                    x2, y2 = destino["izq"]
                    spread = ((y1 * 13 + y2 * 7) % 51) - 25
                    mid_x = (x1 + x2) / 2 + spread
                    points = [x1, y1, mid_x, y1, mid_x, y2, x2, y2]

                linea_id = self.canvas.create_line(
                    *points,
                    fill=color, width=2, arrow=tk.LAST, arrowshape=(8, 10, 5)
                )
                self.flechas.append((linea_id, u, v))

        self.materia_seleccionada = None
        # Configurar las dimensiones del área de scroll dinámicamente según el tamaño de la malla
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def mostrar_error_ciclo(self):
        messagebox.showerror("Error de Consistencia", "¡Ciclo Detectado! Tu malla tiene un bucle cerrado de prerrequisitos. Es imposible ordenarla de forma coherente.")

    def mostrar_error_general(self, mensaje: str):
        messagebox.showerror("Error Operativo", mensaje)

    def mostrar_dialogo_agregar_materia(self, codigos_existentes=None):
        if codigos_existentes is None:
            codigos_existentes = set()
        dialogo = AgregarMateriaDialog(self, codigos_existentes)
        return dialogo.resultado

    def mostrar_dialogo_definir_prerrequisitos(self, materias, relaciones):
        dialogo = DefinirPrerrequisitosDialog(self, materias, relaciones)
        return dialogo.resultado

    def _on_canvas_click(self, event):
        cx = self.canvas.canvasx(event.x)
        cy = self.canvas.canvasy(event.y)
        items = self.canvas.find_overlapping(cx - 1, cy - 1, cx + 1, cy + 1)
        materia = None
        for item in reversed(items):
            for tag in self.canvas.gettags(item):
                if tag.startswith("card_"):
                    materia = tag[5:]
                    break
            if materia:
                break
        if materia:
            self._toggle_materia(materia)
        else:
            self._restore_arrows()

    def _toggle_materia(self, materia):
        if self.materia_seleccionada == materia:
            self._restore_arrows()
            return
        if self.materia_seleccionada:
            self.canvas.itemconfigure(
                f"card_{self.materia_seleccionada}", outline="#3498db", width=2
            )
        for lid, u, v in self.flechas:
            self.canvas.itemconfigure(lid, state="hidden")
        self.materia_seleccionada = materia
        for lid, u, v in self.flechas:
            if u == materia or v == materia:
                self.canvas.itemconfigure(lid, state="normal")
        self.canvas.itemconfigure(f"card_{materia}", outline="#e67e22", width=3)

    def _restore_arrows(self):
        if not self.materia_seleccionada:
            return
        self.canvas.itemconfigure(
            f"card_{self.materia_seleccionada}", outline="#3498db", width=2
        )
        for lid, u, v in self.flechas:
            self.canvas.itemconfigure(lid, state="normal")
        self.materia_seleccionada = None


class AgregarMateriaDialog(tk.Toplevel):
    def __init__(self, parent, codigos_existentes=None):
        super().__init__(parent)
        self.codigos_existentes = codigos_existentes if codigos_existentes else set()
        self.title("Agregar Nueva Materia")
        self.geometry("400x250")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.resultado = None
        self._crear_formulario()
        self.wait_window()

    def _crear_formulario(self):
        frame = tk.Frame(self, bg="#f4f6f9", padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(frame, text="Código:", font=("Arial", 10), bg="#f4f6f9").grid(row=0, column=0, sticky="w", pady=5)
        self.entry_codigo = tk.Entry(frame, font=("Arial", 10), width=30)
        self.entry_codigo.grid(row=0, column=1, pady=5, padx=10)

        tk.Label(frame, text="Nombre:", font=("Arial", 10), bg="#f4f6f9").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_nombre = tk.Entry(frame, font=("Arial", 10), width=30)
        self.entry_nombre.grid(row=1, column=1, pady=5, padx=10)

        tk.Label(frame, text="Semestre:", font=("Arial", 10), bg="#f4f6f9").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_semestre = tk.Entry(frame, font=("Arial", 10), width=10)
        self.entry_semestre.grid(row=2, column=1, sticky="w", pady=5, padx=10)

        tk.Label(frame, text="Créditos:", font=("Arial", 10), bg="#f4f6f9").grid(row=3, column=0, sticky="w", pady=5)
        self.entry_creditos = tk.Entry(frame, font=("Arial", 10), width=10)
        self.entry_creditos.grid(row=3, column=1, sticky="w", pady=5, padx=10)

        btn_frame = tk.Frame(frame, bg="#f4f6f9")
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)

        tk.Button(
            btn_frame, text="Guardar", font=("Arial", 10, "bold"),
            bg="#2ecc71", fg="white", relief="flat", padx=20, pady=5, cursor="hand2",
            command=self._guardar
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame, text="Cancelar", font=("Arial", 10),
            bg="#e74c3c", fg="white", relief="flat", padx=15, pady=5, cursor="hand2",
            command=self.destroy
        ).pack(side=tk.LEFT, padx=5)

        self.entry_codigo.focus_set()

    def _guardar(self):
        codigo = self.entry_codigo.get().strip().upper()
        nombre = self.entry_nombre.get().strip()
        semestre = self.entry_semestre.get().strip()
        creditos = self.entry_creditos.get().strip()

        if not codigo:
            messagebox.showwarning("Validación", "El código de la materia es obligatorio.", parent=self)
            return
        if codigo in self.codigos_existentes:
            messagebox.showwarning("Validación", f"El código '{codigo}' ya existe en el catálogo.", parent=self)
            return
        if not nombre:
            messagebox.showwarning("Validación", "El nombre de la materia es obligatorio.", parent=self)
            return
        if not semestre or not semestre.isdigit():
            messagebox.showwarning("Validación", "El semestre debe ser un número entero.", parent=self)
            return
        if not creditos or not creditos.isdigit():
            messagebox.showwarning("Validación", "Los créditos deben ser un número entero.", parent=self)
            return

        self.resultado = {
            'codigo': codigo,
            'nombre': nombre,
            'semestre': semestre,
            'creditos': creditos
        }
        self.destroy()


class DefinirPrerrequisitosDialog(tk.Toplevel):
    def __init__(self, parent, materias, relaciones):
        super().__init__(parent)
        self.materias = sorted(materias)
        self.relaciones = list(relaciones)
        self.title("Definir Prerrequisitos")
        self.geometry("520x460")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.resultado = None
        self._crear_formulario()
        self._actualizar_listbox()
        self.wait_window()

    def _crear_formulario(self):
        frame = tk.Frame(self, bg="#f4f6f9", padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(frame, text="Materia (la que requiere prerrequisito):", font=("Arial", 9), bg="#f4f6f9").grid(row=0, column=0, columnspan=2, sticky="w")
        self.combo_materia = ttk.Combobox(frame, values=self.materias, state="readonly", width=30, font=("Arial", 10))
        self.combo_materia.grid(row=1, column=0, pady=5, sticky="w")
        if self.materias:
            self.combo_materia.set(self.materias[0])

        tk.Label(frame, text="Prerrequisito (debe cursarse antes):", font=("Arial", 9), bg="#f4f6f9").grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))
        self.combo_prerrequisito = ttk.Combobox(frame, values=self.materias, state="readonly", width=30, font=("Arial", 10))
        self.combo_prerrequisito.grid(row=3, column=0, pady=5, sticky="w")

        self.btn_agregar = tk.Button(
            frame, text="➕ Agregar Relación", font=("Arial", 9, "bold"),
            bg="#2ecc71", fg="white", relief="flat", padx=10, pady=3, cursor="hand2",
            command=self._agregar_relacion
        )
        self.btn_agregar.grid(row=3, column=1, padx=(10, 0), pady=5)

        ttk.Separator(frame, orient='horizontal').grid(row=4, column=0, columnspan=2, sticky="ew", pady=15)

        tk.Label(frame, text="Relaciones actuales (Materia ← Prerrequisito):", font=("Arial", 9, "bold"), bg="#f4f6f9").grid(row=5, column=0, columnspan=2, sticky="w")

        listbox_frame = tk.Frame(frame)
        listbox_frame.grid(row=6, column=0, columnspan=2, sticky="ew", pady=5)

        self.listbox = tk.Listbox(listbox_frame, height=8, font=("Arial", 10), selectmode=tk.SINGLE)
        scrollbar = tk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.btn_quitar = tk.Button(
            frame, text="➖ Quitar Seleccionado", font=("Arial", 9, "bold"),
            bg="#e74c3c", fg="white", relief="flat", padx=10, pady=3, cursor="hand2",
            command=self._quitar_relacion
        )
        self.btn_quitar.grid(row=7, column=0, columnspan=2, sticky="w", pady=5)

        ttk.Separator(frame, orient='horizontal').grid(row=8, column=0, columnspan=2, sticky="ew", pady=10)

        btn_frame = tk.Frame(frame, bg="#f4f6f9")
        btn_frame.grid(row=9, column=0, columnspan=2, pady=10)

        tk.Button(
            btn_frame, text="💾 Guardar Cambios", font=("Arial", 10, "bold"),
            bg="#2ecc71", fg="white", relief="flat", padx=20, pady=5, cursor="hand2",
            command=self._guardar
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame, text="Cancelar", font=("Arial", 10),
            bg="#e74c3c", fg="white", relief="flat", padx=15, pady=5, cursor="hand2",
            command=self.destroy
        ).pack(side=tk.LEFT, padx=5)

    def _agregar_relacion(self):
        materia = self.combo_materia.get()
        prerrequisito = self.combo_prerrequisito.get()

        if not materia or not prerrequisito:
            messagebox.showwarning("Validación", "Seleccione una materia y un prerrequisito.", parent=self)
            return
        if materia == prerrequisito:
            messagebox.showwarning("Validación", "Una materia no puede ser prerrequisito de sí misma.", parent=self)
            return
        if (materia, prerrequisito) in self.relaciones:
            messagebox.showinfo("Información", "Esta relación ya existe.", parent=self)
            return

        self.relaciones.append((materia, prerrequisito))
        self._actualizar_listbox()

    def _quitar_relacion(self):
        seleccion = self.listbox.curselection()
        if not seleccion:
            messagebox.showwarning("Validación", "Seleccione una relación de la lista para quitarla.", parent=self)
            return
        indice = seleccion[0]
        del self.relaciones[indice]
        self._actualizar_listbox()

    def _actualizar_listbox(self):
        self.listbox.delete(0, tk.END)
        for materia, prerrequisito in sorted(self.relaciones):
            self.listbox.insert(tk.END, f"{materia}  ←  {prerrequisito}")

    def _guardar(self):
        self.resultado = self.relaciones
        self.destroy()