
# LearnGraphAI

Asistente de aprendizaje basado en grafos de conocimiento educativos.

## Estructura del proyecto

- `ontology/learngraphai.ttl`  
  Ontología OWL/Turtle con el modelo de conocimiento educativo.

- `sparql/queries.sparql`  
  Conjunto de consultas SPARQL base.

- `backend/`  
  - `app.py`: API Flask.
  - `graphdb_client.py`: Cliente para GraphDB.
  - `requirements.txt`: Dependencias Python.
  - `nlp/intent_classifier.py`: Conversión simplificada de lenguaje natural a SPARQL.

- `frontend/`  
  - Proyecto React + Vite + Vis.js para visualización del grafo y chat.

- `docs/architecture.md`  
  Documento explicando cómo la solución cumple los requisitos del proyecto.

## Puesta en marcha rápida

### 1. Cargar la ontología en GraphDB

1. Crear un repositorio en GraphDB llamado `learngraphai`.
2. Importar `ontology/learngraphai.ttl`.

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # en Windows: venv\Scripts\activate
pip install -r requirements.txt
export GRAPHDB_ENDPOINT="http://localhost:7200/repositories/learngraphai_repo"
python app.py
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Abrir el navegador en `http://localhost:5173`.

Con esto tendrás:

- Grafo visual de conceptos.
- Chat que realiza consultas SPARQL sobre tu grafo de conocimiento.
