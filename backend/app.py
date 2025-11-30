
from flask import Flask, request, jsonify
from flask_cors import CORS
from graphdb_client import query_sparql
from nlp.intent_classifier import natural_language_to_sparql
from learning_path_generator import generate_learning_path, get_learning_statistics

app = Flask(__name__)
CORS(app)

@app.route("/api/concepts/by-topic", methods=["GET"])
def get_concepts_by_topic():
    tema_iri = request.args.get("tema_iri")
    if not tema_iri:
        return jsonify({"error": "tema_iri es requerido"}), 400

    sparql = f"""PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?concepto ?nombre ?descripcion WHERE {{
      ?concepto rdf:type :Concepto ;
                :perteneceATema <{tema_iri}> ;
                :tieneNombre ?nombre ;
                :tieneDescripcion ?descripcion .
    }}
    ORDER BY ?nombre
    """
    results = query_sparql(sparql)
    return jsonify(results)

@app.route("/api/routes/learning", methods=["GET"])
def get_learning_route():
    """
    Genera una ruta de aprendizaje personalizada
    Parámetros opcionales:
    - nivel: basico, intermedio, avanzado (default: intermedio)
    - tema: IRI del tema para filtrar
    - objetivo: IRI del concepto objetivo
    """
    nivel = request.args.get("nivel", "intermedio")
    tema_iri = request.args.get("tema", None)
    objetivo_iri = request.args.get("objetivo", None)
    
    try:
        # Generar ruta personalizada
        learning_path = generate_learning_path(nivel, tema_iri, objetivo_iri)
        
        # Calcular estadísticas
        stats = get_learning_statistics(learning_path)
        
        return jsonify({
            "ruta": learning_path,
            "estadisticas": stats,
            "parametros": {
                "nivel": nivel,
                "tema": tema_iri,
                "objetivo": objetivo_iri
            }
        })
    except Exception as e:
        return jsonify({"error": str(e), "ruta": [], "estadisticas": {}}), 503

@app.route("/api/concepts/all", methods=["GET"])
def get_all_concepts():
    """Devuelve todos los conceptos con sus relaciones para el grafo"""
    sparql = """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    SELECT ?concepto ?nombre ?descripcion WHERE {
      ?concepto rdf:type :Concepto ;
                :tieneNombre ?nombre ;
                :tieneDescripcion ?descripcion .
    }
    """
    try:
        results = query_sparql(sparql)
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e), "results": []}), 503

@app.route("/api/concepts/relations", methods=["GET"])
def get_concept_relations():
    """Devuelve las relaciones entre conceptos (prerrequisitos)"""
    sparql = """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    SELECT ?concepto ?prerequisito WHERE {
      ?concepto :requiere ?prerequisito .
    }
    """
    try:
        results = query_sparql(sparql)
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e), "results": []}), 503

@app.route("/api/resources/by-concept", methods=["GET"])
def get_resources_by_concept():
    concepto_iri = request.args.get("concepto_iri")
    if not concepto_iri:
        return jsonify({"error": "concepto_iri es requerido"}), 400

    sparql = f"""PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    SELECT ?recurso ?nombre ?tipo ?url WHERE {{
      ?recurso a :Recurso ;
               :cubreConcepto <{concepto_iri}> ;
               :tieneNombre ?nombre ;
               :tipoRecurso ?tipo ;
               :url ?url .
    }}
    """
    results = query_sparql(sparql)
    return jsonify(results)

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    question = data.get("question", "")
    if not question:
        return jsonify({"error": "question es requerido"}), 400

    # Convierte lenguaje natural a una consulta SPARQL
    sparql = natural_language_to_sparql(question)
    
    try:
        results = query_sparql(sparql)
        return jsonify({
            "question": question,
            "sparql": sparql,
            "results": results
        })
    except Exception as e:
        error_message = str(e)
        return jsonify({
            "error": error_message,
            "question": question,
            "sparql": sparql,
            "results": []
        }), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
