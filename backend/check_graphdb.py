"""
Script para verificar el estado de GraphDB y el repositorio
"""
import requests
import os

GRAPHDB_ENDPOINT = os.getenv("GRAPHDB_ENDPOINT", "http://localhost:7200/repositories/learngraphai")
GRAPHDB_BASE = "http://localhost:7200"

def check_graphdb_server():
    """Verifica si GraphDB está corriendo"""
    try:
        response = requests.get(f"{GRAPHDB_BASE}/rest/repositories", timeout=5)
        print(f"✅ GraphDB está corriendo en {GRAPHDB_BASE}")
        print(f"   Status: {response.status_code}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ GraphDB no está accesible: {e}")
        return False

def list_repositories():
    """Lista todos los repositorios disponibles"""
    try:
        response = requests.get(f"{GRAPHDB_BASE}/rest/repositories", timeout=5)
        if response.status_code == 200:
            repos = response.json()
            print(f"\n📚 Repositorios disponibles ({len(repos)}):")
            for repo in repos:
                print(f"   - {repo.get('id', 'Unknown')} ({repo.get('title', 'No title')})")
            return repos
        else:
            print(f"❌ Error listando repositorios: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def check_repository(repo_name="learngraphai"):
    """Verifica si el repositorio específico existe"""
    try:
        response = requests.get(f"{GRAPHDB_BASE}/repositories/{repo_name}/size", timeout=5)
        if response.status_code == 200:
            print(f"\n✅ Repositorio '{repo_name}' existe y está accesible")
            print(f"   Triples: {response.text}")
            return True
        else:
            print(f"\n❌ Repositorio '{repo_name}' no existe o no es accesible")
            print(f"   Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"\n❌ Error verificando repositorio: {e}")
        return False

def test_simple_query(repo_name="learngraphai"):
    """Prueba una consulta SPARQL simple"""
    query = "SELECT * WHERE { ?s ?p ?o } LIMIT 5"
    try:
        response = requests.post(
            f"{GRAPHDB_BASE}/repositories/{repo_name}",
            data={"query": query},
            headers={"Accept": "application/sparql-results+json"},
            timeout=10
        )
        if response.status_code == 200:
            results = response.json()
            bindings = results.get("results", {}).get("bindings", [])
            print(f"\n✅ Consulta SPARQL exitosa")
            print(f"   Resultados: {len(bindings)} triples")
            if bindings:
                print(f"   Primer triple: {bindings[0]}")
            return True
        else:
            print(f"\n❌ Error en consulta SPARQL")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"\n❌ Error ejecutando consulta: {e}")
        return False

def main():
    print("=" * 60)
    print("VERIFICACIÓN DE GRAPHDB - LearnGraphAI")
    print("=" * 60)
    
    if not check_graphdb_server():
        print("\n⚠️  GraphDB no está corriendo. Inicia GraphDB primero.")
        return
    
    repos = list_repositories()
    
    if not check_repository("learngraphai"):
        print("\n" + "=" * 60)
        print("SOLUCIÓN:")
        print("=" * 60)
        print("1. Abre GraphDB en http://localhost:7200")
        print("2. Ve a 'Setup' → 'Repositories'")
        print("3. Crea un nuevo repositorio:")
        print("   - Repository ID: learngraphai")
        print("   - Title: LearnGraphAI")
        print("   - Type: GraphDB Free")
        print("4. Carga la ontología desde:")
        print("   ontology/learngraphai.ttl")
        return
    
    test_simple_query("learngraphai")
    
    print("\n" + "=" * 60)
    print("✅ VERIFICACIÓN COMPLETADA")
    print("=" * 60)

if __name__ == "__main__":
    main()
