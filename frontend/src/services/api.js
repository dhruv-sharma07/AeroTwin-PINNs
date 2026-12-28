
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

export function fetchSimulationTimeline(
  steps = 11,
  numPoints = 30,
  tEnd = 10,
  signal
) {
  const clampedSteps = Math.max(2, Math.min(61, Number(steps) || 11))
  const clampedPoints = Math.max(5, Math.min(500, Number(numPoints) || 30))
  const clampedEnd = Math.max(0.1, Math.min(60, Number(tEnd) || 10))

  const params = new URLSearchParams({
    steps: String(clampedSteps),
    num_points: String(clampedPoints),
    t_end: clampedEnd.toFixed(1),
  })

  return getJson(
    `/api/v1/simulate-timeline?${params.toString()}`,
    signal
  )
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
