
import { useEffect, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Environment } from '@react-three/drei'

function Turbine({ isPlaying, speed, resetSignal }) {
  const rotorRef = useRef()

  // Rotate the rotor while the simulation is playing.
  useFrame((_, delta) => {
    if (isPlaying && rotorRef.current) {
      rotorRef.current.rotation.y += delta * 2 * speed
    }
  })

  // Return the rotor to its starting position when Reset is clicked.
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
        <meshStandardMaterial color="#64748b" metalness={0.7} roughness={0.3} />
      </mesh>

      {/* Front casing ring */}
      <mesh position={[0, -1.78, 0]}>
        <torusGeometry args={[1.5, 0.12, 16, 64]} />
        <meshStandardMaterial color="#38bdf8" metalness={0.7} roughness={0.25} />
      </mesh>

      {/* Rear casing ring */}
      <mesh position={[0, 1.78, 0]}>
        <torusGeometry args={[1.5, 0.12, 16, 64]} />
        <meshStandardMaterial color="#38bdf8" metalness={0.7} roughness={0.25} />
      </mesh>

      {/* Rotating rotor: hub and blades */}
      <group ref={rotorRef} position={[0, -1.95, 0]}>
        <mesh>
          <cylinderGeometry args={[0.28, 0.28, 0.3, 32]} />
          <meshStandardMaterial color="#e2e8f0" metalness={0.8} roughness={0.2} />
        </mesh>

        {Array.from({ length: 10 }).map((_, index) => {
          const angle = (index / 10) * Math.PI * 2

          return (
            <mesh
              key={index}
              position={[
                Math.cos(angle) * 0.55,
                0,
                Math.sin(angle) * 0.55,
              ]}
              rotation={[0, -angle, 0]}
            >
              <boxGeometry args={[0.12, 0.12, 0.85]} />
              <meshStandardMaterial
                color="#38bdf8"
                metalness={0.65}
                roughness={0.3}
              />
            </mesh>
          )
        })}
      </group>

      {/* Central shaft */}
      <mesh position={[0, 0, 0]}>
        <cylinderGeometry args={[0.18, 0.18, 4.5, 32]} />
        <meshStandardMaterial color="#94a3b8" metalness={0.8} roughness={0.2} />
      </mesh>
    </group>
  )
}

function TurbineScene({ isPlaying, speed, resetSignal }) {
  return (
    <Canvas
      camera={{ position: [5, 4, 6], fov: 45 }}
      style={{ width: '100%', height: '100%' }}
    >
      <ambientLight intensity={1.2} />
      <directionalLight position={[5, 8, 5]} intensity={2} />
      <pointLight position={[-5, -3, -5]} intensity={1} color="#38bdf8" />

      <Turbine
        isPlaying={isPlaying}
        speed={speed}
        resetSignal={resetSignal}
      />

      <Environment preset="city" />

      <OrbitControls
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        minDistance={3}
        maxDistance={12}
      />
    </Canvas>
  )
}

export default TurbineScene
