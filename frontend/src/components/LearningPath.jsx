import React, { useState, useEffect } from 'react'
import axios from 'axios'
import './LearningPath.css'

const API_BASE = 'http://localhost:5000/api'

function LearningPath() {
  const [nivel, setNivel] = useState('intermedio')
  const [ruta, setRuta] = useState([])
  const [estadisticas, setEstadisticas] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [temas, setTemas] = useState([])
  const [temaSeleccionado, setTemaSeleccionado] = useState('')

  // Cargar temas disponibles
  useEffect(() => {
    axios.post(`${API_BASE}/chat`, { 
      question: '¿Qué temas hay?' 
    })
    .then(res => {
      if (res.data.results) {
        setTemas(res.data.results)
      }
    })
    .catch(err => console.error('Error cargando temas', err))
  }, [])

  const generarRuta = async () => {
    setLoading(true)
    setError(null)
    
    try {
      const params = new URLSearchParams({ nivel })
      if (temaSeleccionado) {
        params.append('tema', temaSeleccionado)
      }
      
      const res = await axios.get(`${API_BASE}/routes/learning?${params}`)
      setRuta(res.data.ruta || [])
      setEstadisticas(res.data.estadisticas || null)
    } catch (err) {
      console.error('Error generando ruta', err)
      setError('No se pudo generar la ruta de aprendizaje')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    generarRuta()
  }, [nivel, temaSeleccionado])

  return (
    <div className="learning-path-container">
      <div className="path-header">
        <h2 className="path-title">
          <span>🎯</span>
          Ruta de Aprendizaje Personalizada
        </h2>
        
        <div className="path-controls">
          <div className="control-group">
            <label>Nivel:</label>
            <select 
              value={nivel} 
              onChange={(e) => setNivel(e.target.value)}
              className="control-select"
            >
              <option value="basico">🟢 Básico</option>
              <option value="intermedio">🟠 Intermedio</option>
              <option value="avanzado">🔴 Avanzado</option>
            </select>
          </div>
          
          {temas.length > 0 && (
            <div className="control-group">
              <label>Tema:</label>
              <select 
                value={temaSeleccionado} 
                onChange={(e) => setTemaSeleccionado(e.target.value)}
                className="control-select"
              >
                <option value="">Todos los temas</option>
                {temas.map((tema, i) => (
                  <option key={i} value={tema.tema}>
                    {tema.nombre}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>
      </div>

      {estadisticas && (
        <div className="path-stats">
          <div className="stat-card">
            <div className="stat-icon">📚</div>
            <div className="stat-content">
              <div className="stat-value">{estadisticas.total_conceptos}</div>
              <div className="stat-label">Conceptos</div>
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">⏱️</div>
            <div className="stat-content">
              <div className="stat-value">{estadisticas.duracion_total_horas}h</div>
              <div className="stat-label">Tiempo Total</div>
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">📅</div>
            <div className="stat-content">
              <div className="stat-value">{estadisticas.duracion_estimada_dias}</div>
              <div className="stat-label">Días (2h/día)</div>
            </div>
          </div>
        </div>
      )}

      {loading && (
        <div className="path-loading">
          <div className="loading-spinner"></div>
          <p>Generando ruta personalizada...</p>
        </div>
      )}

      {error && (
        <div className="path-error">
          ⚠️ {error}
        </div>
      )}

      {!loading && ruta.length > 0 && (
        <div className="path-timeline">
          {ruta.map((concepto, index) => {
            const nivelColor = {
              'basico': '#10b981',
              'intermedio': '#f59e0b',
              'avanzado': '#ef4444'
            }[concepto.nivel] || '#6366f1'

            return (
              <div key={index} className="timeline-item">
                <div className="timeline-marker" style={{ background: nivelColor }}>
                  {concepto.orden}
                </div>
                <div className="timeline-content">
                  <div className="concept-header">
                    <h3 className="concept-name">{concepto.nombre}</h3>
                    <span className="concept-badge" style={{ background: nivelColor }}>
                      {concepto.nivel}
                    </span>
                  </div>
                  {concepto.descripcion && (
                    <p className="concept-description">{concepto.descripcion}</p>
                  )}
                  <div className="concept-footer">
                    {concepto.duracion_horas > 0 && (
                      <span className="concept-duration">
                        ⏱️ {concepto.duracion_horas}h estimadas
                      </span>
                    )}
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {!loading && ruta.length === 0 && !error && (
        <div className="path-empty">
          <div className="empty-icon">📚</div>
          <p>No se encontraron conceptos para esta configuración</p>
          <small>Prueba cambiar el nivel o seleccionar un tema diferente</small>
        </div>
      )}
    </div>
  )
}

export default LearningPath
