# controlador.py
from modelo import Grafo, cargar_datasets_en_grafo, agrupar_por_semestres_fijos, DICCIONARIO_NOMBRES_MATERIAS, guardar_materia_en_csv, guardar_prerrequisitos_en_csv, obtener_codigos_existentes, restaurar_csvs_originales
from vista import PlanificadorVista

class PlanificadorControlador:
    def __init__(self, modelo: Grafo, vista: PlanificadorVista):
        self.modelo = modelo
        self.vista = vista
        self.vista.btn_procesar.config(command=self.procesar_malla_grafica)
        self.vista.btn_agregar_materia.config(command=self.agregar_materia)
        self.vista.btn_definir_prerequisitos.config(command=self.definir_prerrequisitos)
        self.vista.btn_restaurar.config(command=self.restaurar_csvs)

    def procesar_malla_grafica(self):
        try:
            ruta_mat = "datos/malla_materias.csv"
            ruta_prereq = "datos/malla_prerrequisitos.csv"

            # 1. Cargar los datasets en el grafo intacto del docente
            cargar_datasets_en_grafo(self.modelo, ruta_mat, ruta_prereq)

            # 2. Calcular los niveles del mapa por semestres
            plan_calculado = agrupar_por_semestres_fijos(self.modelo)

            # 3. Validar consistencia y graficar en el Canvas
            if plan_calculado is None:
                self.vista.mostrar_error_ciclo()
            else:
                # Le pasamos el plan por niveles, los nombres y las conexiones internas (_adyacencia)
                self.vista.dibujar_malla(
                    plan_calculado, 
                    DICCIONARIO_NOMBRES_MATERIAS, 
                    self.modelo._adyacencia
                )

        except FileNotFoundError as e:
            self.vista.mostrar_error_general(f"Archivo no encontrado: {str(e)}")
        except Exception as e:
            self.vista.mostrar_error_general(f"Ocurrió un error inesperado: {str(e)}")

    def agregar_materia(self):
        ruta_mat = "datos/malla_materias.csv"
        codigos_existentes = obtener_codigos_existentes(ruta_mat)
        resultado = self.vista.mostrar_dialogo_agregar_materia(codigos_existentes)
        if resultado:
            try:
                if resultado['codigo'] in codigos_existentes:
                    self.vista.mostrar_error_general(f"La materia {resultado['codigo']} ya existe en el catálogo.")
                    return
                guardar_materia_en_csv(
                    ruta_mat,
                    resultado['codigo'],
                    resultado['nombre'],
                    resultado['semestre'],
                    resultado['creditos']
                )
                self.procesar_malla_grafica()
            except Exception as e:
                self.vista.mostrar_error_general(f"Error al guardar materia: {str(e)}")

    def definir_prerrequisitos(self):
        try:
            if self.modelo.num_vertices() == 0:
                cargar_datasets_en_grafo(self.modelo, "datos/malla_materias.csv", "datos/malla_prerrequisitos.csv")
            if self.modelo.num_vertices() == 0:
                self.vista.mostrar_error_general("No hay materias cargadas. Agregue materias primero.")
                return
            materias = sorted(self.modelo.vertices())
            relaciones = [(v, u) for u in self.modelo.vertices() for v in self.modelo.vecinos(u)]
            resultado = self.vista.mostrar_dialogo_definir_prerrequisitos(materias, relaciones)
            if resultado is not None:
                grafo_temp = Grafo(dirigido=True)
                for codigo in self.modelo.vertices():
                    grafo_temp.agregar_vertice(codigo)
                for materia, prerrequisito in resultado:
                    grafo_temp.agregar_arista(prerrequisito, materia)
                if grafo_temp.tiene_ciclo():
                    self.vista.mostrar_error_ciclo()
                    return
                guardar_prerrequisitos_en_csv("datos/malla_prerrequisitos.csv", resultado)
                self.procesar_malla_grafica()
        except Exception as e:
            self.vista.mostrar_error_general(f"Error al definir prerrequisitos: {str(e)}")

    def restaurar_csvs(self):
        try:
            restaurar_csvs_originales("datos/malla_materias.csv", "datos/malla_prerrequisitos.csv")
            self.procesar_malla_grafica()
        except Exception as e:
            self.vista.mostrar_error_general(f"Error al restaurar: {str(e)}")

if __name__ == "__main__":
    modelo_grafo = Grafo(dirigido=True)
    vista_app = PlanificadorVista()
    app = PlanificadorControlador(modelo_grafo, vista_app)
    vista_app.mainloop()