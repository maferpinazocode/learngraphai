
import os
import requests
from requests.exceptions import RequestException, HTTPError

# Usar learngraphai (el repositorio que existe en GraphDB)
GRAPHDB_ENDPOINT = os.getenv("GRAPHDB_ENDPOINT", "http://localhost:7200/repositories/learngraphai")

def query_sparql(query: str):
    """Ejecuta una consulta SPARQL contra GraphDB y devuelve resultados simples en JSON."""
    headers = {
        "Accept": "application/sparql-results+json"
    }
    
    try:
        response = requests.post(
            GRAPHDB_ENDPOINT,
            data={"query": query},
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        results = []
        for binding in data.get("results", {}).get("bindings", []):
            flat = {k: v.get("value") for k, v in binding.items()}
            results.append(flat)
        return results
    
    except HTTPError as e:
        error_msg = f"Error HTTP {e.response.status_code} desde GraphDB"
        if e.response.status_code == 500:
            error_msg += "\n⚠️  El repositorio 'learngraphai' puede no existir o estar mal configurado."
            error_msg += "\n   Ejecuta: python check_graphdb.py"
        print(f"❌ {error_msg}")
        print(f"   Query: {query[:100]}...")
        raise Exception(error_msg)
    
    except RequestException as e:
        error_msg = f"No se pudo conectar a GraphDB en {GRAPHDB_ENDPOINT}"
        print(f"❌ {error_msg}: {e}")
        raise Exception(error_msg)
