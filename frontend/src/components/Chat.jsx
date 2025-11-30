
import React, { useState } from 'react'
import axios from 'axios'

const API_BASE = 'http://localhost:5000/api'

const SUGGESTIONS = [
  '¿Qué temas hay disponibles?',
  '¿Cuáles son los prerrequisitos de Derivadas?',
  'Dame recursos sobre Límites',
  '¿Qué ejercicios hay de Integrales?',
  'Explícame qué es Continuidad'
]

function Chat({ selectedConcept }) {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const sendQuestion = async (q = question) => {
    if (!q.trim()) return
    
    const userMsg = { from: 'user', text: q }
    setMessages((prev) => [...prev, userMsg])
    setQuestion('')
    setLoading(true)

    try {
      const res = await axios.post(`${API_BASE}/chat`, { question: q })
      const botMsg = {
        from: 'bot',
        sparql: res.data.sparql,
        results: res.data.results
      }
      setMessages((prev) => [...prev, botMsg])
    } catch (err) {
      console.error(err)
      setMessages((prev) => [
        ...prev,
        { from: 'bot', error: 'Ocurrió un error al procesar tu pregunta.' }
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleSuggestion = (suggestion) => {
    setQuestion(suggestion)
    sendQuestion(suggestion)
  }

  return (
    <>
      <div className="messages-container">
        {messages.length === 0 && (
          <div style={{ textAlign: 'center', padding: '40px 20px', opacity: 0.6 }}>
            <div style={{ fontSize: '48px', marginBottom: '16px' }}>🤖</div>
            <h3 style={{ marginBottom: '8px' }}>¡Hola! Soy tu asistente de aprendizaje</h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)' }}>
              Pregúntame sobre conceptos, recursos, ejercicios o temas
            </p>
            <div className="suggestions" style={{ marginTop: '24px', justifyContent: 'center' }}>
              {SUGGESTIONS.map((s, i) => (
                <div 
                  key={i} 
                  className="suggestion-chip"
                  onClick={() => handleSuggestion(s)}
                >
                  {s}
                </div>
              ))}
            </div>
          </div>
        )}
        
        {messages.map((m, idx) => (
          <div key={idx} className={`message ${m.from}`}>
            <div className="message-avatar">
              {m.from === 'user' ? '👤' : '🤖'}
            </div>
            <div className="message-content">
              <div className="message-author">
                {m.from === 'user' ? 'Tú' : 'Asistente AI'}
              </div>
              {m.from === 'user' ? (
                <div className="message-text">{m.text}</div>
              ) : m.error ? (
                <div className="message-text" style={{ background: 'var(--danger)' }}>
                  ❌ {m.error}
                </div>
              ) : (
                <>
                  {m.sparql && (
                    <div className="sparql-container">
                      <div className="sparql-label">
                        ⚡ Consulta SPARQL generada:
                      </div>
                      <div className="sparql-query">{m.sparql}</div>
                    </div>
                  )}
                  {m.results && (
                    <div className="results-container">
                      <div className="results-label">
                        ✅ Resultados ({m.results.length}):
                      </div>
                      <div className="results-data">
                        {m.results.length === 0 ? (
                          <div className="empty-results">
                            No se encontraron resultados para esta consulta
                          </div>
                        ) : (
                          m.results.map((result, i) => (
                            <div key={i} className="result-item">
                              {Object.entries(result).map(([key, value]) => (
                                <div key={key} className="result-field">
                                  <span className="result-key">{key}:</span>
                                  <span className="result-value">{value}</span>
                                </div>
                              ))}
                            </div>
                          ))
                        )}
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        ))}
        
        {loading && (
          <div className="message bot">
            <div className="message-avatar">🤖</div>
            <div className="message-content">
              <div className="message-author">Asistente AI</div>
              <div className="message-text" style={{ opacity: 0.7 }}>
                Procesando tu pregunta...
              </div>
            </div>
          </div>
        )}
      </div>

      {selectedConcept && (
        <div className="selected-concept">
          <span className="selected-concept-icon">📌</span>
          <div className="selected-concept-text">
            <div style={{ fontSize: '11px', opacity: 0.7 }}>Concepto seleccionado:</div>
            <div className="selected-concept-name">
              {selectedConcept.split('#')[1] || selectedConcept}
            </div>
          </div>
        </div>
      )}

      <div className="input-area">
        {messages.length > 0 && (
          <div className="suggestions">
            {SUGGESTIONS.slice(0, 3).map((s, i) => (
              <div 
                key={i} 
                className="suggestion-chip"
                onClick={() => handleSuggestion(s)}
              >
                {s}
              </div>
            ))}
          </div>
        )}
        <div className="input-wrapper">
          <input
            className="input-field"
            placeholder="Escribe tu pregunta aquí..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && !loading && sendQuestion()}
            disabled={loading}
          />
          <button 
            className="send-button" 
            onClick={() => sendQuestion()}
            disabled={loading || !question.trim()}
          >
            <span>Enviar</span>
            <span>🚀</span>
          </button>
        </div>
      </div>
    </>
  )
}

export default Chat
