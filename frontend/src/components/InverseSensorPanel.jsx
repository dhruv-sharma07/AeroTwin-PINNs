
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
  const conductivity =
    inverseResult?.estimated_conductivity_w_mk ??
    sensorsData?.estimated_conductivity_w_mk

  const avgTemp =
    inverseResult?.avg_temperature_c ??
    sensorsData?.avg_temp_c

  const minTemp = sensorsData?.min_temp_c
  const maxTemp = sensorsData?.max_temp_c

  const sampleCount =
    inverseResult?.sample_count ??
    sensorsData?.returned_count

  const validatedRange = inverseResult?.validated_range_c

  const hasResult = inverseResult !== null

  return (
    <div className="simulation-controls inverse-panel">
      <div className="simulation-header">
        <div>
          <h3>Inverse Conductivity Estimation</h3>
          <p>
            Estimate material thermal conductivity using sensor observations.
          </p>
        </div>

        <span
          className={`simulation-status ${
            backendConnected ? 'running' : ''
          }`}
        >
          {backendConnected ? 'Live Data' : 'Offline'}
        </span>
      </div>

      <div className="inverse-result-card">
        <span className="inverse-result-label">
          Estimated Thermal Conductivity
        </span>

        <strong className="inverse-result-value">
          {conductivity != null
            ? `${Number(conductivity).toFixed(3)} W/m·K`
            : '--'}
        </strong>

        <span className="inverse-material">
          Material: {inverseResult?.material ?? 'Inconel 718'}
        </span>

        {hasResult && (
          <span
            className={`inverse-validation ${
              inverseResult.within_validated_range
                ? 'validation-success'
                : 'validation-warning'
            }`}
          >
            {inverseResult.within_validated_range
              ? 'Within validated temperature range'
              : 'Outside validated temperature range'}
          </span>
        )}
      </div>

      <div className="inverse-stats-grid">
        <div className="inverse-stat">
          <span>Average Temperature</span>
          <strong>
            {avgTemp != null
              ? `${Number(avgTemp).toFixed(2)} °C`
              : '--'}
          </strong>
        </div>

        <div className="inverse-stat">
          <span>Sensor Samples</span>
          <strong>{sampleCount ?? '--'}</strong>
        </div>

        <div className="inverse-stat">
          <span>Minimum Temperature</span>
          <strong>
            {minTemp != null
              ? `${Number(minTemp).toFixed(2)} °C`
              : '--'}
          </strong>
        </div>

        <div className="inverse-stat">
          <span>Maximum Temperature</span>
          <strong>
            {maxTemp != null
              ? `${Number(maxTemp).toFixed(2)} °C`
              : '--'}
          </strong>
        </div>
      </div>

      {validatedRange && (
        <div className="inverse-range">
          <span>Validated Temperature Range</span>
          <strong>
            {validatedRange[0]} – {validatedRange[1]} °C
          </strong>
        </div>
      )}

      <div className="simulation-speed">
        <label htmlFor="sensor-sample-limit">
          Sensor Sample Size
        </label>

        <select
          id="sensor-sample-limit"
          value={sampleLimit}
          onChange={(event) =>
            onSampleLimitChange(Number(event.target.value))
          }
          disabled={!backendConnected || loadingInverse}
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
          disabled={
            !backendConnected ||
            !sensorsData?.samples?.length ||
            loadingInverse
          }
        >
          {loadingInverse
            ? 'Estimating...'
            : 'Run Inverse Estimate'}
        </button>
      </div>

      {loadingInverse && (
        <p className="inverse-loading">
          Processing sensor observations...
        </p>
      )}

      {errorMessage && (
        <p className="inverse-error">
          {errorMessage}
        </p>
      )}

      {hasResult && (
        <div className="inverse-mode">
          <strong>Estimation Mode:</strong>{' '}
          {inverseResult.mode}

          {inverseResult.is_placeholder && (
            <p>
              This is a baseline table-interpolation estimate.
              It is not yet a trained PINN inverse prediction.
            </p>
          )}
        </div>
      )}

      {!hasResult && conductivity != null && (
        <p className="inverse-initial-note">
          Showing the baseline conductivity value supplied with the sensor data.
          Run inverse estimation to obtain a new result.
        </p>
      )}
    </div>
  )
}

export default InverseSensorPanel
