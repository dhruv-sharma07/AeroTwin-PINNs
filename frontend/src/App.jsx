
import { useEffect, useState } from 'react'
import './App.css'
import TurbineScene from './components/TurbineScene'
import SimulationControls from './components/SimulationControls'
import {
  getTemperatureColor,
  MIN_TEMPERATURE,
  MAX_TEMPERATURE,
} from './utils/temperatureColor'

const SIMULATION_DURATION = 60

function clampTemperature(value) {
  return Math.max(20, Math.min(100, value))
}

function App() {
  const [simulationTime, setSimulationTime] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)
  const [speed, setSpeed] = useState(1)
  const [resetSignal, setResetSignal] = useState(0)
  const [temperature, setTemperature] = useState(60)

  const temperatureColor = getTemperatureColor(temperature)

  // Calculate regional demo temperatures.
  const regionalTemperatures = [
    {
      name: 'Main Casing',
      value: temperature,
    },
    {
      name: 'Front Ring',
      value: clampTemperature(temperature - 12),
    },
    {
      name: 'Rear Ring',
      value: clampTemperature(temperature + 10),
    },
    {
      name: 'Rotor Hub',
      value: clampTemperature(temperature + 5),
    },
    {
      name: 'Rotor Blades',
      value: clampTemperature(temperature + 20),
    },
    {
      name: 'Central Shaft',
      value: clampTemperature(temperature - 8),
    },
  ]

  // Automatically advance simulation time.
  useEffect(() => {
    if (!isPlaying || simulationTime >= SIMULATION_DURATION) {
      return
    }

    const interval = setInterval(() => {
      setSimulationTime((currentTime) =>
        Math.min(currentTime + 0.1 * speed, SIMULATION_DURATION)
      )
    }, 100)

    return () => clearInterval(interval)
  }, [isPlaying, speed, simulationTime])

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

  const handleTemperatureChange = (event) => {
    setTemperature(Number(event.target.value))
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
                <div className="metric-label">MODEL STATUS</div>
                <div className="metric-value">Ready</div>
                <div className="metric-description">
                  Frontend initialized
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-label">SIMULATION TIME</div>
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
                <div className="metric-label">TEMPERATURE</div>
                <div className="metric-value">
                  {temperature} °C
                </div>
                <div className="metric-description">
                  Demo temperature
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-label">MODEL ACCURACY</div>
                <div className="metric-value">--</div>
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
                temperature={temperature}
              />
            </div>

            <p className="metric-description">
              Drag to rotate · Scroll to zoom · Right-click to pan
            </p>
          </section>

          {/* Temperature Analytics */}
          <section className="bottom-grid">

            {/* Temperature Distribution */}
            <div className="info-panel">
              <h2 className="section-title">
                Temperature Distribution
              </h2>

              <p className="metric-description">
                Regional temperature readings
              </p>

              <div style={{ marginTop: '22px' }}>
                {regionalTemperatures.map((region) => {
                  const color = getTemperatureColor(region.value)

                  const percentage =
                    ((region.value - MIN_TEMPERATURE) /
                      (MAX_TEMPERATURE - MIN_TEMPERATURE)) * 100

                  return (
                    <div
                      key={region.name}
                      style={{ marginBottom: '20px' }}
                    >
                      <div
                        style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          marginBottom: '7px',
                        }}
                      >
                        <span className="metric-description">
                          {region.name}
                        </span>

                        <strong style={{ fontSize: '13px' }}>
                          {region.value} °C
                        </strong>
                      </div>

                      <div
                        style={{
                          height: '10px',
                          width: '100%',
                          background: '#334155',
                          borderRadius: '20px',
                          overflow: 'hidden',
                        }}
                      >
                        <div
                          style={{
                            width: `${percentage}%`,
                            height: '100%',
                            backgroundColor: color,
                            borderRadius: '20px',
                            transition: 'width 0.3s ease, background-color 0.3s ease',
                          }}
                        />
                      </div>
                    </div>
                  )
                })}
              </div>

              <p className="metric-description">
                Regional values are illustrative demo data.
              </p>
            </div>

            {/* Temperature Legend and Controls */}
            <div className="info-panel">
              <h2 className="section-title">
                Temperature Analytics
              </h2>

              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  margin: '20px 0',
                }}
              >
                <div
                  style={{
                    width: '44px',
                    height: '44px',
                    borderRadius: '8px',
                    backgroundColor: temperatureColor,
                    border: '1px solid #94a3b8',
                  }}
                />

                <div>
                  <div className="metric-label">
                    BASE TEMPERATURE
                  </div>

                  <div className="metric-value">
                    {temperature} °C
                  </div>

                  <div className="metric-description">
                    {temperatureColor}
                  </div>
                </div>
              </div>

              <label
                htmlFor="temperature-slider"
                className="metric-label"
              >
                ADJUST TEMPERATURE
              </label>

              <input
                id="temperature-slider"
                type="range"
                min={MIN_TEMPERATURE}
                max={MAX_TEMPERATURE}
                step="1"
                value={temperature}
                onChange={handleTemperatureChange}
                style={{
                  width: '100%',
                  margin: '16px 0',
                  accentColor: temperatureColor,
                  cursor: 'pointer',
                }}
              />

              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  fontSize: '12px',
                }}
              >
                <span>20°C</span>
                <span>100°C</span>
              </div>

              {/* Temperature Legend */}
              <h3
                style={{
                  fontSize: '14px',
                  marginTop: '28px',
                  marginBottom: '12px',
                }}
              >
                Temperature Color Legend
              </h3>

              <div
                style={{
                  height: '15px',
                  borderRadius: '20px',
                  background:
                    'linear-gradient(to right, #2563EB, #06B6D4, #22C55E, #EAB308, #EF4444)',
                }}
              />

              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginTop: '8px',
                  fontSize: '11px',
                }}
              >
                <span>20°C Blue</span>
                <span>40°C Cyan</span>
                <span>60°C Green</span>
                <span>80°C Yellow</span>
                <span>100°C Red</span>
              </div>

            </div>

          </section>

          {/* Simulation Controls */}
          <section className="bottom-grid">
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
