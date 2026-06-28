# modelo.py
# ======================================================================
# CODIGO ORIGINAL DEL DOCENTE (INTACTO)
# ======================================================================

from collections import deque

class Grafo:
    def __init__(self, dirigido: bool = False):
        self._adyacencia = {}   # {vertice: [vecinos]}
        self.dirigido = dirigido
    
    def agregar_vertice(self, v) -> None:
        if v not in self._adyacencia:
            self._adyacencia[v] = []
    
    def agregar_arista(self, u, v) -> None:
        self.agregar_vertice(u)
        self.agregar_vertice(v)
        if v not in self._adyacencia[u]:
            self._adyacencia[u].append(v)
        if not self.dirigido and u not in self._adyacencia[v]:
            self._adyacencia[v].append(u)
    
    def eliminar_arista(self, u, v) -> bool:
        if u not in self._adyacencia or v not in self._adyacencia[u]:
            return False
        self._adyacencia[u].remove(v)
        if not self.dirigido:
            self._adyacencia[v].remove(u)
        return True
    
    def existe_arista(self, u, v) -> bool:
        return u in self._adyacencia and v in self._adyacencia[u]
    
    def vecinos(self, v) -> list:
        return self._adyacencia.get(v, [])
    
    def grado(self, v) -> int:
        return len(self._adyacencia.get(v, []))
    
    def vertices(self) -> list:
        return list(self._adyacencia.keys())
    
    def num_vertices(self) -> int:
        return len(self._adyacencia)
    
    def num_aristas(self) -> int:
        total = sum(len(v) for v in self._adyacencia.values())
        return total if self.dirigido else total // 2
    
    def bfs(self, inicio) -> list:
        if inicio not in self._adyacencia:
            return []
        visitados = set()
        orden_visita = []
        cola = deque([inicio])
        visitados.add(inicio)
        while cola:
            vertice = cola.popleft()
            orden_visita.append(vertice)
            for vecino in sorted(self._adyacencia[vertice]):
                if vecino not in visitados:
                    visitados.add(vecino)
                    cola.append(vecino)
        return orden_visita
    
    def camino_mas_corto(self, inicio, fin) -> list | None:
        if inicio not in self._adyacencia or fin not in self._adyacencia:
            return None
        if inicio == fin:
            return [inicio]
        visitados = {inicio: None}
        cola = deque([inicio])
        while cola:
            actual = cola.popleft()
            for vecino in self._adyacencia[actual]:
                if vecino not in visitados:
                    visitados[vecino] = actual
                    if vecino == fin:
                        return self._reconstruir_camino(visitados, inicio, fin)
                    cola.append(vecino)
        return None
    
    def _reconstruir_camino(self, predecesores: dict, inicio, fin) -> list:
        camino = []
        actual = fin
        while actual is not None:
            camino.append(actual)
            actual = predecesores[actual]
        return list(reversed(camino))
    
    def dfs(self, inicio) -> list:
        if inicio not in self._adyacencia:
            return []
        visitados = set()
        orden_visita = []
        self._dfs_rec(inicio, visitados, orden_visita)
        return orden_visita
    
    def _dfs_rec(self, v, visitados: set, orden: list) -> None:
        visitados.add(v)
        orden.append(v)
        for vecino in sorted(self._adyacencia[v]):
            if vecino not in visitados:
                self._dfs_rec(vecino, visitados, orden)
    
    def tiene_ciclo(self) -> bool:
        COLOR_BLANCO, COLOR_GRIS, COLOR_NEGRO = 0, 1, 2
        color = {v: COLOR_BLANCO for v in self._adyacencia}
        def dfs_ciclo(v) -> bool:
            color[v] = COLOR_GRIS
            for vecino in self._adyacencia[v]:
                if color[vecino] == COLOR_GRIS:
                    return True
                if color[vecino] == COLOR_BLANCO and dfs_ciclo(vecino):
                    return True
            color[v] = COLOR_NEGRO
            return False
        for v in self._adyacencia:
            if color[v] == COLOR_BLANCO:
                if dfs_ciclo(v):
                    return True
        return False
    
    def orden_topologico(self) -> list | None:
        if not self.dirigido:
            return None
        if self.tiene_ciclo():
            return None
        visitados = set()
        pila = []
        def dfs_topologico(v):
            visitados.add(v)
            for vecino in self._adyacencia[v]:
                if vecino not in visitados:
                    dfs_topologico(vecino)
            pila.append(v)
        for v in self._adyacencia:
            if v not in visitados:
                dfs_topologico(v)
        return list(reversed(pila))

    def __str__(self) -> str:
        tipo = "Dirigido" if self.dirigido else "No Dirigido"
        lineas = [f"Grafo {tipo} ({self.num_vertices()} vértices, {self.num_aristas()} aristas):"]
        for v in sorted(self._adyacencia, key=str):
            vecinos = sorted(self._adyacencia[v], key=str)
            flecha = "→" if self.dirigido else "—"
            lineas.append(f"  {v} {flecha} {vecinos}")
        return "\n".join(lineas)

# ======================================================================
# SECCIÓN ADICIONAL: FUNCIONES DE EXTENSIÓN PARA EL PROYECTO FINAL (MVC)
# ======================================================================

import csv

DICCIONARIO_NOMBRES_MATERIAS = {}
DICCIONARIO_SEMESTRES_MATERIAS = {}

