"""
Script para agregar niveles de dificultad a conceptos que no lo tienen
"""
from graphdb_client import query_sparql
import requests

GRAPHDB_UPDATE_ENDPOINT = "http://localhost:7200/repositories/learngraphai/statements"

def add_nivel_to_concept(concepto_iri, nivel):
    """Agrega propiedad nivelDificultad a un concepto"""
    sparql_update = f"""
    PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    
    INSERT DATA {{
        <{concepto_iri}> :nivelDificultad "{nivel}" .
    }}
    """
    
    response = requests.post(
        GRAPHDB_UPDATE_ENDPOINT,
        data={"update": sparql_update},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    if response.status_code in [200, 204]:
        print(f"✅ Nivel '{nivel}' agregado a: {concepto_iri}")
    else:
        print(f"❌ Error {response.status_code}: {response.text}")

if __name__ == "__main__":
    print("🔧 AGREGANDO NIVELES A CONCEPTOS SIN NIVEL")
    print("=" * 60)
    
    # Derivadas -> basico (es un concepto fundamental)
    add_nivel_to_concept(
        "http://www.educacion.org/ontologia/learngraphai#Derivadas",
        "basico"
    )
    
    # Límites -> basico (es prerrequisito de muchos)
    add_nivel_to_concept(
        "http://www.educacion.org/ontologia/learngraphai#Limites",
        "basico"
    )
    
    print("\n" + "=" * 60)
    print("✅ ACTUALIZACIÓN COMPLETADA")
    
    # Verificar
    print("\n🔍 VERIFICANDO NIVELES ACTUALIZADOS:")
    sparql = """PREFIX : <http://www.educacion.org/ontologia/learngraphai#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    SELECT ?nombre ?nivel WHERE {
      ?concepto rdf:type :Concepto ;
                :tieneNombre ?nombre ;
                :nivelDificultad ?nivel .
    }
    ORDER BY ?nivel ?nombre
    """
    
    results = query_sparql(sparql)
    for r in results:
        print(f"  {r['nombre']:25} -> {r['nivel']}")
