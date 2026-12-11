
import { Canvas } from '@react-three/fiber'
import { OrbitControls, Environment } from '@react-three/drei'

function Turbine() {
  return (
    <group rotation={[0, 0, Math.PI / 2]}>

      {/* Main turbine casing */}
      <mesh>
        <cylinderGeometry args={[0.85, 0.85, 3.5, 48]} />
        <meshStandardMaterial
          color="#64748b"
          metalness={0.8}
          roughness={0.3}
        />
      </mesh>

      {/* Front inlet ring */}
      <mesh position={[0, -1.78, 0]}>
        <torusGeometry args={[0.85, 0.12, 16, 64]} />
        <meshStandardMaterial
          color="#38bdf8"
          metalness={0.8}
          roughness={0.25}
        />
      </mesh>

      {/* Rear outlet ring */}
      <mesh position={[0, 1.78, 0]}>
        <torusGeometry args={[0.85, 0.12, 16, 64]} />
        <meshStandardMaterial
          color="#94a3b8"
          metalness={0.8}
          roughness={0.3}
        />
      </mesh>

      {/* Front rotor hub */}
      <mesh position={[0, -1.95, 0]}>
        <cylinderGeometry args={[0.28, 0.28, 0.25, 32]} />
        <meshStandardMaterial
          color="#38bdf8"
          metalness={0.9}
          roughness={0.2}
        />
      </mesh>

      {/* Rotor blades */}
      {Array.from({ length: 10 }).map((_, index) => {
        const angle = (index / 10) * Math.PI * 2

        return (
          <mesh
            key={index}
            position={[
              Math.cos(angle) * 0.52,
              -1.94,
              Math.sin(angle) * 0.52,
            ]}
            rotation={[0, -angle, 0]}
          >
            <boxGeometry args={[0.12, 0.12, 0.75]} />
            <meshStandardMaterial
              color="#38bdf8"
              metalness={0.7}
              roughness={0.3}
            />
          </mesh>
        )
      })}

      {/* Central shaft */}
      <mesh position={[0, 0, 0]}>
        <cylinderGeometry args={[0.17, 0.17, 4.8, 32]} />
        <meshStandardMaterial
          color="#cbd5e1"
          metalness={0.95}
          roughness={0.2}
        />
      </mesh>

    </group>
  )
}

function TurbineScene() {
  return (
    <Canvas
      camera={{ position: [5, 4, 6], fov: 45 }}
      style={{ width: '100%', height: '100%' }}
    >
      <ambientLight intensity={1.2} />

      <directionalLight
        position={[5, 8, 5]}
        intensity={2}
      />

      <pointLight
        position={[-5, -3, -5]}
        intensity={1}
        color="#38bdf8"
      />

      <Turbine />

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
