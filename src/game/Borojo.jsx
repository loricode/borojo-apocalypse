

import { useRef, useState } from "react";
import { useFrame } from "@react-three/fiber";

export default function Borojo({
  position,
  controls,
  onCollect,
  onPass
}) {
  const fruit = useRef();
  const collected = useRef(false);
  const [visible, setVisible] = useState(true);

  useFrame((_, delta) => {
    if (!fruit.current || collected.current) return;

    const game = controls.current;

    // Movimiento hacia el vehículo
    fruit.current.position.z +=
      (game.speed || 18) * delta;

    // Animación
    fruit.current.rotation.y += delta * 2;

    fruit.current.position.y =
      position[1] +
      Math.sin(performance.now() * 0.002) * 0.12;

    // Distancia respecto al vehículo
    const dx = Math.abs(
      fruit.current.position.x - (game.carX || 0)
    );

    const dz = Math.abs(
      fruit.current.position.z
    );

    // Recoger borojo
    if (dx < 1.5 && dz < 1.8) {
      collected.current = true;

      setVisible(false);

      onCollect?.();

      return;
    }

    // Borojo que pasa de largo
    if (fruit.current.position.z > 15) {
      collected.current = true;

      setVisible(false);

      onPass?.();
    }
  });

  if (!visible) return null;

  return (
    <group ref={fruit} position={position}>

      <mesh>
        <sphereGeometry args={[0.48, 24, 24]} />
        <meshStandardMaterial
          color="#542080"
          roughness={0.3}
          metalness={0.35}
          emissive="#7d00ff"
          emissiveIntensity={2}
        />
      </mesh>

      <mesh scale={0.65}>
        <sphereGeometry args={[0.4, 20, 20]} />
        <meshStandardMaterial
          color="#d000ff"
          emissive="#bd00ff"
          emissiveIntensity={4}
          toneMapped={false}
        />
      </mesh>

      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[0.68, 0.035, 10, 32]} />
        <meshStandardMaterial
          color="#00eeff"
          emissive="#00ccff"
          emissiveIntensity={5}
          toneMapped={false}
        />
      </mesh>

      {[-1, 1].map(s => (
        <mesh
          key={s}
          position={[s * 0.18, 0.42, 0]}
          rotation={[0, 0, s * 0.5]}
        >
          <coneGeometry args={[0.13, 0.45, 8]} />
          <meshStandardMaterial color="#21e66b" />
        </mesh>
      ))}

      <pointLight
        color="#b000ff"
        intensity={2}
        distance={5}
      />

    </group>
  );
}



// import { useRef } from "react";
// import { useFrame } from "@react-three/fiber";

// export default function Borojo({ position = [0, 1, -30] }) {
//   const fruit = useRef();
//   const glow = useRef();

//   useFrame((state, delta) => {
//     if (!fruit.current) return;

//     fruit.current.rotation.y += delta * 1.5;

//     fruit.current.position.y =
//       position[1] +
//       Math.sin(state.clock.elapsedTime * 2.5) * 0.2;

//     if (glow.current) {
//       glow.current.rotation.z += delta;
//     }
//   });

//   return (
//     <group position={position}>
//       <mesh ref={fruit}>
//         <icosahedronGeometry args={[0.65, 2]} />
//         <meshStandardMaterial
//           color="#9d35ff"
//           emissive="#7b00ff"
//           emissiveIntensity={2.5}
//           roughness={0.25}
//         />
//       </mesh>

//       <mesh ref={glow}>
//         <torusGeometry args={[1, 0.035, 12, 64]} />
//         <meshStandardMaterial
//           color="#ff9d00"
//           emissive="#ff6a00"
//           emissiveIntensity={4}
//         />
//       </mesh>

//       <pointLight
//         color="#b000ff"
//         intensity={8}
//         distance={5}
//       />
//     </group>
//   );
// }
