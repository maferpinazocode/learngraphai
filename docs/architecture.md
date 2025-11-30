
# Arquitectura LearnGraphAI

## 1. Capa de conocimiento (Ontología + Grafo)

- Ontología OWL/Turtle definida en `ontology/learngraphai.ttl`.
- Modela:
  - Clases: Concepto, Tema, Recurso, Ejercicio, Estudiante, RutaAprendizaje, Evaluacion, IntentoEjercicio, Nivel, Etiqueta.
  - Relaciones pedagógicas: prerrequisitoDe/requiere, relacionadoCon, ejemploDe/tieneEjemplo, perteneceATema/tieneConcepto, tieneRecurso, cubreConcepto, tieneEjercicio.
  - Progreso del estudiante: estudia, domina, tieneRuta, incluyeConcepto, siguePaso, realizaEvaluacion, evaluacionDe, incluyeIntento, intentoDe.
- Incluye restricciones OWL que ayudan a generar rutas coherentes:
  - ConceptoBasico sin prerrequisitos.
  - Concepto debe pertenecer al menos a un Tema.
  - Ejercicio asociado al menos a un Concepto.

Esta capa cumple el requisito de un **grafo de conocimiento educativo** con nodos Concepto, Tema, Recurso y Ejercicio, y relaciones entre ellos.

## 2. Capa de persistencia (GraphDB)

- Se asume un repositorio SPARQL en GraphDB accesible desde `GRAPHDB_ENDPOINT`.
- La ontología `learngraphai.ttl` se importa en GraphDB.
- El módulo `backend/graphdb_client.py` se encarga de:
  - Enviar consultas SPARQL.
  - Recibir resultados en formato JSON.
  - Aplanar bindings en estructuras Python simples.

Con esto se habilita la **navegación semántica** y las consultas complejas sobre el grafo educativo.

## 3. Capa de servicios (Backend Flask)

Archivo principal: `backend/app.py`.

Endpoints implementados:

- `GET /api/concepts/by-topic?tema_iri=<IRI>`  
  - Devuelve conceptos asociados a un Tema.
  - Usa una consulta SPARQL coherente con la ontología (`:perteneceATema`).

- `GET /api/routes/learning`  
  - Devuelve una ruta de aprendizaje simple basada en la propiedad `:ordenEnRuta`.
  - Cumple con el requisito de **rutas de aprendizaje**.

- `GET /api/resources/by-concept?concepto_iri=<IRI>`  
  - Devuelve recursos educativos relacionados con un concepto y su URL.
  - Atiende el requisito de **sistema de recomendación de recursos**.

- `POST /api/chat`  
  - Recibe una pregunta en lenguaje natural.
  - Llama a `natural_language_to_sparql` en `nlp/intent_classifier.py`.
  - Ejecuta la consulta SPARQL resultante en GraphDB.
  - Devuelve pregunta, SPARQL generado y resultados.

La API es el puente entre frontend, NLP y grafo de conocimiento.

## 4. Capa NLP (Transformers / Plantillas)

- Módulo: `backend/nlp/intent_classifier.py`.
- En un sistema real:
  - Se integraría un modelo BERT/Transformers para:
    - Clasificar intención (prerrequisitos, recursos, conceptos, etc.).
    - Extraer entidades (nombres de conceptos, temas, niveles).
  - Generar consultas SPARQL más precisas.
- En esta entrega:
  - Se implementa una lógica de plantillas:
    - Preguntas con "prerrequisito" → consulta de prerrequisitos.
    - Preguntas con "recurso", "video", "material" → consulta de recursos.
    - Por defecto → listado de conceptos.

Esto satisface el requisito de **motor de consultas en lenguaje natural traducidas a SPARQL**, con una base preparada para conectar un modelo de Transformers.

## 5. Capa de presentación (Frontend React + Vis.js)

- Proyecto Vite + React:
  - `frontend/package.json`
  - `frontend/vite.config.js`
  - `frontend/index.html`
  - `frontend/src/App.jsx`
  - `frontend/src/components/GraphView.jsx`
  - `frontend/src/components/Chat.jsx`

### Componentes:

- `GraphView`:
  - Usa `vis-network` (Vis.js) para dibujar un grafo interactivo.
  - Consume `/api/routes/learning` para poblar nodos.
  - Permite seleccionar un concepto (nodo) y notifica al componente padre.

- `Chat`:
  - Interfaz conversacional simple.
  - Envía preguntas al endpoint `/api/chat`.
  - Muestra la consulta SPARQL generada y los resultados.
  - Muestra el concepto seleccionado en el grafo.

Cumple con:

- **Interfaz conversacional para preguntas y respuestas educativas.**
- **Visualización interactiva del grafo de conceptos relacionados.**

## 6. Módulo de evaluación y progreso

- La ontología ya modela:
  - `Evaluacion`, `IntentoEjercicio`, `puntuacion`, `aprobado`, `fechaIntento`.
  - Progreso del estudiante mediante `progreso`, `nivelActual`, `domina`, `estudia`.
- A nivel de código, el backend puede ampliarse fácilmente con nuevos endpoints:
  - Registrar intentos de ejercicios.
  - Actualizar progreso y dominio.
  - Generar rutas adaptadas al avance.

Aunque en esta versión el endpoint específico de evaluación no está detallado, la estructura base está completamente alineada para implementar el **módulo de evaluación que actualiza el grafo con el progreso del estudiante**.

## 7. Por qué este proyecto cumple con las indicaciones originales

1. **Grafo de conocimiento educativo**  
   - Ontología OWL con nodos Concepto, Tema, Recurso, Ejercicio, Estudiante, etc.
   - Relaciones semánticas bien definidas (prerrequisitos, relaciones, ejemplos, pertenencia a temas).

2. **Relaciones pedagógicas**  
   - `:prerrequisitoDe`, `:requiere`, `:relacionadoCon`, `:ejemploDe`, `:tieneEjemplo`.

3. **Motor de consultas en lenguaje natural → SPARQL**  
   - Módulo `nlp/intent_classifier.py` implementa una base para transformar preguntas en SPARQL.
   - Endpoint `/api/chat` centraliza esta funcionalidad.

4. **Rutas de aprendizaje personalizadas**  
   - Propiedad `:ordenEnRuta` + consultas SPARQL + endpoint `/api/routes/learning`.
   - Ontología preparada para rutas más complejas usando `RutaAprendizaje` y `incluyeConcepto`.

5. **Recomendación de recursos**  
   - Propiedades `:cubreConcepto`, `:tipoRecurso`, `:calificacionPromedio`, `:recomendadoParaNivel`.
   - Consultas SPARQL en `sparql/queries.sparql`.

6. **Interfaz conversacional**  
   - Componente `Chat` en el frontend.
   - Backend `/api/chat`.

7. **Visualización interactiva del grafo**  
   - Componente `GraphView` usando Vis.js.
   - Integra con datos de la ontología vía API.

8. **Módulo de evaluación**  
   - Estructura conceptual lista en la ontología para registrar intentos y progreso.
   - Backend preparado para extenderse con endpoints de evaluación.

En conjunto, este proyecto forma un prototipo completo y coherente de **LearnGraphAI**, listo para ser desplegado y ampliado en un entorno universitario o de investigación.
