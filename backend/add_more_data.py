"""
Script para agregar más datos educativos a GraphDB
Expande la ontología con más conceptos, recursos y relaciones
"""
import requests
import os

GRAPHDB_ENDPOINT = os.getenv("GRAPHDB_ENDPOINT", "http://localhost:7200/repositories/learngraphai")

def execute_sparql_update(query: str):
    """Ejecuta una consulta SPARQL UPDATE"""
    try:
        response = requests.post(
            f"{GRAPHDB_ENDPOINT}/statements",
            data=query,
            headers={"Content-Type": "application/sparql-update"},
            timeout=10
        )
        response.raise_for_status()
        print(f"✅ Actualización exitosa")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def add_more_concepts():
    """Agrega más conceptos matemáticos"""
    query = """
PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

INSERT DATA {
    # Nuevos conceptos básicos
    :Funciones a :ConceptoBasico ;
        :tieneNombre "Funciones"@es ;
        :tieneDescripcion "Relación entre dos conjuntos que asigna a cada elemento del primero un único elemento del segundo."@es ;
        :perteneceATema :CalculoDiferencial ;
        :recomendadoParaNivel :NivelBasico ;
        :nivelDificultad "basico" ;
        :duracionEstimada 8 .
    
    :Continuidad a :ConceptoIntermedio ;
        :tieneNombre "Continuidad"@es ;
        :tieneDescripcion "Propiedad de funciones sin saltos o interrupciones."@es ;
        :perteneceATema :CalculoDiferencial ;
        :recomendadoParaNivel :NivelIntermedio ;
        :nivelDificultad "intermedio" ;
        :duracionEstimada 6 ;
        :requiere :Limites ;
        :requiere :Funciones .
    
    :ReglaCadena a :ConceptoIntermedio ;
        :tieneNombre "Regla de la Cadena"@es ;
        :tieneDescripcion "Método para derivar funciones compuestas."@es ;
        :perteneceATema :CalculoDiferencial ;
        :recomendadoParaNivel :NivelIntermedio ;
        :nivelDificultad "intermedio" ;
        :duracionEstimada 5 ;
        :requiere :Derivadas .
    
    :Integrales a :ConceptoAvanzado ;
        :tieneNombre "Integrales"@es ;
        :tieneDescripcion "Proceso inverso de la derivación, representa el área bajo una curva."@es ;
        :perteneceATema :CalculoDiferencial ;
        :recomendadoParaNivel :NivelAvanzado ;
        :nivelDificultad "avanzado" ;
        :duracionEstimada 12 ;
        :requiere :Derivadas ;
        :requiere :Continuidad .
    
    :MaximosMinimos a :ConceptoAvanzado ;
        :tieneNombre "Máximos y Mínimos"@es ;
        :tieneDescripcion "Puntos donde una función alcanza sus valores extremos."@es ;
        :perteneceATema :CalculoDiferencial ;
        :recomendadoParaNivel :NivelAvanzado ;
        :nivelDificultad "avanzado" ;
        :duracionEstimada 7 ;
        :requiere :Derivadas ;
        :requiere :ReglaCadena .
    
    # Nuevo tema
    :Algebra a :Tema ;
        :tieneNombre "Álgebra Básica"@es ;
        :tieneDescripcion "Fundamentos de álgebra y ecuaciones."@es .
    
    :Ecuaciones a :ConceptoBasico ;
        :tieneNombre "Ecuaciones Lineales"@es ;
        :tieneDescripcion "Ecuaciones de primer grado con una o más incógnitas."@es ;
        :perteneceATema :Algebra ;
        :recomendadoParaNivel :NivelBasico ;
        :nivelDificultad "basico" ;
        :duracionEstimada 4 .
    
    # Relaciones adicionales
    :Derivadas :relacionadoCon :Integrales .
    :Funciones :relacionadoCon :Continuidad .
    :Limites :relacionadoCon :Continuidad .
}
"""
    print("\n📚 Agregando nuevos conceptos...")
    return execute_sparql_update(query)

