const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

async function getJson(path, signal) {
  const response = await fetch(`${API_BASE_URL}${path}`, { signal })
  if (!response.ok) {
    throw new Error(`Request failed (${response.status}): ${path}`)
  }
  return response.json()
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

export { API_BASE_URL }
