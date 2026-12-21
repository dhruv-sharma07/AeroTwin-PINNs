
export const MIN_TEMPERATURE = 20
export const MAX_TEMPERATURE = 100

// Temperature-to-color reference points.
export const TEMPERATURE_COLOR_STOPS = [
  { temperature: 20, color: '#2563EB' },
  { temperature: 40, color: '#06B6D4' },
  { temperature: 60, color: '#22C55E' },
  { temperature: 80, color: '#EAB308' },
  { temperature: 100, color: '#EF4444' },
]

// Convert a hexadecimal color into RGB values.
function hexToRgb(hex) {
  const normalized = hex.replace('#', '')

  return {
    r: parseInt(normalized.slice(0, 2), 16),
    g: parseInt(normalized.slice(2, 4), 16),
    b: parseInt(normalized.slice(4, 6), 16),
  }
}

// Convert RGB values into a hexadecimal color.
function rgbToHex({ r, g, b }) {
  const toHex = (value) =>
    Math.round(value).toString(16).padStart(2, '0')

  return `#${toHex(r)}${toHex(g)}${toHex(b)}`.toUpperCase()
}

// Find the color corresponding to a temperature within [minTemp, maxTemp].
export function getTemperatureColor(
  temperature,
  minTemp = MIN_TEMPERATURE,
  maxTemp = MAX_TEMPERATURE
) {
  if (!Number.isFinite(temperature)) {
    throw new TypeError('Temperature must be a valid number.')
  }

  // Normalize arbitrary ranges onto the [MIN_TEMPERATURE, MAX_TEMPERATURE] color stops.
  const span = maxTemp > minTemp ? maxTemp - minTemp : 1
  const normalized =
    MIN_TEMPERATURE +
    ((temperature - minTemp) / span) * (MAX_TEMPERATURE - MIN_TEMPERATURE)

  // Keep values within the supported color stop range.
  const clampedTemperature = Math.max(
    MIN_TEMPERATURE,
    Math.min(MAX_TEMPERATURE, normalized)
  )

  // Find the two surrounding color stops.
  for (let i = 0; i < TEMPERATURE_COLOR_STOPS.length - 1; i++) {
    const lower = TEMPERATURE_COLOR_STOPS[i]
    const upper = TEMPERATURE_COLOR_STOPS[i + 1]

    if (
      clampedTemperature >= lower.temperature &&
      clampedTemperature <= upper.temperature
    ) {
      const lowerRgb = hexToRgb(lower.color)
      const upperRgb = hexToRgb(upper.color)

      const ratio =
        (clampedTemperature - lower.temperature) /
        (upper.temperature - lower.temperature)

      // Interpolate each RGB channel for a smooth transition.
      const interpolatedColor = {
        r: lowerRgb.r + (upperRgb.r - lowerRgb.r) * ratio,
        g: lowerRgb.g + (upperRgb.g - lowerRgb.g) * ratio,
        b: lowerRgb.b + (upperRgb.b - lowerRgb.b) * ratio,
      }

      return rgbToHex(interpolatedColor)
    }
  }

  return TEMPERATURE_COLOR_STOPS[
    TEMPERATURE_COLOR_STOPS.length - 1
  ].color
}
