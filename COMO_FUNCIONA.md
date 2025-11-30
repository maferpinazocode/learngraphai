# Cómo funciona el sistema LearnGraphAI

## 🧠 Arquitectura del Sistema

### 1. Frontend (React + Vite)
- **GraphView**: Visualiza el grafo de conceptos usando vis-network
  - Carga conceptos de `/api/concepts/all`
  - Carga relaciones de `/api/concepts/relations`
  - Muestra nodos (conceptos) y aristas (prerrequisitos)
  
- **Chat**: Interfaz de conversación
  - Envía preguntas a `/api/chat`
  - Muestra la consulta SPARQL generada
  - Muestra los resultados en JSON

### 2. Backend (Flask + Python)
**Endpoints principales:**
- `/api/concepts/all` - Todos los conceptos
- `/api/concepts/relations` - Relaciones entre conceptos
- `/api/routes/learning` - Ruta ordenada de aprendizaje
- `/api/chat` - Procesa preguntas en lenguaje natural

### 3. GraphDB (Base de datos de grafos)
- Almacena la ontología en formato RDF/Turtle
- Responde consultas SPARQL
- Repositorio: `learngraphai_repo`

## 🤖 Clasificador de Intenciones (NLP)

El módulo `nlp/intent_classifier.py` analiza las preguntas y genera consultas SPARQL:

### Tipos de preguntas reconocidas:

#### 1. **Prerrequisitos**
```
Usuario: "¿Cuáles son los prerrequisitos de Derivadas?"
Genera: Consulta que busca todos los conceptos que Derivadas requiere
```

#### 2. **Recursos**
```
Usuario: "¿Hay algún video sobre Límites?"
Genera: Consulta que busca recursos asociados a Límites
```

#### 3. **Temas**
```
Usuario: "¿Qué temas están disponibles?"
Genera: Consulta que lista todos los Temas con sus conceptos
```

#### 4. **Conceptos de un tema**
```
Usuario: "Muéstrame los conceptos del tema Cálculo Diferencial"
Genera: Consulta que busca conceptos que pertenecen a ese tema
```

#### 5. **Descripción de concepto**
```
Usuario: "Dame la descripción del concepto Límites"
Genera: Consulta detallada sobre ese concepto específico
```

#### 6. **Relaciones**
```
Usuario: "¿Qué conceptos están relacionados?"
Genera: Consulta de relaciones simétricas entre conceptos
```

#### 7. **Ejercicios**
```
Usuario: "Dame ejercicios de Derivadas"
Genera: Consulta de ejercicios asociados a ese concepto
```

#### 8. **Niveles de dificultad**
```
Usuario: "¿Qué conceptos son de nivel básico?"
Genera: Consulta filtrada por nivel
```

#### 9. **Pregunta genérica**
```
Usuario: "Cuáles son tus conceptos"
Genera: Lista todos los conceptos disponibles
```

## 🔍 Extracción de Entidades

El clasificador intenta extraer nombres de conceptos de las preguntas usando:

1. **Patrones regex**: Busca palabras después de "de", "sobre", "del concepto"
2. **Conceptos conocidos**: Detecta "Derivadas", "Límites", etc.
3. **Mayúsculas**: Identifica nombres propios

Ejemplo:
```python
Pregunta: "¿Hay recursos sobre Derivadas?"
Concepto extraído: "Derivadas"
Consulta SPARQL: Busca recursos donde :cubreConcepto tiene :tieneNombre "Derivadas"
```

## 📊 Flujo de una pregunta

```
1. Usuario escribe pregunta
   ↓
2. Frontend envía POST a /api/chat
   ↓
3. Backend llama a natural_language_to_sparql(question)
   ↓
4. Clasificador analiza la pregunta:
   - Identifica intención (prerrequisitos, recursos, etc.)
   - Extrae entidad (nombre del concepto)
   - Genera consulta SPARQL apropiada
   ↓
5. Backend ejecuta consulta en GraphDB
   ↓
6. GraphDB devuelve resultados JSON
   ↓
7. Backend formatea y devuelve respuesta
   ↓
8. Frontend muestra SPARQL + resultados
```

## 💡 Ejemplos de mejora

El nuevo clasificador ahora:
- ✅ Reconoce 9 tipos de intenciones (antes solo 3)
- ✅ Extrae nombres de conceptos de las preguntas
- ✅ Genera consultas contextuales (específicas al concepto mencionado)
- ✅ Incluye consultas OPTIONAL para datos que pueden no existir
- ✅ Agrupa resultados cuando es apropiado (ej: contar conceptos por tema)

## 📝 Datos en tu base de datos

Actualmente tienes:
- **2 Conceptos**: Límites, Derivadas
- **1 Tema**: Cálculo Diferencial
- **1 Recurso**: VideoLimites (asociado a Límites)
- **1 Ejercicio**: EjercicioDerivadas
- **1 Relación**: Derivadas requiere Límites

**Total: 324 triples RDF**

## 🎯 Próximos pasos para mejorar

1. **Agregar más datos** en GraphDB:
   - Más conceptos (Integrales, Funciones, etc.)
   - Más recursos (videos, artículos)
   - Más relaciones entre conceptos

2. **Mejorar el NLP**:
   - Usar modelo de ML (BERT, GPT) para clasificación
   - Manejar sinónimos y variaciones
   - Entender contexto de conversaciones previas

3. **Mejorar visualización**:
   - Diferentes colores por nivel
   - Tamaño de nodos según importancia
   - Filtros interactivos