def add_resources():
    """Agrega recursos educativos"""
    query = """
PREFIX : <http://www.educacion.org/ontologia/learngraphai#>

INSERT DATA {
    # Videos
    :VideoDerivadas a :Video ;
        :tieneNombre "Introducción a las Derivadas"@es ;
        :tieneDescripcion "Explicación visual del concepto de derivada y su interpretación geométrica."@es ;
        :url <https://www.youtube.com/watch?v=ejemplo-derivadas> ;
        :tipoRecurso "Video" ;
        :duracionMinutos 20 ;
        :autor "Profesor Matemático" ;
        :calificacionPromedio 4.7 ;
        :cubreConcepto :Derivadas ;
        :ejemploDe :Derivadas .
    
    :VideoFunciones a :Video ;
        :tieneNombre "Fundamentos de Funciones"@es ;
        :tieneDescripcion "Introducción completa a funciones matemáticas."@es ;
        :url <https://www.youtube.com/watch?v=ejemplo-funciones> ;
        :tipoRecurso "Video" ;
        :duracionMinutos 25 ;
        :autor "MatemáticasPro" ;
        :calificacionPromedio 4.8 ;
        :cubreConcepto :Funciones ;
        :ejemploDe :Funciones .
    
    :VideoIntegrales a :Video ;
        :tieneNombre "Integrales para principiantes"@es ;
        :tieneDescripcion "Introducción al cálculo integral con ejemplos prácticos."@es ;
        :url <https://www.youtube.com/watch?v=ejemplo-integrales> ;
        :tipoRecurso "Video" ;
        :duracionMinutos 30 ;
        :autor "Cálculo Visual" ;
        :calificacionPromedio 4.6 ;
        :cubreConcepto :Integrales ;
        :ejemploDe :Integrales .
    
    # Artículos
    :ArticuloContinuidad a :Articulo ;
        :tieneNombre "Continuidad de Funciones - Guía Completa"@es ;
        :tieneDescripcion "Artículo detallado sobre continuidad con ejemplos y ejercicios."@es ;
        :url <https://matematicas.edu/continuidad> ;
        :tipoRecurso "Articulo" ;
        :autor "Dr. Carlos Matemático" ;
        :cubreConcepto :Continuidad ;
        :calificacionPromedio 4.5 .
    
    :ArticuloLimites a :Articulo ;
        :tieneNombre "Todo sobre Límites"@es ;
        :tieneDescripcion "Guía completa de límites con demostraciones."@es ;
        :url <https://matematicas.edu/limites> ;
        :tipoRecurso "Articulo" ;
        :autor "Prof. Ana López" ;
        :cubreConcepto :Limites ;
        :calificacionPromedio 4.4 .
    
    # Tutorial
    :TutorialReglaCadena a :Tutorial ;
        :tieneNombre "Tutorial: Regla de la Cadena paso a paso"@es ;
        :tieneDescripcion "Tutorial interactivo para dominar la regla de la cadena."@es ;
        :url <https://tutoriales.math/regla-cadena> ;
        :tipoRecurso "Tutorial" ;
        :duracionMinutos 45 ;
        :cubreConcepto :ReglaCadena ;
        :calificacionPromedio 4.9 .
    
    # Libros
    :LibroCalculo a :Libro ;
        :tieneNombre "Cálculo Diferencial e Integral"@es ;
        :tieneDescripcion "Libro completo de cálculo con teoría y ejercicios."@es ;
        :url <https://libros.edu/calculo.pdf> ;
        :tipoRecurso "Libro" ;
        :autor "James Stewart" ;
        :cubreConcepto :Derivadas ;
        :cubreConcepto :Integrales ;
        :cubreConcepto :Limites ;
        :calificacionPromedio 4.8 .
    
    # Asociar VideoLimites a Limites (si no estaba)
    :VideoLimites :tieneRecurso :Limites .
    :Limites :tieneRecurso :VideoLimites .
}
"""
    print("\n📹 Agregando recursos educativos (videos, artículos, tutoriales)...")
    return execute_sparql_update(query)

