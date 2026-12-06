import { useEffect, useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import { AnimationMixer } from "three";
import { SkeletonUtils } from "three-stdlib";
import { release } from "./pool";

const MODEL = "/models/NEXUS_Z02.glb";
const DIE_TIME = 0.15;   // desaparece casi al instante, tapado por la explosión

// Un zombie del pool: se monta una vez y ZombieManager lo reactiva.
export default function Zombie({ slot, controls, onHit, scale = 1 }) {
  const visual = useRef();

  const { scene, animations } = useGLTF(MODEL);

  // Cada zombie lleva su propio esqueleto (comparte geometría y materiales)
  const model = useMemo(() => {
    const clone = SkeletonUtils.clone(scene);
    clone.traverse((o) => {
      // El esqueleto se mueve fuera de la caja original del modelo
      if (o.isMesh) o.frustumCulled = false;
    });
    return clone;
  }, [scene]);

  // Animación de caminar (retarget de Mixamo, ver
  // blender_scripts/zombie/zombie_z02_futurista/retarget_mixamo.py).
  // Mixer propio: solo se actualiza mientras el zombie está activo.
  const mixer = useMemo(() => new AnimationMixer(model), [model]);
  const walk = useRef(null);

  useEffect(() => {
    const clip = animations[0];
    if (!clip) return;
    const action = mixer.clipAction(clip);
    action.play();
    walk.current = action;
    return () => {
      walk.current = null;
      mixer.stopAllAction();
      mixer.uncacheRoot(model);
    };
  }, [animations, mixer, model]);

  useFrame((_, delta) => {
    const zombie = slot.node;
    if (!zombie || !slot.active) return;

    // Muerte por misil: "pop" rápido (se infla y se desintegra) mientras
    // la explosión lo cubre; en 0.15 s ya no está
    if (slot.dying) {
      slot.dieT += delta;
      const t = Math.min(1, slot.dieT / DIE_TIME);

      // Sigue moviéndose con el suelo para no quedarse atrás de la explosión
      zombie.position.z += (controls.current.speed || 18) * delta;

      if (visual.current) {
        const v = visual.current;
        const s = t < 0.35 ? 1 + (t / 0.35) * 0.25 : 1.25 * (1 - (t - 0.35) / 0.65);
        v.scale.set(s * 1.1, s, s * 1.1);
      }

      if (t >= 1) release(slot);
      return;
    }

    // Recién aparecido: cada zombie empieza el ciclo en un punto distinto y
    // a un ritmo algo diferente, para que no caminen sincronizados
    if (slot.spawned) {
      slot.spawned = false;
      if (visual.current) visual.current.scale.setScalar(1);
      if (walk.current) {
        walk.current.time = Math.random() * walk.current.getClip().duration;
        walk.current.timeScale = 0.9 + Math.random() * 0.3;
      }
    }

    mixer.update(delta);

    // Movimiento hacia el corredor
    zombie.position.z += slot.speed * delta;

    // Colisión con el corredor
    const dx = Math.abs(zombie.position.x - controls.current.playerX);
    const dz = Math.abs(zombie.position.z);

    if (dx < 0.95 && dz < 1.0) {
      release(slot);
      onHit?.();
      return;
    }

    // Pasó de largo
    if (zombie.position.z > 15) {
      release(slot);
    }
  });

  return (
    <group ref={(object) => (slot.node = object)} scale={scale} visible={false}>
      <group ref={visual}>
        <primitive object={model} />
      </group>
    </group>
  );
}

useGLTF.preload(MODEL);


// ===== Versión anterior (referencia) =====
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

