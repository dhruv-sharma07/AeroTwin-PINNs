function InverseSensorPanel({
  backendConnected,
  sensorsData,
  inverseResult,
  sampleLimit,
  loadingInverse,
  errorMessage,
  onSampleLimitChange,
  onRunInverse,
}) {
  const activeConductivity = inverseResult
    ? inverseResult.estimated_conductivity_w_mk
    : sensorsData?.estimated_conductivity_w_mk

  const avgTemp = inverseResult
    ? inverseResult.avg_temperature_c
    : sensorsData?.avg_temp_c

  return (
    <div className="simulation-controls">
      <div className="simulation-header">
        <div>
          <h3>Inverse Conductivity &amp; Sensors</h3>
          <p>
            {sensorsData
              ? `Source: ${sensorsData.source} (${sensorsData.returned_count}/${sensorsData.total_available} rows)`
              : 'Connect FastAPI backend to load sensor observations'}
          </p>
        </div>

        <span className={`simulation-status ${backendConnected ? 'running' : ''}`}>
          {backendConnected ? 'Live Data' : 'Offline'}
        </span>
      </div>

      <div className="simulation-time">
        <span>Estimated Conductivity (Inconel 718)</span>
        <strong>
          {activeConductivity !== undefined ? `${activeConductivity} W/m·K` : '--'}
        </strong>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: '10px',
          fontSize: '12px',
          color: '#cbd5e1',
        }}
      >
        <div>
          Avg Sensor Temp:{' '}
          <strong>{avgTemp !== undefined ? `${avgTemp} °C` : '--'}</strong>
        </div>
        <div>
          Temp Range:{' '}
          <strong>
            {sensorsData
              ? `${sensorsData.min_temp_c} – ${sensorsData.max_temp_c} °C`
              : '--'}
          </strong>
        </div>
      </div>

      <div className="simulation-speed">
        <label htmlFor="sensor-sample-limit">Sensor Sample Size</label>

        <select
          id="sensor-sample-limit"
          value={sampleLimit}
          onChange={(event) => onSampleLimitChange(Number(event.target.value))}
          disabled={!backendConnected}
        >
          <option value="10">10 samples</option>
          <option value="20">20 samples</option>
          <option value="50">50 samples</option>
          <option value="100">100 samples</option>
        </select>
      </div>

      <div className="simulation-actions">
        <button
          type="button"
          className="simulation-button play-button"
          onClick={onRunInverse}
          disabled={!backendConnected || !sensorsData || loadingInverse}
        >
          {loadingInverse ? 'Estimating...' : 'Run Inverse Estimate'}
        </button>
      </div>

      {errorMessage && (
        <p style={{ margin: 0, color: '#fca5a5', fontSize: '12px' }}>
          {errorMessage}
        </p>
      )}

      {inverseResult && (
        <p style={{ margin: 0, fontSize: '12px', color: '#94a3b8' }}>
          {inverseResult.within_validated_range
            ? `Validated within ${inverseResult.validated_range_c[0]}–${inverseResult.validated_range_c[1]} °C (${inverseResult.mode})`
            : `Outside validated range (${inverseResult.mode})`}
        </p>
      )}
    </div>
  )
}

export default InverseSensorPanel
