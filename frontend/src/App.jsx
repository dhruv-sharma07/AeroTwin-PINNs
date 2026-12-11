
import './App.css'
import TurbineScene from './components/TurbineScene'

function App() {
  return (
    <div className="app-container">
      <div className="dashboard-layout">

        <aside className="sidebar">
          <div className="brand">
            AeroTwin<span>-PINNs</span>
          </div>

          <div className="brand-subtitle">
            DIGITAL TWIN PLATFORM
          </div>

          <div className="nav-label">WORKSPACE</div>
          <div className="nav-item active">◈ &nbsp; Dashboard</div>
          <div className="nav-item">◉ &nbsp; 3D Visualization</div>
          <div className="nav-item">◷ &nbsp; Simulation</div>
          <div className="nav-item">◫ &nbsp; Analytics</div>

          <div className="nav-label">PROJECT</div>
          <div className="nav-item">◈ &nbsp; Model Information</div>
          <div className="nav-item">⚙ &nbsp; Settings</div>
        </aside>

        <main className="main-content">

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
                <div className="metric-value">--</div>
                <div className="metric-description">
                  Awaiting simulation data
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-label">TEMPERATURE</div>
                <div className="metric-value">--</div>
                <div className="metric-description">
                  Awaiting model output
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

          <section className="visualization-panel">
            <h2 className="section-title">
              3D Turbine Visualization
            </h2>

            <div className="visualization-placeholder">
              <TurbineScene />
            </div>

            <p className="metric-description">
              Drag to rotate · Scroll to zoom · Right-click to pan
            </p>
          </section>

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
              <h2 className="section-title">
                Simulation Controls
              </h2>

              <p>
                Time controls, simulation playback and model
                parameters will be added in upcoming stages.
              </p>
            </div>

          </section>

        </main>
      </div>
    </div>
  )
}

export default App
