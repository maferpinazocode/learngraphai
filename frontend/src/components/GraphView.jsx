
import React, { useEffect, useRef, useState } from 'react'
import { Network } from 'vis-network/standalone/esm/vis-network'
import axios from 'axios'

const API_BASE = 'http://localhost:5000/api'

// Colores por nivel de dificultad
const DIFFICULTY_COLORS = {
  'basico': '#10b981',      // Verde
  'intermedio': '#f59e0b',  // Naranja
  'avanzado': '#ef4444'     // Rojo
}

function GraphView({ onSelectConcept }) {
  const containerRef = useRef(null)
  const networkRef = useRef(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const container = containerRef.current
    const options = {
      physics: { 
        enabled: true,
        stabilization: {
          iterations: 200,
          updateInterval: 25
        },
        barnesHut: {
          gravitationalConstant: -3000,
          centralGravity: 0.3,
          springLength: 150,
          springConstant: 0.04,
          damping: 0.09,
          avoidOverlap: 0.5
        }
      },
      edges: { 
        arrows: {
          to: {
            enabled: true,
            scaleFactor: 1.2
          }
        },
        smooth: { 
          type: 'cubicBezier',
          forceDirection: 'horizontal',
          roundness: 0.4
        },
        color: {
          color: '#475569',
          highlight: '#6366f1',
          hover: '#8b5cf6'
        },
        width: 2,
        font: {
          size: 12,
          color: '#cbd5e1',
          background: '#1e293b',
          strokeWidth: 0
        }
      },
      nodes: {
        shape: 'box',
        margin: 12,
        widthConstraint: { minimum: 120, maximum: 200 },
        heightConstraint: { minimum: 40 },
        borderWidth: 2,
        borderWidthSelected: 3,
        font: {
          size: 14,
          color: '#ffffff',
          face: 'Inter, system-ui',
          bold: {
            color: '#ffffff',
            size: 15
          }
        },
        shadow: {
          enabled: true,
          color: 'rgba(0,0,0,0.3)',
          size: 10,
          x: 2,
          y: 2
        },
        shapeProperties: {
          borderRadius: 8
        }
      },
      interaction: {
        hover: true,
        tooltipDelay: 100,
        navigationButtons: true,
        keyboard: true
      },
      layout: {
        hierarchical: {
          enabled: false
        }
      }
    }
    
    const data = {
      nodes: [],
      edges: []
    }
    
    networkRef.current = new Network(container, data, options)

    // Cargar conceptos y relaciones
    console.log('🔍 Cargando datos del grafo...')
    Promise.all([
      axios.get(`${API_BASE}/concepts/all`),
      axios.get(`${API_BASE}/concepts/relations`)
    ])
      .then(([conceptsRes, relationsRes]) => {
        console.log('✅ Datos recibidos:', {
          conceptos: conceptsRes.data.length,
          relaciones: relationsRes.data.length
        })
        
        // Consultar nivel de dificultad para cada concepto
        const conceptsWithDifficulty = conceptsRes.data.map(item => {
          // Extraer nivel de dificultad si está en la descripción o usar "intermedio" por defecto
          let difficulty = 'intermedio'
          const desc = item.descripcion?.toLowerCase() || ''
          if (desc.includes('básico') || desc.includes('fundamental')) {
            difficulty = 'basico'
          } else if (desc.includes('avanzado') || desc.includes('complejo')) {
            difficulty = 'avanzado'
          }
          
          return {
            ...item,
            difficulty
          }
        })
        
        const nodes = conceptsWithDifficulty.map((item) => ({
          id: item.concepto,
          label: item.nombre,
          title: `<div style="padding: 8px; max-width: 250px;">
            <strong>${item.nombre}</strong><br/>
            <small style="color: #cbd5e1;">${item.descripcion || 'Sin descripción'}</small><br/>
            <em style="color: ${DIFFICULTY_COLORS[item.difficulty]};">Nivel: ${item.difficulty}</em>
          </div>`,
          color: {
            background: DIFFICULTY_COLORS[item.difficulty],
            border: DIFFICULTY_COLORS[item.difficulty],
            highlight: {
              background: DIFFICULTY_COLORS[item.difficulty],
              border: '#ffffff'
            },
            hover: {
              background: DIFFICULTY_COLORS[item.difficulty],
              border: '#ffffff'
            }
          }
        }))
        
        const edges = relationsRes.data.map((rel) => ({
          from: rel.concepto,
          to: rel.prerequisito,
          label: 'requiere',
          title: 'Prerrequisito necesario'
        }))
        
        console.log('📊 Creando grafo con:', { nodos: nodes.length, aristas: edges.length })
        console.log('Nodos:', nodes)
        console.log('Aristas:', edges)
        
        networkRef.current.setData({ nodes, edges })
        
        // Animar la estabilización
        networkRef.current.once('stabilizationIterationsDone', () => {
          setLoading(false)
          networkRef.current.fit({
            animation: {
              duration: 1000,
              easingFunction: 'easeInOutQuad'
            }
          })
        })
        
        if (nodes.length === 0) {
          setError('No se encontraron conceptos en la base de datos')
          setLoading(false)
        }
      })
      .catch((err) => {
        console.error('Error cargando grafo', err)
        setError(`Error: ${err.response?.data?.error || err.message}`)
        setLoading(false)
      })

    networkRef.current.on('selectNode', (params) => {
      const nodeId = params.nodes[0]
      onSelectConcept && onSelectConcept(nodeId)
    })

    networkRef.current.on('deselectNode', () => {
      onSelectConcept && onSelectConcept(null)
    })
  }, [onSelectConcept])

  return (
    <div className="graph-container">
      {loading && (
        <div className="loading-overlay">
          <div className="loading-content">
            <div className="loading-spinner"></div>
            <div>Construyendo grafo de conocimiento...</div>
          </div>
        </div>
      )}
      {error && (
        <div className="error-overlay">
          <div className="error-content">
            <div className="error-icon">⚠️</div>
            <div className="error-title">Error al cargar el grafo</div>
            <div className="error-message">{error}</div>
          </div>
        </div>
      )}
      <div ref={containerRef} style={{ width: '100%', height: '100%' }} />
    </div>
  )
}

export default GraphView
