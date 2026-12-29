
import { useEffect, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Environment } from '@react-three/drei'
import { getTemperatureColor } from '../utils/temperatureColor'

// Keep regional temperatures within the supported range.
function getPartTemperature(baseTemperature, offset = 0) {
  return Math.max(20, Math.min(100, baseTemperature + offset))
}

function Turbine({
  isPlaying,
  speed,
  resetSignal,
  temperature,
  regions = null,
  minTemp = 20,
  maxTemp = 100,
  timelineFrame = null,
}) {
  const rotorRef = useRef()

  const casingTemp = regions ? regions.main_casing : temperature
  const frontRingTemp = regions
    ? regions.front_ring
    : getPartTemperature(temperature, -12)
  const rearRingTemp = regions
    ? regions.rear_ring
    : getPartTemperature(temperature, 10)
  const shaftTemp = regions
    ? regions.central_shaft
    : getPartTemperature(temperature, -8)
  const hubTemp = regions
    ? regions.rotor_hub
    : getPartTemperature(temperature, 5)
  const bladesBaseTemp = regions ? regions.rotor_blades : temperature

  // Backend timeline temperatures are in Kelvin.
  const frameMinTemp = timelineFrame?.min_temp ?? 300
  const frameMaxTemp = timelineFrame?.max_temp ?? 750

  // Use the backend average temperature when timeline data is available.
  const bladeBaseTemperature = timelineFrame
    ? timelineFrame.avg_temp
    : bladesBaseTemp

  const bladeMinTemp = timelineFrame ? frameMinTemp : minTemp
  const bladeMaxTemp = timelineFrame ? frameMaxTemp : maxTemp

  const casingColor = getTemperatureColor(
    casingTemp,
    minTemp,
    maxTemp
  )
  const frontRingColor = getTemperatureColor(
    frontRingTemp,
    minTemp,
    maxTemp
  )
  const rearRingColor = getTemperatureColor(
    rearRingTemp,
    minTemp,
    maxTemp
  )
  const shaftColor = getTemperatureColor(
    shaftTemp,
    minTemp,
    maxTemp
  )
  const hubColor = getTemperatureColor(
    hubTemp,
    minTemp,
    maxTemp
  )

  // Animate the rotor while the simulation is playing.
  useFrame((_, delta) => {
    if (isPlaying && rotorRef.current) {
      rotorRef.current.rotation.y += delta * 2 * speed
    }
  })

  // Reset rotor position.
  useEffect(() => {
    if (rotorRef.current) {
      rotorRef.current.rotation.y = 0
    }
  }, [resetSignal])

  return (
    <group rotation={[0, 0, Math.PI / 2]}>
      {/* Main turbine casing */}
      <mesh>
        <cylinderGeometry args={[1.5, 1.5, 3.5, 64]} />
        <meshStandardMaterial
          color={casingColor}
          metalness={0.8}
          roughness={0.3}
        />
      </mesh>

      {/* Front casing ring */}
      <mesh position={[0, -1.78, 0]}>
        <torusGeometry args={[1.5, 0.14, 16, 64]} />
        <meshStandardMaterial
          color={frontRingColor}
          metalness={0.8}
          roughness={0.2}
        />
      </mesh>

      {/* Rear casing ring */}
      <mesh position={[0, 1.78, 0]}>
        <torusGeometry args={[1.5, 0.14, 16, 64]} />
        <meshStandardMaterial
          color={rearRingColor}
          metalness={0.8}
          roughness={0.2}
        />
      </mesh>

      {/* Inner front rim */}
      <mesh position={[0, -1.79, 0]}>
        <torusGeometry args={[1.25, 0.045, 12, 64]} />
        <meshStandardMaterial
          color="#cbd5e1"
          metalness={0.9}
          roughness={0.2}
        />
      </mesh>

      {/* Casing bolts */}
      {[-1.86, 1.86].map((yPosition, sideIndex) =>
        Array.from({ length: 12 }).map((_, index) => {
          const angle = (index / 12) * Math.PI * 2

          return (
            <mesh
              key={`${sideIndex}-${index}`}
              position={[
                Math.cos(angle) * 1.36,
                yPosition,
                Math.sin(angle) * 1.36,
              ]}
            >
              <sphereGeometry args={[0.055, 12, 12]} />
              <meshStandardMaterial
                color="#e2e8f0"
                metalness={0.9}
                roughness={0.2}
              />
            </mesh>
          )
        })
      )}

      {/* Rotating rotor assembly */}
      <group ref={rotorRef} position={[0, -1.95, 0]}>
        {/* Rotor hub */}
        <mesh>
          <cylinderGeometry args={[0.34, 0.34, 0.38, 40]} />
          <meshStandardMaterial
            color={hubColor}
            metalness={0.9}
            roughness={0.2}
          />
        </mesh>

        <mesh position={[0, -0.21, 0]}>
          <cylinderGeometry args={[0.2, 0.2, 0.08, 32]} />
          <meshStandardMaterial
            color={rearRingColor}
            metalness={0.8}
            roughness={0.2}
          />
        </mesh>

        {/* Twelve rotor blades with dynamic timeline temperatures */}
        {Array.from({ length: 12 }).map((_, index) => {
          const angle = (index / 12) * Math.PI * 2

          const bladeTemperatureOffset =
            Math.sin(angle) * (regions ? 12 : 20)

          // Timeline temperature takes priority when available.
          const bladeTemperature = timelineFrame
            ? Math.max(
                frameMinTemp,
                Math.min(
                  frameMaxTemp,
                  bladeBaseTemperature + bladeTemperatureOffset
                )
              )
            : regions
              ? Math.max(
                  minTemp,
                  Math.min(
                    maxTemp,
                    bladeBaseTemperature + bladeTemperatureOffset
                  )
                )
              : getPartTemperature(
                  bladeBaseTemperature,
                  bladeTemperatureOffset
                )

          const bladeColor = getTemperatureColor(
            bladeTemperature,
            bladeMinTemp,
            bladeMaxTemp
          )

          const bladeTipTemperature = Math.min(
            bladeMaxTemp,
            bladeTemperature + 8
          )

          const bladeTipColor = getTemperatureColor(
            bladeTipTemperature,
            bladeMinTemp,
            bladeMaxTemp
          )

          return (
            <group
              key={index}
              position={[
                Math.cos(angle) * 0.62,
                0,
                Math.sin(angle) * 0.62,
              ]}
              rotation={[0, -angle, 0]}
            >
              {/* Main blade */}
              <mesh>
                <boxGeometry args={[0.16, 0.12, 0.95]} />
                <meshStandardMaterial
                  color={bladeColor}
                  metalness={0.75}
                  roughness={0.25}
                />
              </mesh>

              {/* Blade tip */}
              <mesh position={[0, 0, 0.43]}>
                <boxGeometry args={[0.18, 0.14, 0.12]} />
                <meshStandardMaterial
                  color={bladeTipColor}
                  metalness={0.85}
                  roughness={0.2}
                />
              </mesh>
            </group>
          )
        })}

        {/* Backend timeline temperature sample markers */}
        {timelineFrame?.points?.map((point, index) => {
          const pointColor = getTemperatureColor(
            point.temperature,
            frameMinTemp,
            frameMaxTemp
          )

          return (
            <mesh
              key={`timeline-point-${index}`}
              position={[
                0.62 + point.x * 0.12,
                point.y * 0.15,
                point.z * 0.45,
              ]}
            >
              <sphereGeometry args={[0.035, 12, 12]} />
              <meshStandardMaterial
                color={pointColor}
                emissive={pointColor}
                emissiveIntensity={0.25}
              />
            </mesh>
          )
        })}
      </group>

      {/* Central shaft */}
      <mesh>
        <cylinderGeometry args={[0.18, 0.18, 4.5, 40]} />
        <meshStandardMaterial
          color={shaftColor}
          metalness={0.9}
          roughness={0.2}
        />
      </mesh>

      {/* Shaft end details */}
      <mesh position={[0, 2.28, 0]}>
        <cylinderGeometry args={[0.24, 0.24, 0.12, 32]} />
        <meshStandardMaterial
          color={hubColor}
          metalness={0.9}
          roughness={0.2}
        />
      </mesh>

      <mesh position={[0, -2.28, 0]}>
        <cylinderGeometry args={[0.24, 0.24, 0.12, 32]} />
        <meshStandardMaterial
          color={hubColor}
          metalness={0.9}
          roughness={0.2}
        />
      </mesh>
    </group>
  )
}

