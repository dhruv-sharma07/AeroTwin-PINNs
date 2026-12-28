import { useEffect, useState } from 'react'
import './App.css'
import TurbineScene from './components/TurbineScene'
import SimulationControls from './components/SimulationControls'
import InverseSensorPanel from './components/InverseSensorPanel'
import {
  estimateConductivity,
  fetchAlerts,
  fetchBenchmarks,
  fetchModelInfo,
  fetchRegions,
  fetchSensors,
} from './services/api'
import {
  getTemperatureColor,
  MIN_TEMPERATURE,
  MAX_TEMPERATURE,
} from './utils/temperatureColor'

const SIMULATION_DURATION = 60
const LIVE_MIN_TEMP = 100
const LIVE_MAX_TEMP = 460

function clampTemperature(value) {
  return Math.max(MIN_TEMPERATURE, Math.min(MAX_TEMPERATURE, value))
}

function App() {
  const [simulationTime, setSimulationTime] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)
  const [speed, setSpeed] = useState(1)
  const [resetSignal, setResetSignal] = useState(0)
  const [temperature, setTemperature] = useState(60)

  const [backendConnected, setBackendConnected] = useState(false)
  const [useLiveBackend, setUseLiveBackend] = useState(false)
  const [modelInfo, setModelInfo] = useState(null)
  const [benchmarks, setBenchmarks] = useState(null)
  const [liveRegions, setLiveRegions] = useState(null)
  const [alertInfo, setAlertInfo] = useState(null)
  const [sampleLimit, setSampleLimit] = useState(20)
  const [sensorsData, setSensorsData] = useState(null)
  const [inverseResult, setInverseResult] = useState(null)
  const [loadingInverse, setLoadingInverse] = useState(false)
  const [inverseError, setInverseError] = useState('')

  const isLiveMode = backendConnected && useLiveBackend && liveRegions !== null
  const rangeMin = isLiveMode ? LIVE_MIN_TEMP : MIN_TEMPERATURE
  const rangeMax = isLiveMode ? LIVE_MAX_TEMP : MAX_TEMPERATURE

  const displayTemp = isLiveMode ? liveRegions.main_casing : temperature
  const temperatureColor = getTemperatureColor(displayTemp, rangeMin, rangeMax)

  // Build regional readings from live backend output or fallback demo slider.
  const regionalTemperatures = isLiveMode
    ? [
        { name: 'Main Casing', value: liveRegions.main_casing },
        { name: 'Front Ring', value: liveRegions.front_ring },
        { name: 'Rear Ring', value: liveRegions.rear_ring },
        { name: 'Rotor Hub', value: liveRegions.rotor_hub },
        { name: 'Rotor Blades', value: liveRegions.rotor_blades },
        { name: 'Central Shaft', value: liveRegions.central_shaft },
      ]
    : [
        { name: 'Main Casing', value: temperature },
        { name: 'Front Ring', value: clampTemperature(temperature - 12) },
        { name: 'Rear Ring', value: clampTemperature(temperature + 10) },
        { name: 'Rotor Hub', value: clampTemperature(temperature + 5) },
        { name: 'Rotor Blades', value: clampTemperature(temperature + 20) },
        { name: 'Central Shaft', value: clampTemperature(temperature - 8) },
      ]

  // Check if FastAPI backend is reachable on startup.
  useEffect(() => {
    const controller = new AbortController()
    async function loadBackendMeta() {
      try {
        const [info, bench] = await Promise.all([
          fetchModelInfo(controller.signal),
          fetchBenchmarks(100, controller.signal),
        ])
        setModelInfo(info)
        setBenchmarks(bench)
        setBackendConnected(true)
        setUseLiveBackend(true)
      } catch {
        setBackendConnected(false)
      }
    }
    loadBackendMeta()
    return () => controller.abort()
  }, [])

  // Query live regional temperatures and safety alerts when simulationTime updates.
  const queryTime = Math.round(simulationTime * 2) / 2
  useEffect(() => {
    if (!backendConnected || !useLiveBackend) {
      return
    }
    const controller = new AbortController()
    async function syncSimulation() {
      try {
        const [regionRes, alertRes] = await Promise.all([
          fetchRegions(queryTime, 'C', controller.signal),
          fetchAlerts(queryTime, 30, controller.signal),
        ])
        setLiveRegions(regionRes.regions)
        setAlertInfo(alertRes)
      } catch {
        // Ignore aborted requests during fast playback or fallback silently.
      }
    }
    syncSimulation()
    return () => controller.abort()
  }, [backendConnected, useLiveBackend, queryTime])

  // Load observed sensor readings when backend is online or sample size changes.
  useEffect(() => {
    if (!backendConnected) {
      return
    }
    const controller = new AbortController()
    async function loadSensors() {
      try {
        const res = await fetchSensors(sampleLimit, controller.signal)
        setSensorsData(res)
        setInverseResult(null)
        setInverseError('')
      } catch {
        // Keep last loaded readings if request aborts or temporarily fails.
      }
    }
    loadSensors()
    return () => controller.abort()
  }, [backendConnected, sampleLimit])

  const handleRunInverse = async () => {
    if (!sensorsData?.samples?.length) {
      return
    }
    setLoadingInverse(true)
    setInverseError('')
    try {
      const res = await estimateConductivity(sensorsData.samples)
      setInverseResult(res)
    } catch {
      setInverseError('Could not run inverse conductivity estimate.')
    } finally {
      setLoadingInverse(false)
    }
  }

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
    setUseLiveBackend(false)
    setTemperature(Number(event.target.value))
  }

  const accuracyCardValue = benchmarks
    ? benchmarks.accuracy_r2 !== null
      ? `${(benchmarks.accuracy_r2 * 100).toFixed(1)}%`
      : `${benchmarks.inference_ms} ms`
    : '--'

  const accuracyCardNote = benchmarks
    ? benchmarks.validation_status === 'pending_full_metrics'
      ? `Live latency (${benchmarks.material.name})`
      : 'PINN validation R²'
    : 'Awaiting validation results'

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

            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              {backendConnected && (
                <button
                  type="button"
                  onClick={() => setUseLiveBackend((prev) => !prev)}
                  style={{
                    padding: '6px 12px',
                    borderRadius: '8px',
                    border: '1px solid #475569',
                    background: '#1e293b',
                    color: '#e2e8f0',
                    fontSize: '12px',
                    cursor: 'pointer',
                  }}
                >
                  {useLiveBackend ? 'Mode: Live Backend' : 'Mode: Demo Slider'}
                </button>
              )}

              <div className="status">
                {backendConnected ? '● Backend Connected' : '● System Ready (Demo)'}
              </div>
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
                <div className="metric-value">
                  {modelInfo ? modelInfo.status : 'Ready'}
                </div>
                <div className="metric-description">
                  {modelInfo
                    ? `${modelInfo.mode} · ${benchmarks?.material?.name ?? 'Inconel 718'}`
                    : 'Frontend initialized'}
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
                  {displayTemp} °C
                </div>
                <div className="metric-description">
                  {isLiveMode && alertInfo
                    ? `Alert: ${alertInfo.status}`
                    : 'Demo temperature'}
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-label">MODEL ACCURACY</div>
                <div className="metric-value">{accuracyCardValue}</div>
                <div className="metric-description">{accuracyCardNote}</div>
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
                temperature={displayTemp}
                regions={isLiveMode ? liveRegions : null}
                minTemp={rangeMin}
                maxTemp={rangeMax}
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
                {isLiveMode
                  ? 'Live regional readings from FastAPI backend'
                  : 'Regional temperature readings'}
              </p>

              <div style={{ marginTop: '22px' }}>
                {regionalTemperatures.map((region) => {
                  const color = getTemperatureColor(
                    region.value,
                    rangeMin,
                    rangeMax
                  )

                  const rawPercent =
                    ((region.value - rangeMin) / (rangeMax - rangeMin)) * 100
                  const percentage = Math.max(0, Math.min(100, rawPercent))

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
                {isLiveMode && alertInfo
                  ? alertInfo.message
                  : 'Regional values are illustrative demo data.'}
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
                    {displayTemp} °C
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
                <span>{rangeMin}°C Blue</span>
                <span>{Math.round(rangeMin + (rangeMax - rangeMin) * 0.25)}°C Cyan</span>
                <span>{Math.round(rangeMin + (rangeMax - rangeMin) * 0.5)}°C Green</span>
                <span>{Math.round(rangeMin + (rangeMax - rangeMin) * 0.75)}°C Yellow</span>
                <span>{rangeMax}°C Red</span>
              </div>

            </div>

          </section>

          {/* Simulation Controls & Inverse Sensor Panel */}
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

            <div className="info-panel">
              <InverseSensorPanel
                backendConnected={backendConnected}
                sensorsData={sensorsData}
                inverseResult={inverseResult}
                sampleLimit={sampleLimit}
                loadingInverse={loadingInverse}
                errorMessage={inverseError}
                onSampleLimitChange={setSampleLimit}
                onRunInverse={handleRunInverse}
              />
            </div>
          </section>

        </main>
      </div>
    </div>
  )
}

export default App
