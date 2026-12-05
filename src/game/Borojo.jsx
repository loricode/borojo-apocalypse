import { useMemo } from "react";
import { useFrame } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import { release } from "./pool";

const MODEL = "/models/BOROJO_F01.glb";
const BASE_Y = 1;

// Un borojó del pool: se monta una vez y BorojoManager lo reactiva.
// Modelo: blender_scripts/borojo/crear_borojo.py (texturas horneadas).
export default function Borojo({ slot, controls, onCollect }) {
  const { scene } = useGLTF(MODEL);

  // Los clones comparten geometría, texturas y materiales
  const { model, ringA, ringB } = useMemo(() => {
    const clone = scene.clone(true);
    return {
      model: clone,
      ringA: clone.getObjectByName("Anillo_A"),
      ringB: clone.getObjectByName("Anillo_B")
    };
  }, [scene]);

  useFrame((state, delta) => {
    const fruit = slot.node;
    if (!fruit || !slot.active) return;

    const game = controls.current;

    // Movimiento hacia el corredor
    fruit.position.z += (game.speed || 18) * delta;

    // Animación: el fruto gira y flota, los anillos orbitan
    fruit.rotation.y += delta * 1.5;
    fruit.position.y = BASE_Y + Math.sin(state.clock.elapsedTime * 2) * 0.12;
    if (ringA) ringA.rotation.y += delta * 2.4;
    if (ringB) ringB.rotation.y -= delta * 1.8;

    // Recoger borojó
    const dx = Math.abs(fruit.position.x - (game.playerX || 0));
    const dz = Math.abs(fruit.position.z);

    if (dx < 1.5 && dz < 1.8) {
      release(slot);
      onCollect?.();
      return;
    }

    // Pasó de largo
    if (fruit.position.z > 15) {
      release(slot);
    }
  });

  return (
    <group ref={(object) => (slot.node = object)} visible={false}>
      <primitive object={model} />
      {/* Sin pointLight: cada luz que aparece o desaparece obliga a
          recompilar los shaders de toda la escena (tirones en móvil). */}
    </group>
  );
}

useGLTF.preload(MODEL);


// ===== Versión anterior (referencia) =====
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
