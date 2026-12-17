
import { useEffect, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Environment } from '@react-three/drei'
import { getTemperatureColor } from '../utils/temperatureColor'

function Turbine({ isPlaying, speed, resetSignal, temperature }) {
  const rotorRef = useRef()

  // Get the casing color from the current temperature.
  const casingColor = getTemperatureColor(temperature)

  useFrame((_, delta) => {
    if (isPlaying && rotorRef.current) {
      rotorRef.current.rotation.y += delta * 2 * speed
    }
  })

  useEffect(() => {
    if (rotorRef.current) {
      rotorRef.current.rotation.y = 0
    }
  }, [resetSignal])

  return (
    <group rotation={[0, 0, Math.PI / 2]}>
      {/* Main turbine casing - temperature responsive */}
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
          color="#38bdf8"
          metalness={0.8}
          roughness={0.2}
        />
      </mesh>

      {/* Rear casing ring */}
      <mesh position={[0, 1.78, 0]}>
        <torusGeometry args={[1.5, 0.14, 16, 64]} />
        <meshStandardMaterial
          color="#38bdf8"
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
        <mesh>
          <cylinderGeometry args={[0.34, 0.34, 0.38, 40]} />
          <meshStandardMaterial
            color="#e2e8f0"
            metalness={0.9}
            roughness={0.2}
          />
        </mesh>

        <mesh position={[0, -0.21, 0]}>
          <cylinderGeometry args={[0.2, 0.2, 0.08, 32]} />
          <meshStandardMaterial
            color="#38bdf8"
            metalness={0.8}
            roughness={0.2}
          />
        </mesh>

        {/* Twelve rotor blades */}
        {Array.from({ length: 12 }).map((_, index) => {
          const angle = (index / 12) * Math.PI * 2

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
              <mesh>
                <boxGeometry args={[0.16, 0.12, 0.95]} />
                <meshStandardMaterial
                  color="#38bdf8"
                  metalness={0.75}
                  roughness={0.25}
                />
              </mesh>

              <mesh position={[0, 0, 0.43]}>
                <boxGeometry args={[0.18, 0.14, 0.12]} />
                <meshStandardMaterial
                  color="#e2e8f0"
                  metalness={0.85}
                  roughness={0.2}
                />
              </mesh>
            </group>
          )
        })}
      </group>

      {/* Central shaft */}
      <mesh>
        <cylinderGeometry args={[0.18, 0.18, 4.5, 40]} />
        <meshStandardMaterial
          color="#94a3b8"
          metalness={0.9}
          roughness={0.2}
        />
      </mesh>

      {/* Shaft end details */}
      <mesh position={[0, 2.28, 0]}>
        <cylinderGeometry args={[0.24, 0.24, 0.12, 32]} />
        <meshStandardMaterial
          color="#cbd5e1"
          metalness={0.9}
          roughness={0.2}
        />
      </mesh>

      <mesh position={[0, -2.28, 0]}>
        <cylinderGeometry args={[0.24, 0.24, 0.12, 32]} />
        <meshStandardMaterial
          color="#cbd5e1"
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
      />

      <Environment preset="city" />

      <OrbitControls
        makeDefault
        target={[0, 0, 0]}
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        enableDamping={true}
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
