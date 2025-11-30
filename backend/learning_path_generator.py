"""
Generador de rutas de aprendizaje personalizadas
Utiliza algoritmo de ordenamiento topológico sobre el grafo de prerrequisitos
"""
from graphdb_client import query_sparql
from collections import defaultdict, deque


def get_all_concepts_with_metadata():
    """Obtiene todos los conceptos con su metadata (nivel, dificultad, tema)"""
    sparql = """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    SELECT ?concepto ?nombre ?descripcion ?nivel ?duracion ?tema WHERE {
      ?concepto rdf:type :Concepto ;
                :tieneNombre ?nombre .
      OPTIONAL { ?concepto :tieneDescripcion ?descripcion }
      OPTIONAL { ?concepto :nivelDificultad ?nivel }
      OPTIONAL { ?concepto :duracionEstimada ?duracion }
      OPTIONAL { ?concepto :perteneceATema ?tema }
    }
    """
    return query_sparql(sparql)


def get_all_prerequisites():
    """Obtiene todas las relaciones de prerrequisitos"""
    sparql = """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    SELECT ?concepto ?prerequisito WHERE {
      ?concepto :requiere ?prerequisito .
    }
    """
    return query_sparql(sparql)


def build_dependency_graph(concepts, prerequisites):
    """
    Construye un grafo de dependencias
    Returns: (graph, in_degree, concept_map)
    """
    # Mapear IRI a nombre para mejor legibilidad
    concept_map = {c['concepto']: c for c in concepts}
    
    # Crear grafo de adyacencia: concepto -> [prerrequisitos]
    graph = defaultdict(list)
    in_degree = defaultdict(int)
    
    # Inicializar todos los conceptos con grado 0
    for concept in concepts:
        iri = concept['concepto']
        in_degree[iri] = 0
    
    # Construir el grafo: si A requiere B, entonces B -> A (B debe ir antes que A)
    for prereq in prerequisites:
        concepto_iri = prereq['concepto']
        prerequisito_iri = prereq['prerequisito']
        
        if prerequisito_iri in concept_map and concepto_iri in concept_map:
            graph[prerequisito_iri].append(concepto_iri)
            in_degree[concepto_iri] += 1
    
    return graph, in_degree, concept_map


def topological_sort(graph, in_degree, concept_map):
    """
    Ordenamiento topológico usando Kahn's algorithm
    Retorna la lista ordenada de IRIs de conceptos
    """
    # Cola con nodos sin prerrequisitos
    queue = deque([iri for iri in in_degree if in_degree[iri] == 0])
    sorted_order = []
    
    while queue:
        # Tomar el siguiente concepto sin dependencias pendientes
        current = queue.popleft()
        sorted_order.append(current)
        
        # Reducir grado de entrada de los dependientes
        for dependent in graph[current]:
            in_degree[dependent] -= 1
            if in_degree[dependent] == 0:
                queue.append(dependent)
    
    # Si no pudimos ordenar todos, hay un ciclo (no debería pasar con datos correctos)
    if len(sorted_order) != len(concept_map):
        print(f"⚠️ Advertencia: Ciclo detectado. Ordenados: {len(sorted_order)}, Total: {len(concept_map)}")
    
    return sorted_order


def filter_by_level(concepts, concept_map, nivel):
    """Filtra conceptos por nivel de dificultad"""
    nivel_map = {
        'basico': ['basico'],
        'intermedio': ['basico', 'intermedio'],
        'avanzado': ['basico', 'intermedio', 'avanzado']
    }
    
    allowed_levels = nivel_map.get(nivel, ['basico', 'intermedio', 'avanzado'])
    
    filtered = []
    for iri in concepts:
        concept = concept_map[iri]
        concept_nivel = concept.get('nivel', '')
        
        # Si no tiene nivel, asignar 'basico' por defecto
        if not concept_nivel or concept_nivel == '':
            concept_nivel = 'basico'
        
        if concept_nivel in allowed_levels:
            filtered.append(iri)
    
    return filtered


def filter_by_theme(concepts, concept_map, tema_iri):
    """Filtra conceptos por tema"""
    if not tema_iri:
        return concepts
    
    filtered = []
    for iri in concepts:
        concept = concept_map[iri]
        if concept.get('tema') == tema_iri:
            filtered.append(iri)
    
    return filtered


