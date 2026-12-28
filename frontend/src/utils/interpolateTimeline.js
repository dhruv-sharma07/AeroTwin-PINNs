/**
 * Interpolates a simulation frame between two backend timeline frames.
 *
 * The backend supplies discrete frames. This utility calculates
 * intermediate values for smoother slider playback.
 */
export function interpolateTimelineFrame(frames, currentTime) {
  if (!Array.isArray(frames) || frames.length === 0) {
    return null
  }

  if (frames.length === 1) {
    return frames[0]
  }

  const firstFrame = frames[0]
  const lastFrame = frames[frames.length - 1]

  if (currentTime <= firstFrame.t) {
    return firstFrame
  }

  if (currentTime >= lastFrame.t) {
    return lastFrame
  }

  const upperIndex = frames.findIndex(
    (frame) => frame.t >= currentTime
  )

  if (upperIndex <= 0) {
    return firstFrame
  }

  const lowerFrame = frames[upperIndex - 1]
  const upperFrame = frames[upperIndex]

  const timeDifference = upperFrame.t - lowerFrame.t

  if (timeDifference <= 0) {
    return lowerFrame
  }

  const progress =
    (currentTime - lowerFrame.t) / timeDifference

  const interpolateValue = (start, end) =>
    start + (end - start) * progress

  const lowerPoints = lowerFrame.points ?? []
  const upperPoints = upperFrame.points ?? []

  const points =
    lowerPoints.length === upperPoints.length
      ? lowerPoints.map((point, index) => {
          const nextPoint = upperPoints[index]

          return {
            x: interpolateValue(point.x, nextPoint.x),
            y: interpolateValue(point.y, nextPoint.y),
            z: interpolateValue(point.z, nextPoint.z),
            temperature: interpolateValue(
              point.temperature,
              nextPoint.temperature
            ),
          }
        })
      : lowerPoints

  return {
    ...lowerFrame,
    t: currentTime,
    min_temp: interpolateValue(
      lowerFrame.min_temp,
      upperFrame.min_temp
    ),
    max_temp: interpolateValue(
      lowerFrame.max_temp,
      upperFrame.max_temp
    ),
    avg_temp: interpolateValue(
      lowerFrame.avg_temp,
      upperFrame.avg_temp
    ),
    points,
  }
}