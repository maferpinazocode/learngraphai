
import React, { useState, useEffect } from 'react'
import GraphView from './components/GraphView'
import Chat from './components/Chat'
import LearningPath from './components/LearningPath'
import './App.css'
import axios from 'axios'

const API_BASE = 'http://localhost:5000/api'

function App() {
  const [selectedConcept, setSelectedConcept] = useState(null)
  const [stats, setStats] = useState({ concepts: 8, resources: 8, exercises: 5 })
  const [activeView, setActiveView] = useState('chat') // 'chat' o 'path'

  return (
    <div className="app-container">
      <header className="app-header">
        <div>
          <div className="app-title">
            <span className="app-title-icon">🧠</span>
            LearnGraphAI
          </div>
          <div className="app-subtitle">Sistema Inteligente de Grafo de Conocimiento Educativo</div>
        </div>
        <div className="stats-bar">
          <div className="stat-item">
            <span>📚</span>
            <span className="stat-value">{stats.concepts}</span>
            <span>Conceptos</span>
          </div>
          <div className="stat-item">
            <span>🎥</span>
            <span className="stat-value">{stats.resources}</span>
            <span>Recursos</span>
          </div>
          <div className="stat-item">
            <span>✏️</span>
            <span className="stat-value">{stats.exercises}</span>
            <span>Ejercicios</span>
          </div>
        </div>
      </header>
      
      <div className="app-content">
        <div className="graph-panel">
          <div className="panel-header">
            <div className="panel-title">
              <span>🔗</span>
              Grafo de Conocimiento
            </div>
            <div className="legend">
              <div className="legend-item">
                <div className="legend-color" style={{ background: '#10b981' }}></div>
                <span>Básico</span>
              </div>
              <div className="legend-item">
                <div className="legend-color" style={{ background: '#f59e0b' }}></div>
                <span>Intermedio</span>
              </div>
              <div className="legend-item">
                <div className="legend-color" style={{ background: '#ef4444' }}></div>
                <span>Avanzado</span>
              </div>
            </div>
          </div>
          <GraphView onSelectConcept={setSelectedConcept} />
        </div>
        
        <div className="chat-panel">
          <div className="panel-header">
            <div className="panel-tabs">
              <button 
                className={`tab-button ${activeView === 'chat' ? 'active' : ''}`}
                onClick={() => setActiveView('chat')}
              >
                <span>💬</span>
                Chat
              </button>
              <button 
                className={`tab-button ${activeView === 'path' ? 'active' : ''}`}
                onClick={() => setActiveView('path')}
              >
                <span>🎯</span>
                Ruta de Aprendizaje
              </button>
            </div>
          </div>
          {activeView === 'chat' ? (
            <Chat selectedConcept={selectedConcept} />
          ) : (
            <LearningPath />
          )}
        </div>
      </div>
    </div>
  )
}

export default App