def find_path_to_goal(sorted_concepts, concept_map, objetivo_iri, graph_reversed):
    """
    Encuentra la ruta mínima necesaria para llegar a un concepto objetivo
    Usa BFS hacia atrás desde el objetivo
    """
    if objetivo_iri not in concept_map:
        return sorted_concepts  # Si no existe el objetivo, devolver todo
    
    # BFS hacia atrás para encontrar todos los prerrequisitos necesarios
    visited = set()
    queue = deque([objetivo_iri])
    visited.add(objetivo_iri)
    
    # Construir grafo inverso (de concepto a sus prerrequisitos)
    while queue:
        current = queue.popleft()
        # Buscar todos los prerrequisitos del concepto actual
        for prereq_iri in graph_reversed.get(current, []):
            if prereq_iri not in visited:
                visited.add(prereq_iri)
                queue.append(prereq_iri)
    
    # Filtrar la ruta ordenada para incluir solo los conceptos necesarios
    path = [iri for iri in sorted_concepts if iri in visited]
    return path


def build_reverse_graph(prerequisites):
    """Construye grafo inverso: concepto -> [sus prerrequisitos]"""
    reverse = defaultdict(list)
    for prereq in prerequisites:
        concepto_iri = prereq['concepto']
        prerequisito_iri = prereq['prerequisito']
        reverse[concepto_iri].append(prerequisito_iri)
    return reverse


def generate_learning_path(nivel='intermedio', tema_iri=None, objetivo_iri=None):
    """
    Genera una ruta de aprendizaje personalizada
    
    Args:
        nivel: 'basico', 'intermedio', 'avanzado'
        tema_iri: IRI del tema para filtrar (opcional)
        objetivo_iri: IRI del concepto objetivo (opcional)
    
    Returns:
        Lista de conceptos ordenados con metadata completa
    """
    # 1. Obtener datos del grafo
    concepts = get_all_concepts_with_metadata()
    prerequisites = get_all_prerequisites()
    
    if not concepts:
        return []
    
    # 2. Construir grafo de dependencias
    graph, in_degree, concept_map = build_dependency_graph(concepts, prerequisites)
    
    # 3. Ordenamiento topológico (orden correcto de aprendizaje)
    sorted_concepts = topological_sort(graph, in_degree, concept_map)
    
    # 4. Filtrar por nivel de dificultad
    filtered_concepts = filter_by_level(sorted_concepts, concept_map, nivel)
    
    # 5. Filtrar por tema (opcional)
    if tema_iri:
        filtered_concepts = filter_by_theme(filtered_concepts, concept_map, tema_iri)
    
    # 6. Si hay objetivo, encontrar camino mínimo
    if objetivo_iri:
        reverse_graph = build_reverse_graph(prerequisites)
        filtered_concepts = find_path_to_goal(filtered_concepts, concept_map, objetivo_iri, reverse_graph)
    
    # 7. Construir resultado con metadata completa
    learning_path = []
    for i, iri in enumerate(filtered_concepts):
        concept = concept_map[iri]
        
        # Convertir duración a número
        duracion = concept.get('duracion', 0)
        try:
            duracion_horas = float(duracion) if duracion else 0
        except (ValueError, TypeError):
            duracion_horas = 0
        
        # Asignar nivel por defecto si no existe
        nivel_concepto = concept.get('nivel', '')
        if not nivel_concepto or nivel_concepto == '':
            nivel_concepto = 'basico'
        
        learning_path.append({
            'orden': i + 1,
            'concepto': iri,
            'nombre': concept.get('nombre', 'Sin nombre'),
            'descripcion': concept.get('descripcion', ''),
            'nivel': nivel_concepto,
            'duracion_horas': duracion_horas,
            'tema': concept.get('tema', '')
        })
    
    return learning_path


def get_learning_statistics(learning_path):
    """Calcula estadísticas de la ruta de aprendizaje"""
    if not learning_path:
        return {}
    
    total_concepts = len(learning_path)
    total_hours = sum(c.get('duracion_horas', 0) for c in learning_path)
    
    level_count = defaultdict(int)
    for concept in learning_path:
        level_count[concept.get('nivel', 'intermedio')] += 1
    
    return {
        'total_conceptos': total_concepts,
        'duracion_total_horas': total_hours,
        'distribucion_niveles': dict(level_count),
        'duracion_estimada_dias': round(total_hours / 2, 1)  # Asumiendo 2h/día
    }
