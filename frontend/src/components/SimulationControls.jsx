
function SimulationControls({
  simulationTime,
  isPlaying,
  speed,
  duration = 60,
  onPlay,
  onPause,
  onReset,
  onTimeChange,
  onSpeedChange,
}) {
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
          value={Math.min(simulationTime, duration)}
          onChange={(event) => onTimeChange(Number(event.target.value))}
          className="simulation-slider"
          aria-label="Simulation timeline"
        />

        <div className="timeline-labels">
          <span>00:00</span>
          <span>{formatTime(duration)}</span>
        </div>
      </div>

      <div className="simulation-actions">
        <button
          type="button"
          className="simulation-button play-button"
          onClick={onPlay}
          disabled={isPlaying}
        >
          ▶ Play
        </button>

        <button
          type="button"
          className="simulation-button"
          onClick={onPause}
          disabled={!isPlaying}
        >
          Ⅱ Pause
        </button>

        <button
          type="button"
          className="simulation-button"
          onClick={onReset}
        >
          ↻ Reset
        </button>
      </div>

      <div className="simulation-speed">
        <label htmlFor="simulation-speed">Simulation Speed</label>

        <select
          id="simulation-speed"
          value={speed}
          onChange={(event) => onSpeedChange(Number(event.target.value))}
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