function TurbineScene({
  isPlaying,
  speed,
  resetSignal,
  temperature = 60,
  regions = null,
  minTemp = 20,
  maxTemp = 100,
  timelineFrame = null,
}) {
  return (
    <Canvas
      camera={{ position: [5, 4, 6], fov: 45 }}
      style={{ width: '100%', height: '100%' }}
    >
      <ambientLight intensity={1.2} />
      <directionalLight position={[5, 8, 5]} intensity={2} />
      <pointLight
        position={[-5, -3, -5]}
        intensity={1}
        color="#38bdf8"
      />

      <Turbine
        isPlaying={isPlaying}
        speed={speed}
        resetSignal={resetSignal}
        temperature={temperature}
        regions={regions}
        minTemp={minTemp}
        maxTemp={maxTemp}
        timelineFrame={timelineFrame}
      />

      <Environment preset="city" />

      <OrbitControls
        makeDefault
        target={[0, 0, 0]}
        enablePan
        enableZoom
        enableRotate
        enableDamping
        dampingFactor={0.05}
        rotateSpeed={0.7}
        zoomSpeed={0.8}
        minDistance={4}
        maxDistance={10}
        minPolarAngle={Math.PI / 4}
        maxPolarAngle={(Math.PI * 3) / 4}
      />
    </Canvas>
  )
}

export default TurbineScene
