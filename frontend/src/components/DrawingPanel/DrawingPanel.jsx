import { useEffect, useRef, useState } from 'react'
import {
  placePalletRacksTopView,
  placeShelfRacksTopView,
  placeRacksFrontView,
} from '../../utils/drawing_utils'
import './DrawingPanel.css'

const DrawingPanel = ({ rackData, rackKind = 'PALLET' }) => {
  const topViewRef = useRef(null)
  const frontViewRef = useRef(null)
  const [activeView, setActiveView] = useState('top') // 'top' or 'front'

  useEffect(() => {
    if (!rackData || !topViewRef.current || !frontViewRef.current) return

    // Validate data
    if (!rackData.sections || rackData.sections.length === 0) {
      if (topViewRef.current) {
        topViewRef.current.innerHTML = '<p style="padding: 2rem; text-align: center; color: #666;">Немає секцій для візуалізації</p>'
      }
      if (frontViewRef.current) {
        frontViewRef.current.innerHTML = '<p style="padding: 2rem; text-align: center; color: #666;">Немає секцій для візуалізації</p>'
      }
      return
    }

    const options = {
      containerWidth: 600,
      containerHeight: 400,
    }

    // Clear previous drawings
    if (topViewRef.current) {
      topViewRef.current.innerHTML = ''
    }
    if (frontViewRef.current) {
      frontViewRef.current.innerHTML = ''
    }

    try {
      // Draw top view
      if (rackKind === 'PALLET') {
        placePalletRacksTopView(topViewRef.current, rackData, options)
      } else {
        placeShelfRacksTopView(topViewRef.current, rackData, options)
      }

      // Draw front view
      placeRacksFrontView(frontViewRef.current, { ...rackData, kind: rackKind }, options)
    } catch (error) {
      console.error('Error drawing racks:', error)
      if (topViewRef.current) {
        topViewRef.current.innerHTML = `<p style="padding: 2rem; text-align: center; color: #dc2626;">Помилка візуалізації: ${error.message}</p>`
      }
      if (frontViewRef.current) {
        frontViewRef.current.innerHTML = `<p style="padding: 2rem; text-align: center; color: #dc2626;">Помилка візуалізації: ${error.message}</p>`
      }
    }
  }, [rackData, rackKind])

  if (!rackData) {
    return (
      <div className="drawing-panel-empty">
        <p>Немає даних для візуалізації</p>
      </div>
    )
  }

  return (
    <div className="drawing-panel">
      <div className="drawing-panel-controls">
        <button
          className={`drawing-tab ${activeView === 'top' ? 'active' : ''}`}
          onClick={() => setActiveView('top')}
        >
          Вид зверху
        </button>
        <button
          className={`drawing-tab ${activeView === 'front' ? 'active' : ''}`}
          onClick={() => setActiveView('front')}
        >
          Фасад
        </button>
      </div>

      <div className="drawing-view-container">
        {activeView === 'top' && (
          <div className="drawing-view">
            <h3 className="drawing-view-title">План зверху</h3>
            <div
              ref={topViewRef}
              id="store-above-plan"
              className="drawing-canvas"
            />
          </div>
        )}

        {activeView === 'front' && (
          <div className="drawing-view">
            <h3 className="drawing-view-title">Фасад</h3>
            <div
              ref={frontViewRef}
              id="store-front-plan"
              className="drawing-canvas"
            />
          </div>
        )}
      </div>
    </div>
  )
}

export default DrawingPanel

