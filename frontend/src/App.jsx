
import { useEffect, useState } from 'react'
import './App.css'
import TurbineScene from './components/TurbineScene'
import SimulationControls from './components/SimulationControls'

const SIMULATION_DURATION = 60

function App() {
  const [simulationTime, setSimulationTime] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)
  const [speed, setSpeed] = useState(1)
  const [resetSignal, setResetSignal] = useState(0)

  // Automatically advance simulation time.
  useEffect(() => {
    if (!isPlaying || simulationTime >= SIMULATION_DURATION) {
      return
    }

    const interval = setInterval(() => {
      setSimulationTime((currentTime) =>
        Math.min(
          currentTime + 0.1 * speed,
          SIMULATION_DURATION
        )
      )
    }, 100)

    return () => clearInterval(interval)
  }, [isPlaying, speed, simulationTime])

  // Actual playing status, including automatic stopping at 60 seconds.
  const simulationIsPlaying =
    isPlaying && simulationTime < SIMULATION_DURATION

  const handlePlay = () => {
    if (simulationTime >= SIMULATION_DURATION) {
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
    setResetSignal((previous) => previous + 1)
  }

  const handleTimeChange = (newTime) => {
    setSimulationTime(newTime)
  }

  const handleSpeedChange = (newSpeed) => {
    setSpeed(newSpeed)
  }

  return (
    <div className="app-container">
      <div className="dashboard-layout">

        {/* Sidebar */}
        <aside className="sidebar">
          <div className="brand">
            AeroTwin<span>-PINNs</span>
          </div>

          <div className="brand-subtitle">
            DIGITAL TWIN PLATFORM
          </div>

          <div className="nav-label">WORKSPACE</div>

          <div className="nav-item active">
            ◈ &nbsp; Dashboard
          </div>

          <div className="nav-item">
            ◉ &nbsp; 3D Visualization
          </div>

          <div className="nav-item">
            ◷ &nbsp; Simulation
          </div>

          <div className="nav-item">
            ◫ &nbsp; Analytics
          </div>

          <div className="nav-label">PROJECT</div>

          <div className="nav-item">
            ◈ &nbsp; Model Information
          </div>

          <div className="nav-item">
            ⚙ &nbsp; Settings
          </div>
        </aside>

        {/* Main Dashboard */}
        <main className="main-content">

          {/* Header */}
          <header className="topbar">
            <div>
              <h1 className="page-title">
                Digital Twin Dashboard
              </h1>

              <p className="page-subtitle">
                AeroTwin-PINNs | Turbine Simulation and Monitoring
              </p>
            </div>

            <div className="status">
              ● System Ready
            </div>
          </header>

          {/* Simulation Overview */}
          <section>
            <h2 className="section-title">
              Simulation Overview
            </h2>

            <div className="metrics-grid">

              <div className="metric-card">
                <div className="metric-label">
                  MODEL STATUS
                </div>

                <div className="metric-value">
                  Ready
                </div>

                <div className="metric-description">
                  Frontend initialized
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-label">
                  SIMULATION TIME
                </div>

                <div className="metric-value">
                  {simulationTime.toFixed(1)} s
                </div>

                <div className="metric-description">
                  {simulationIsPlaying
                    ? 'Simulation running'
                    : 'Simulation paused'}
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-label">
                  TEMPERATURE
                </div>

                <div className="metric-value">
                  --
                </div>

                <div className="metric-description">
                  Awaiting model output
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-label">
                  MODEL ACCURACY
                </div>

                <div className="metric-value">
                  --
                </div>

                <div className="metric-description">
                  Awaiting validation results
                </div>
              </div>

            </div>
          </section>

          {/* 3D Turbine Visualization */}
          <section className="visualization-panel">
            <h2 className="section-title">
              3D Turbine Visualization
            </h2>

            <div className="visualization-placeholder">
              <TurbineScene
                isPlaying={simulationIsPlaying}
                speed={speed}
                resetSignal={resetSignal}
              />
            </div>

            <p className="metric-description">
              Drag to rotate · Scroll to zoom · Right-click to pan
            </p>
          </section>

          {/* Bottom Dashboard Panels */}
          <section className="bottom-grid">

            <div className="info-panel">
              <h2 className="section-title">
                Temperature Distribution
              </h2>

              <p>
                Temperature heatmap and simulation results
                will appear here once model data is available.
              </p>
            </div>

            <div className="info-panel">
              <SimulationControls
                simulationTime={simulationTime}
                isPlaying={simulationIsPlaying}
                speed={speed}
                onPlay={handlePlay}
                onPause={handlePause}
                onReset={handleReset}
                onTimeChange={handleTimeChange}
                onSpeedChange={handleSpeedChange}
              />
            </div>

          </section>

        </main>
      </div>
    </div>
  )
}

export default App
