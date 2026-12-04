
import { useRef, useMemo, useEffect } from "react";
import { useFrame } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import { SkeletonUtils } from "three-stdlib";

export default function Zombie({
  id,
  position = [0, 0, -20],
  speed = 18,
  controls,
  onHit,
  onPass,
  scale = 0.85,
  rotationY = 0,
  onDestroyed
}) {
  const zombie = useRef();
  const visual = useRef();
  const arms = useRef();
  const head = useRef();
  const elapsed = useRef(0);
  const hit = useRef(false);
  const passed = useRef(false);

  // Cargar y clonar el modelo GLB
  const { scene } = useGLTF(
    "/models/BIOHAZARD_Z01.glb"
  );


 useEffect(() => {
  const targets = controls.current.zombieTargets;

  const target = {
    id,
    ref: zombie,

    destroy: () => {
      onDestroyed?.();
    }
  };

  targets.push(target);

  return () => {
    controls.current.zombieTargets =
      controls.current.zombieTargets.filter(
        item => item.id !== id
      );
  };
}, [id, controls]);

  const model = useMemo(() => {
    const clone = SkeletonUtils.clone(scene);

    clone.traverse((object) => {
      if (object.isMesh) {
        object.castShadow = true;
        object.receiveShadow = true;
      }
    });

    return clone;
  }, [scene]);

  useFrame((_, delta) => {
    if (!zombie.current || !zombie.current.visible) return;

    elapsed.current += delta;
    const time = elapsed.current;

    // Movimiento hacia el vehículo
    zombie.current.position.z += speed * delta;

    // Movimiento orgánico
    if (visual.current) {
      // Balanceo corporal
      visual.current.rotation.y =
        rotationY + Math.sin(time * 2.5) * 0.10;

      // Inclinación de zombi
      visual.current.rotation.x =
        Math.sin(time * 2) * 0.035;

      // Movimiento vertical al caminar
      visual.current.position.y =
        Math.abs(Math.sin(time * 7)) * 0.035;

      // Ligero balanceo lateral
      visual.current.rotation.z =
        Math.sin(time * 4) * 0.025;
    }

    // Colisión con el vehículo
    if (controls?.current) {
      const dx = Math.abs(
        zombie.current.position.x -
        controls.current.carX
      );

      const dz = Math.abs(
        zombie.current.position.z
      );

      if (
        !hit.current &&
        dx < 1.35 &&
        dz < 1.5
      ) {
        hit.current = true;
        onHit?.();
      }
    }

    // Zombi que ha pasado el vehículo
    if (
      !passed.current &&
      zombie.current.position.z > 15
    ) {
      passed.current = true;
      onPass?.();
    }
  });

  return (
    <group
      ref={zombie}
      position={position}
      scale={scale}
    >
      <group ref={visual}>
        <primitive object={model} />
      </group>
    </group>
  );
}

// Precarga del modelo
useGLTF.preload("/models/BIOHAZARD_Z01.glb");



// import { useRef } from "react";
// import { useFrame } from "@react-three/fiber";

// export default function Zombie({
//   position,
//   speed = 18,
//   controls,
//   onHit,
//   onPass
// }) {
//   const zombie = useRef();
//   const arms = useRef();
//   const head = useRef();
//   const elapsed = useRef(0);

//   const hit = useRef(false);
//   const passed = useRef(false);

//   useFrame((_, delta) => {
//     if (!zombie.current) return;

//     elapsed.current += delta;
//     const time = elapsed.current;

//     zombie.current.position.z += speed * delta;

//     zombie.current.rotation.y =
//       Math.sin(time * 3) * 0.12;

//     if (arms.current) {
//       arms.current.rotation.x =
//         Math.sin(time * 7) * 0.35;
//     }

//     if (head.current) {
//       head.current.rotation.z =
//         Math.sin(time * 3) * 0.12;
//     }

//     const dx = Math.abs(
//       zombie.current.position.x -
//       controls.current.carX
//     );

//     const dz = Math.abs(zombie.current.position.z);

//     if (!hit.current && dx < 1.35 && dz < 1.5) {
//       hit.current = true;
//       onHit?.();
//     }

//     if (!passed.current && zombie.current.position.z > 15) {
//       passed.current = true;
//       onPass?.();
//     }
//   });

//   return (
//     <group ref={zombie} position={position} scale={0.85}>
//       {[-0.22, 0.22].map((x) => (
//         <mesh key={x} position={[x, 0.45, 0]}>
//           <boxGeometry args={[0.22, 0.9, 0.25]} />
//           <meshStandardMaterial color="#344d37" />
//         </mesh>
//       ))}

//       <mesh position={[0, 1.25, 0]}>
//         <boxGeometry args={[0.75, 0.95, 0.42]} />
//         <meshStandardMaterial color="#345b43" />
//       </mesh>

//       <group ref={head} position={[0, 2, 0]}>
//         <mesh>
//           <sphereGeometry args={[0.36, 16, 16]} />
//           <meshStandardMaterial color="#55754b" />
//         </mesh>

//         {[-0.13, 0.13].map((x) => (
//           <mesh key={x} position={[x, 0.04, 0.31]}>
//             <sphereGeometry args={[0.055, 8, 8]} />
//             <meshStandardMaterial
//               color="#aaff00"
//               emissive="#aaff00"
//               emissiveIntensity={5}
//             />
//           </mesh>
//         ))}
//       </group>

//       <group ref={arms}>
//         {[-0.5, 0.5].map((x) => (
//           <mesh
//             key={x}
//             position={[x, 1.25, 0.05]}
//             rotation={[0, 0, x > 0 ? -0.35 : 0.35]}
//           >
//             <boxGeometry args={[0.2, 0.95, 0.22]} />
//             <meshStandardMaterial color="#426344" />
//           </mesh>
//         ))}
//       </group>
//     </group>
//   );
// }

