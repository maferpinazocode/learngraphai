
"""Módulo mejorado para convertir lenguaje natural en consultas SPARQL.

Clasifica la intención del usuario y extrae entidades (conceptos) de la pregunta
para generar consultas SPARQL contextuales más precisas.
"""

import re

def extract_concept_name(question: str) -> str | None:
    """Extrae el nombre de un concepto de la pregunta"""
    # Buscar conceptos conocidos
    q_lower = question.lower()
    
    # Buscar patrones como "de X", "sobre X", "del concepto X"
    patterns = [
        r'(?:de|sobre|del concepto|del tema)\s+([A-ZÁÉÍÓÚa-záéíóú]+)',
        r'(?:Derivadas|Límites|Integrales)',  # Conceptos específicos
    ]
    
    for pattern in patterns:
        match = re.search(pattern, question, re.IGNORECASE)
        if match:
            return match.group(1) if match.lastindex else match.group(0)
    
    return None

def natural_language_to_sparql(question: str) -> str:
    """Convierte pregunta en lenguaje natural a consulta SPARQL"""
    q = question.lower()
    concept = extract_concept_name(question)
    
    # 1. PREGUNTAS SOBRE PRERREQUISITOS
    if any(palabra in q for palabra in ["prerrequisito", "necesito antes", "aprender antes", "previo"]):
        if concept:
            return f"""PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
            SELECT ?prerequisito ?nombre ?descripcion WHERE {{
              ?concepto :tieneNombre "{concept}"@es ;
                        :requiere ?prerequisito .
              ?prerequisito :tieneNombre ?nombre ;
                           :tieneDescripcion ?descripcion .
            }}
            """
        else:
            return """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
            SELECT ?concepto ?prerequisito ?nombreConcepto ?nombrePrereq WHERE {
              ?concepto :tieneNombre ?nombreConcepto ;
                        :requiere ?prerequisito .
              ?prerequisito :tieneNombre ?nombrePrereq .
            }
            """
    
    # 2. PREGUNTAS SOBRE RECURSOS
    if any(palabra in q for palabra in ["recurso", "video", "material", "tutorial", "artículo", "libro"]):
        if concept:
            return f"""PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
            SELECT ?recurso ?nombre ?tipo ?url ?duracion WHERE {{
              ?concepto :tieneNombre "{concept}"@es ;
                        :tieneRecurso ?recurso .
              ?recurso :tieneNombre ?nombre ;
                      :url ?url .
              OPTIONAL {{ ?recurso :tipoRecurso ?tipo }}
              OPTIONAL {{ ?recurso :duracionMinutos ?duracion }}
            }}
            """
        else:
            return """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
            SELECT ?recurso ?nombre ?tipo ?url ?concepto ?nombreConcepto WHERE {
              ?recurso a :Recurso ;
                       :tieneNombre ?nombre .
              OPTIONAL { ?recurso :tipoRecurso ?tipo }
              OPTIONAL { ?recurso :url ?url }
              OPTIONAL { 
                ?recurso :cubreConcepto ?concepto .
                ?concepto :tieneNombre ?nombreConcepto
              }
            }
            LIMIT 10
            """
    
    # 3. PREGUNTAS SOBRE TEMAS
    if any(palabra in q for palabra in ["tema", "temas", "materias", "áreas"]):
        return """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
        SELECT ?tema ?nombre ?descripcion (COUNT(?concepto) as ?numConceptos) WHERE {
          ?tema a :Tema ;
                :tieneNombre ?nombre .
          OPTIONAL { ?tema :tieneDescripcion ?descripcion }
          OPTIONAL { ?concepto :perteneceATema ?tema }
        }
        GROUP BY ?tema ?nombre ?descripcion
        """
    
    # 4. CONCEPTOS DE UN TEMA ESPECÍFICO
    if any(palabra in q for palabra in ["conceptos del", "temas del", "contenido de"]):
        if concept:
            return f"""PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
            SELECT ?concepto ?nombre ?descripcion ?nivel WHERE {{
              ?tema :tieneNombre "{concept}"@es ;
                    :tieneConcepto ?concepto .
              ?concepto :tieneNombre ?nombre ;
                       :tieneDescripcion ?descripcion .
              OPTIONAL {{ ?concepto :nivelDificultad ?nivel }}
            }}
            """
    
    # 5. DESCRIPCIÓN DE UN CONCEPTO ESPECÍFICO
    if any(palabra in q for palabra in ["descripción", "qué es", "explica", "define"]) and concept:
        return f"""PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
        SELECT ?concepto ?nombre ?descripcion ?nivel ?duracion ?tema ?nombreTema WHERE {{
          ?concepto :tieneNombre "{concept}"@es ;
                   :tieneNombre ?nombre ;
                   :tieneDescripcion ?descripcion .
          OPTIONAL {{ ?concepto :nivelDificultad ?nivel }}
          OPTIONAL {{ ?concepto :duracionEstimada ?duracion }}
          OPTIONAL {{ 
            ?concepto :perteneceATema ?tema .
            ?tema :tieneNombre ?nombreTema
          }}
        }}
        """
    
    # 6. RELACIONES ENTRE CONCEPTOS
    if any(palabra in q for palabra in ["relacionado", "conexión", "vinculado", "similar"]):
        return """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
        SELECT ?concepto1 ?nombre1 ?concepto2 ?nombre2 WHERE {
          ?concepto1 :relacionadoCon ?concepto2 ;
                    :tieneNombre ?nombre1 .
          ?concepto2 :tieneNombre ?nombre2 .
        }
        """
    
    # 7. EJERCICIOS
    if any(palabra in q for palabra in ["ejercicio", "práctica", "actividad", "tarea"]):
        if concept:
            return f"""PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
            SELECT ?ejercicio ?nombre ?descripcion ?puntaje ?tiempo WHERE {{
              ?concepto :tieneNombre "{concept}"@es ;
                       :tieneEjercicio ?ejercicio .
              ?ejercicio :tieneNombre ?nombre .
              OPTIONAL {{ ?ejercicio :tieneDescripcion ?descripcion }}
              OPTIONAL {{ ?ejercicio :puntajeMaximo ?puntaje }}
              OPTIONAL {{ ?ejercicio :tiempoLimite ?tiempo }}
            }}
            """
        else:
            return """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
            SELECT ?ejercicio ?nombre ?tipo WHERE {
              ?ejercicio a :Ejercicio ;
                        :tieneNombre ?nombre .
              OPTIONAL { ?ejercicio a ?tipo . FILTER(?tipo != :Ejercicio) }
            }
            LIMIT 10
            """
    
    # 8. NIVELES DE DIFICULTAD
    if any(palabra in q for palabra in ["nivel", "dificultad", "básico", "intermedio", "avanzado"]):
        return """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
        SELECT ?concepto ?nombre ?nivel WHERE {
          ?concepto a :Concepto ;
                   :tieneNombre ?nombre ;
                   :nivelDificultad ?nivel .
        }
        ORDER BY ?nivel ?nombre
        """
    
    # 9. EJEMPLO POR DEFECTO: LISTAR CONCEPTOS
    return """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    SELECT ?concepto ?nombre ?descripcion WHERE {
      ?concepto rdf:type :Concepto ;
                :tieneNombre ?nombre ;
                :tieneDescripcion ?descripcion .
    }
    LIMIT 20
    """
