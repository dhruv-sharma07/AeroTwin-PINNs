const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

async function requestJson(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, options)
  if (!response.ok) {
    throw new Error(`Request failed (${response.status}): ${path}`)
  }
  return response.json()
}

function getJson(path, signal) {
  return requestJson(path, { signal })
}

export function fetchModelInfo(signal) {
  return getJson('/api/v1/model-info', signal)
}

export function fetchBenchmarks(numPoints = 100, signal) {
  return getJson(`/api/v1/benchmarks?num_points=${numPoints}`, signal)
}

export function fetchRegions(t, unit = 'C', signal) {
  const clampedTime = Math.max(0, Math.min(60, Number(t) || 0))
  return getJson(
    `/api/v1/regions?t=${clampedTime.toFixed(1)}&unit=${unit}`,
    signal
  )
}

export function fetchAlerts(t, numPoints = 30, signal) {
  const clampedTime = Math.max(0, Math.min(60, Number(t) || 0))
  return getJson(
    `/api/v1/alerts?t=${clampedTime.toFixed(1)}&num_points=${numPoints}`,
    signal
  )
}

export function fetchSensors(limit = 20, signal) {
  const clampedLimit = Math.max(3, Math.min(100, Number(limit) || 20))
  return getJson(`/api/v1/sensors?limit=${clampedLimit}`, signal)
}

export function estimateConductivity(samples, signal) {
  return requestJson('/api/v1/inverse', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ samples }),
    signal,
  })
}

export { API_BASE_URL }