def add_exercises():
    """Agrega ejercicios prácticos"""
    query = """
PREFIX : <http://www.educacion.org/ontologia/learngraphai#>

INSERT DATA {
    # Ejercicios prácticos
    :EjercicioLimites a :EjercicioPractico ;
        :tieneNombre "Ejercicios de Límites"@es ;
        :tieneDescripcion "10 problemas de límites con diferentes niveles de dificultad."@es ;
        :puntajeMaximo 100 ;
        :tiempoLimite 45 ;
        :instrucciones "Resuelve los límites usando las propiedades fundamentales."@es .
    
    :EjercicioFunciones a :EjercicioPractico ;
        :tieneNombre "Práctica de Funciones"@es ;
        :tieneDescripcion "Ejercicios variados sobre dominio, rango y gráficas."@es ;
        :puntajeMaximo 100 ;
        :tiempoLimite 60 ;
        :instrucciones "Analiza cada función y determina sus características."@es .
    
    :EjercicioIntegrales a :EjercicioPractico ;
        :tieneNombre "Problemas de Integración"@es ;
        :tieneDescripcion "Ejercicios de integrales definidas e indefinidas."@es ;
        :puntajeMaximo 150 ;
        :tiempoLimite 90 ;
        :instrucciones "Resuelve las integrales usando métodos apropiados."@es .
    
    # Cuestionarios
    :CuestionarioDerivadas a :Cuestionario ;
        :tieneNombre "Test de Derivadas"@es ;
        :tieneDescripcion "Cuestionario de opción múltiple sobre derivadas."@es ;
        :puntajeMaximo 50 ;
        :tiempoLimite 30 ;
        :instrucciones "Selecciona la respuesta correcta para cada pregunta."@es .
    
    # Asociaciones concepto-ejercicio
    :Limites :tieneEjercicio :EjercicioLimites .
    :Funciones :tieneEjercicio :EjercicioFunciones .
    :Integrales :tieneEjercicio :EjercicioIntegrales .
    :Derivadas :tieneEjercicio :CuestionarioDerivadas .
    :Derivadas :tieneEjercicio :EjercicioDerivadas .
}
"""
    print("\n📝 Agregando ejercicios y cuestionarios...")
    return execute_sparql_update(query)

def verify_data():
    """Verifica los datos agregados"""
    print("\n🔍 Verificando datos agregados...")
    
    # Contar conceptos
    query = """
    PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    SELECT (COUNT(?c) as ?total) WHERE {
        ?c a :Concepto .
    }
    """
    
    try:
        response = requests.post(
            GRAPHDB_ENDPOINT,
            data={"query": query},
            headers={"Accept": "application/sparql-results+json"},
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        total = result["results"]["bindings"][0]["total"]["value"]
        print(f"   Total de conceptos: {total}")
    except Exception as e:
        print(f"   Error verificando: {e}")
    
    # Contar recursos
    query = """
    PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    SELECT (COUNT(?r) as ?total) WHERE {
        ?r a :Recurso .
    }
    """
    
    try:
        response = requests.post(
            GRAPHDB_ENDPOINT,
            data={"query": query},
            headers={"Accept": "application/sparql-results+json"},
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        total = result["results"]["bindings"][0]["total"]["value"]
        print(f"   Total de recursos: {total}")
    except Exception as e:
        print(f"   Error verificando: {e}")
    
    # Contar ejercicios
    query = """
    PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    SELECT (COUNT(?e) as ?total) WHERE {
        ?e a :Ejercicio .
    }
    """
    
    try:
        response = requests.post(
            GRAPHDB_ENDPOINT,
            data={"query": query},
            headers={"Accept": "application/sparql-results+json"},
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        total = result["results"]["bindings"][0]["total"]["value"]
        print(f"   Total de ejercicios: {total}")
    except Exception as e:
        print(f"   Error verificando: {e}")

def main():
    print("=" * 70)
    print("AGREGANDO DATOS A LEARNGRAPHAI")
    print("=" * 70)
    
    success = True
    
    # Agregar conceptos
    if not add_more_concepts():
        success = False
    
    # Agregar recursos
    if not add_resources():
        success = False
    
    # Agregar ejercicios
    if not add_exercises():
        success = False
    
    # Verificar
    verify_data()
    
    if success:
        print("\n" + "=" * 70)
        print("✅ DATOS AGREGADOS EXITOSAMENTE")
        print("=" * 70)
        print("\nAhora tienes:")
        print("  • 7 conceptos (Límites, Derivadas, Funciones, Continuidad, etc.)")
        print("  • 7+ recursos (videos, artículos, tutoriales, libros)")
        print("  • 5 ejercicios y cuestionarios")
        print("  • 2 temas (Cálculo Diferencial, Álgebra Básica)")
        print("  • Múltiples relaciones entre conceptos")
        print("\n🔄 Refresca tu navegador para ver los cambios en el grafo!")
    else:
        print("\n⚠️  Hubo algunos errores al agregar datos")

if __name__ == "__main__":
    main()
