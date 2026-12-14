
import { useEffect, useState } from 'react'

function SimulationControls() {
  const [simulationTime, setSimulationTime] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)
  const [speed, setSpeed] = useState(1)

  const duration = 60

  useEffect(() => {
    if (!isPlaying) return

    const interval = setInterval(() => {
      setSimulationTime((previousTime) => {
        if (previousTime >= duration) {
          setIsPlaying(false)
          return duration
        }

        return Math.min(previousTime + 0.1 * speed, duration)
      })
    }, 100)

    return () => clearInterval(interval)
  }, [isPlaying, speed])

  const handlePlay = () => {
    if (simulationTime >= duration) {
      setSimulationTime(0)
    }
    setIsPlaying(true)
  }

  const handlePause = () => {
    setIsPlaying(false)
  }

  const handleReset = () => {
    setIsPlaying(false)
    setSimulationTime(0)
  }

  const formatTime = (time) => {
    const minutes = Math.floor(time / 60)
    const seconds = (time % 60).toFixed(1)

    return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(4, '0')}`
  }

  return (
    <div className="simulation-controls">
      <div className="simulation-header">
        <div>
          <h3>Simulation Controls</h3>
          <p>Manage your simulation timeline</p>
        </div>

        <span className={`simulation-status ${isPlaying ? 'running' : ''}`}>
          {isPlaying ? 'Running' : 'Paused'}
        </span>
      </div>

      <div className="simulation-time">
        <span>Simulation Time</span>
        <strong>{formatTime(simulationTime)}</strong>
      </div>

      <div className="timeline-container">
        <input
          type="range"
          min="0"
          max={duration}
          step="0.1"
          value={simulationTime}
          onChange={(event) => {
            setSimulationTime(Number(event.target.value))
          }}
          className="simulation-slider"
          aria-label="Simulation timeline"
        />

        <div className="timeline-labels">
          <span>00:00</span>
          <span>01:00</span>
        </div>
      </div>

      <div className="simulation-actions">
        <button
          type="button"
          className="simulation-button play-button"
          onClick={handlePlay}
          disabled={isPlaying}
        >
          ▶ Play
        </button>

        <button
          type="button"
          className="simulation-button"
          onClick={handlePause}
          disabled={!isPlaying}
        >
          Ⅱ Pause
        </button>

        <button
          type="button"
          className="simulation-button"
          onClick={handleReset}
        >
          ↻ Reset
        </button>
      </div>

      <div className="simulation-speed">
        <label htmlFor="simulation-speed">Simulation Speed</label>

        <select
          id="simulation-speed"
          value={speed}
          onChange={(event) => setSpeed(Number(event.target.value))}
        >
          <option value="0.5">0.5x</option>
          <option value="1">1x</option>
          <option value="2">2x</option>
          <option value="5">5x</option>
        </select>
      </div>
    </div>
  )
}

export default SimulationControls