def cargar_datasets_en_grafo(grafo_objeto: Grafo, ruta_materias: str, ruta_prerrequisitos: str) -> None:
    grafo_objeto._adyacencia.clear()
    DICCIONARIO_NOMBRES_MATERIAS.clear()
    DICCIONARIO_SEMESTRES_MATERIAS.clear()
    grafo_objeto.dirigido = True

    try:
        with open(ruta_materias, mode='r', encoding='utf-8') as f:
            lector = csv.DictReader(f)
            for fila in lector:
                sigla = fila['codigo'].strip().upper()
                nombre = fila['nombre'].strip()
                if sigla and nombre:
                    grafo_objeto.agregar_vertice(sigla)
                    DICCIONARIO_NOMBRES_MATERIAS[sigla] = nombre
                    try:
                        DICCIONARIO_SEMESTRES_MATERIAS[sigla] = int(fila['semestre'])
                    except (ValueError, KeyError):
                        DICCIONARIO_SEMESTRES_MATERIAS[sigla] = 1

        with open(ruta_prerrequisitos, mode='r', encoding='utf-8') as f:
            lector = csv.DictReader(f)
            for fila in lector:
                materia_destino = fila['materia'].strip().upper()
                requisito_origen = fila['prerrequisito'].strip().upper()
                if requisito_origen and materia_destino:
                    if requisito_origen == materia_destino:
                        raise ValueError(f"Autociclo detectado en {materia_destino}")
                    grafo_objeto.agregar_vertice(requisito_origen)
                    grafo_objeto.agregar_vertice(materia_destino)
                    grafo_objeto.agregar_arista(requisito_origen, materia_destino)
    except Exception as e:
        raise IOError(f"Error al procesar archivos CSV: {str(e)}")

def agrupar_malla_por_semestres(grafo_objeto: Grafo) -> list | None:
    if grafo_objeto.num_vertices() == 0:
        return []
    orden_lineal = grafo_objeto.orden_topologico()
    if orden_lineal is None:
        return None

    semestres = {materia: 1 for materia in grafo_objeto.vertices()}
    for u in orden_lineal:
        for v in grafo_objeto.vecinos(u):
            if semestres[v] <= semestres[u]:
                semestres[v] = semestres[u] + 1

    total_semestres = max(semestres.values()) if semestres else 0
    plan_por_niveles = [[] for _ in range(total_semestres)]
    for materia, num_semestre in semestres.items():
        plan_por_niveles[num_semestre - 1].append(materia)
    return plan_por_niveles

def agrupar_por_semestres_fijos(grafo_objeto: Grafo) -> list | None:
    if grafo_objeto.num_vertices() == 0:
        return []
    if grafo_objeto.tiene_ciclo():
        return None
    if not DICCIONARIO_SEMESTRES_MATERIAS:
        return agrupar_malla_por_semestres(grafo_objeto)
    total = max(DICCIONARIO_SEMESTRES_MATERIAS.values())
    plan = [[] for _ in range(total)]
    for materia in grafo_objeto.vertices():
        sem = DICCIONARIO_SEMESTRES_MATERIAS.get(materia, 1)
        if 1 <= sem <= total:
            plan[sem - 1].append(materia)
        else:
            plan[0].append(materia)
    return plan

def guardar_materia_en_csv(ruta: str, codigo: str, nombre: str, semestre: str, creditos: str) -> None:
    with open(ruta, mode='a', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([codigo, nombre, semestre, creditos])

def guardar_prerrequisitos_en_csv(ruta: str, relaciones: list) -> None:
    with open(ruta, mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['materia', 'prerrequisito'])
        for materia, prerrequisito in relaciones:
            writer.writerow([materia, prerrequisito])

def obtener_codigos_existentes(ruta: str) -> set:
    with open(ruta, mode='r', encoding='utf-8') as f:
        return {fila['codigo'].strip().upper() for fila in csv.DictReader(f)}

DATOS_MATERIAS_ORIGINAL = """codigo,nombre,semestre,creditos
MAT110,Matematica I,1,5
INF110,Introduccion a la Programacion,1,4
MAT210,Matematica II,2,5
INF210,Programacion Orientada a Objetos,2,4
INF220,Estructuras de Datos I,2,4
MAT310,Matematica Discreta,3,4
INF310,Estructuras de Datos II,3,4
INF320,Algoritmos y Complejidad,3,4
INF330,Bases de Datos I,3,4
INF410,Sistemas Operativos,4,4
INF420,Bases de Datos II,4,4
INF430,Redes de Computadoras,4,4
INF510,Compiladores,5,4
INF520,Inteligencia Artificial,5,4
INF530,Ingenieria de Software,5,4"""

DATOS_PRERREQUISITOS_ORIGINAL = """materia,prerrequisito
MAT210,MAT110
INF210,INF110
INF220,INF210
INF310,INF220
INF310,MAT310
MAT310,MAT210
INF320,INF310
INF330,INF220
INF410,INF310
INF420,INF330
INF430,INF310
INF510,INF320
INF520,INF320
INF530,INF310
INF530,INF330"""

def restaurar_csvs_originales(ruta_materias: str, ruta_prerrequisitos: str) -> None:
    with open(ruta_materias, mode='w', encoding='utf-8', newline='') as f:
        f.write(DATOS_MATERIAS_ORIGINAL)
    with open(ruta_prerrequisitos, mode='w', encoding='utf-8', newline='') as f:
        f.write(DATOS_PRERREQUISITOS_ORIGINAL)