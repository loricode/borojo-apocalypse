
import { useRef, useMemo } from "react";
import { useFrame } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import { SkeletonUtils } from "three-stdlib";

export default function Car({ controls }) {
  const car = useRef();

  const { scene } = useGLTF(
    "/models/VELOCITY_P01.glb"
  );

  const model = useMemo(
    () => SkeletonUtils.clone(scene),
    [scene]
  );

  useFrame((_, delta) => {
    if (!car.current || !controls.current) return;

    const game = controls.current;

    if (game.hitTimer > 0) {
      game.hitTimer = Math.max(0, game.hitTimer - delta);
    }

    if (game.boost > 0) {
      game.boost = Math.max(0, game.boost - delta);
    }

    if (game.hitTimer > 0) {
      game.speed = 7;
    } else if (game.boost > 0) {
      game.speed = 32;
    } else {
      game.speed = 18;
    }

    const movementSpeed = 8;

    if (game.left) {
      car.current.position.x -= movementSpeed * delta;
    }

    if (game.right) {
      car.current.position.x += movementSpeed * delta;
    }

    car.current.position.x = Math.max(
      -5.5,
      Math.min(5.5, car.current.position.x)
    );

    game.carX = car.current.position.x;

    const targetRotation = game.left
      ? 0.12
      : game.right
      ? -0.12
      : 0;

    car.current.rotation.z +=
      (targetRotation - car.current.rotation.z) *
      Math.min(1, delta * 8);
  });

  return (
    <group ref={car} position={[0, 0.5, 0]}>
      <group rotation={[0, Math.PI, 0]}>
      <primitive object={model} />
       </group>
    </group>
  );
}

useGLTF.preload("/models/VELOCITY_P01.glb");



// import { useRef } from "react";
// import { useFrame } from "@react-three/fiber";

// export default function Car({ controls }) {
//   const car = useRef();

//   useFrame((_, delta) => {
//     if (!car.current) return;

//     const game = controls.current;

//     // =================================
//     // 1. CONTROL DEL TIEMPO DE IMPACTO
//     // =================================

//     if (game.hitTimer > 0) {
//       game.hitTimer = Math.max(
//         0,
//         game.hitTimer - delta
//       );
//     }

//     // =================================
//     // 2. CONTROL DEL TURBO
//     // =================================

//     if (game.boost > 0) {
//       game.boost = Math.max(
//         0,
//         game.boost - delta
//       );
//     }

//     // =================================
//     // 3. SISTEMA DE VELOCIDAD
//     // =================================

//     if (game.hitTimer > 0) {
//       // Velocidad reducida por zombie
//       game.speed = 7;
//     } else if (game.boost > 0) {
//       // Turbo activado
//       game.speed = 32;
//     } else {
//       // Velocidad normal
//       game.speed = 18;
//     }

//     // =================================
//     // 4. MOVIMIENTO DEL VEHÍCULO
//     // =================================

//     const movementSpeed = 8;

//     if (game.left) {
//       car.current.position.x -=
//         movementSpeed * delta;
//     }

//     if (game.right) {
//       car.current.position.x +=
//         movementSpeed * delta;
//     }

//     // Limitar los carriles
//     car.current.position.x = Math.max(
//       -5.5,
//       Math.min(5.5, car.current.position.x)
//     );

//     // Compartir posición con cámara y zombies
//     game.carX = car.current.position.x;

//     // Inclinación al girar
//     const targetRotation = game.left
//       ? 0.12
//       : game.right
//       ? -0.12
//       : 0;

//     car.current.rotation.z +=
//       (targetRotation - car.current.rotation.z) *
//       Math.min(1, delta * 8);
//   });

//   return (
//     <group ref={car} position={[0, 0.5, 0]}>

//       {/* Carrocería */}
//       <mesh>
//         <boxGeometry args={[2, 0.7, 3.5]} />
//         <meshStandardMaterial
//           color="#151c38"
//           metalness={0.9}
//           roughness={0.2}
//         />
//       </mesh>

//       {/* Cabina */}
//       <mesh position={[0, 0.55, -0.3]}>
//         <boxGeometry args={[1.4, 0.65, 1.7]} />
//         <meshStandardMaterial
//           color="#087bba"
//           metalness={0.8}
//           roughness={0.15}
//         />
//       </mesh>

//       {/* Luces frontales */}
//       {[-0.65, 0.65].map((x) => (
//         <mesh key={x} position={[x, 0, -1.78]}>
//           <boxGeometry args={[0.35, 0.12, 0.08]} />
//           <meshStandardMaterial
//             color="#00ffff"
//             emissive="#00ffff"
//             emissiveIntensity={5}
//           />
//         </mesh>
//       ))}

//       {/* Luces traseras */}
//       {[-0.65, 0.65].map((x) => (
//         <mesh key={x} position={[x, 0, 1.78]}>
//           <boxGeometry args={[0.35, 0.12, 0.08]} />
//           <meshStandardMaterial
//             color="#ff003c"
//             emissive="#ff003c"
//             emissiveIntensity={4}
//           />
//         </mesh>
//       ))}

//       {/* Ruedas */}
//       {[-1, 1].map((x) =>
//         [-1.1, 1.1].map((z) => (
//           <mesh
//             key={`${x}-${z}`}
//             position={[x, -0.35, z]}
//             rotation={[0, 0, Math.PI / 2]}
//           >
//             <cylinderGeometry
//               args={[0.4, 0.4, 0.25, 20]}
//             />
//             <meshStandardMaterial color="#090909" />
//           </mesh>
//         ))
//       )}

//     </group>
//   );
// }
