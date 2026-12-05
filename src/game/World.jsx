

import { useRef, useMemo } from "react";
import { useFrame } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import mergeByMaterial from "./mergeByMaterial";

const SEGMENT_LENGTH = 40;
const SEGMENT_COUNT = 4;

function WorldSegment({ index, controls, scene }) {
  const segment = useRef();

  // Versión optimizada (blender_scripts/BIOHAZARD_WORLD_V3/optimizar_mundo.py):
  // 21 000 triángulos y 1 objeto. La fusión deja ~14 draw calls por tramo.
  const model = useMemo(
    () => mergeByMaterial(scene).clone(),
    [scene]
  );

  useFrame((_, delta) => {
    if (!segment.current) return;

    const speed = controls.current?.speed ?? 18;

    segment.current.position.z += speed * delta;

    if (segment.current.position.z >= SEGMENT_LENGTH) {
      segment.current.position.z -=
        SEGMENT_LENGTH * SEGMENT_COUNT;
    }
  });

  return (
    <group
      ref={segment}
      position={[0, 0, -index * SEGMENT_LENGTH]}
      dispose={null}
    >
      <primitive object={model} />
    </group>
  );
}

export default function World({ controls }) {
  const { scene } = useGLTF(
    "/models/BIOHAZARD_WORLD_V3_OPT.glb"
  );

  return (
    <>
      <color attach="background" args={["#07131c"]} />

      <fog
        attach="fog"
        args={["#102b35", 35, 125]}
      />

      <ambientLight intensity={1.4} />

      <hemisphereLight
        args={["#8bb9ce", "#17241b", 1.1]}
      />

      <directionalLight
        position={[8, 15, -5]}
        intensity={2}
        color="#c1e4f0"
      />

      <pointLight
        position={[0, 8, -25]}
        intensity={10}
        color="#00bcd4"
        distance={65}
      />

      {Array.from(
        { length: SEGMENT_COUNT },
        (_, i) => (
          <WorldSegment
            key={i}
            index={i}
            controls={controls}
            scene={scene}
          />
        )
      )}
    </>
  );
}

useGLTF.preload(
  "/models/BIOHAZARD_WORLD_V3_OPT.glb"
);


// import { useRef } from "react";
// import { useFrame } from "@react-three/fiber";

// const SEGMENT_LENGTH = 40;
// const SEGMENT_COUNT = 4;

// // Edificios y árboles distribuidos de forma determinista
// const scenery = Array.from({ length: 12 }, (_, i) => ({
//   side: i % 2 === 0 ? -1 : 1,
//   z: -18 + (i % 6) * 7,
//   height: 9 + (i % 4) * 3,
//   tree: i % 3 === 0
// }));

// function FuturisticBuilding({ position, height }) {
//   return (
//     <group position={position}>
//       {/* Edificio principal */}
//       <mesh position={[0, height / 2, 0]}>
//         <boxGeometry args={[5, height, 5]} />
//         <meshStandardMaterial
//           color="#10213e"
//           metalness={0.8}
//           roughness={0.25}
//           emissive="#09265a"
//           emissiveIntensity={0.8}
//         />
//       </mesh>

//       {/* Ventanas luminosas */}
//       {Array.from({ length: 4 }).map((_, i) => (
//         <mesh
//           key={i}
//           position={[0, 2 + i * 2, 2.54]}
//         >
//           <boxGeometry args={[3.8, 0.16, 0.08]} />
//           <meshStandardMaterial
//             color={i % 2 ? "#00eaff" : "#a52cff"}
//             emissive={i % 2 ? "#00eaff" : "#a52cff"}
//             emissiveIntensity={3}
//           />
//         </mesh>
//       ))}

//       {/* Antena superior */}
//       <mesh position={[0, height + 1, 0]}>
//         <cylinderGeometry args={[0.04, 0.04, 2, 8]} />
//         <meshStandardMaterial
//           color="#00eaff"
//           emissive="#00eaff"
//           emissiveIntensity={4}
//         />
//       </mesh>
//     </group>
//   );
// }

// function JungleTree({ position, size = 1 }) {
//   return (
//     <group position={position} scale={size}>
//       {/* Tronco */}
//       <mesh position={[0, 3, 0]}>
//         <cylinderGeometry args={[0.35, 0.6, 6, 10]} />
//         <meshStandardMaterial
//           color="#253e32"
//           roughness={0.9}
//         />
//       </mesh>

//       {/* Copa */}
//       <mesh position={[0, 6.5, 0]}>
//         <sphereGeometry args={[2.5, 12, 10]} />
//         <meshStandardMaterial
//           color="#126b50"
//           emissive="#00a95c"
//           emissiveIntensity={0.9}
//         />
//       </mesh>

//       {/* Hojas luminosas */}
//       {[-1, 0, 1].map((x, i) => (
//         <mesh
//           key={i}
//           position={[x * 1.3, 5.5 + i * 0.5, 1.5]}
//           rotation={[0, 0, x * 0.3]}
//         >
//           <coneGeometry args={[0.7, 2.5, 7]} />
//           <meshStandardMaterial
//             color="#39ff9b"
//             emissive="#00ff88"
//             emissiveIntensity={2}
//           />
//         </mesh>
//       ))}

//       {/* Luz ambiental */}
//       <pointLight
//         position={[0, 5, 0]}
//         color="#00ff9d"
//         intensity={2}
//         distance={9}
//       />
//     </group>
//   );
// }

// function EnergyFlower({ position }) {
//   const flower = useRef();

//   useFrame((_, delta) => {
//     if (flower.current) {
//       flower.current.rotation.y += delta;
//     }
//   });

//   return (
//     <group position={position} ref={flower}>
//       <mesh>
//         <octahedronGeometry args={[0.65, 0]} />
//         <meshStandardMaterial
//           color="#d52cff"
//           emissive="#b000ff"
//           emissiveIntensity={4}
//         />
//       </mesh>

//       <pointLight
//         color="#bc30ff"
//         intensity={3}
//         distance={7}
//       />
//     </group>
//   );
// }

// function RoadSegment({ index, controls }) {
//   const segment = useRef();

//   useFrame((_, delta) => {
//     if (!segment.current) return;

//     const speed = controls.current.speed || 18;

//     segment.current.position.z += speed * delta;

//     if (segment.current.position.z > 40) {
//       segment.current.position.z -=
//         SEGMENT_LENGTH * SEGMENT_COUNT;
//     }
//   });

//   return (
//     <group
//       ref={segment}
//       position={[0, 0, -index * SEGMENT_LENGTH]}
//     >
//       {/* Carretera */}
//       <mesh
//         rotation={[-Math.PI / 2, 0, 0]}
//         position={[0, -0.1, 0]}
//       >
//         <planeGeometry args={[14, SEGMENT_LENGTH]} />
//         <meshStandardMaterial color="#101725" />
//       </mesh>

//       {/* Líneas centrales */}
//       {[-15, -5, 5, 15].map((z) => (
//         <mesh key={z} position={[0, 0.02, z]}>
//           <boxGeometry args={[0.12, 0.04, 2]} />
//           <meshStandardMaterial
//             color="#00eaff"
//             emissive="#00bfff"
//             emissiveIntensity={3}
//           />
//         </mesh>
//       ))}

//       {/* Bordes luminosos */}
//       {[-7, 7].map((x) => (
//         <mesh key={x} position={[x, 0.05, 0]}>
//           <boxGeometry args={[0.15, 0.1, 40]} />
//           <meshStandardMaterial
//             color="#00eaff"
//             emissive="#00aaff"
//             emissiveIntensity={4}
//           />
//         </mesh>
//       ))}

//       {/* Paisaje combinado */}
//       {scenery.map((item, i) => {
//         const x = item.side * (10 + (i % 3) * 2);

//         return (
//           <group key={i}>
//             {item.tree ? (
//               <JungleTree
//                 position={[x, 0, item.z]}
//                 size={1 + (i % 2) * 0.3}
//               />
//             ) : (
//               <FuturisticBuilding
//                 position={[x, 0, item.z]}
//                 height={item.height}
//               />
//             )}
//           </group>
//         );
//       })}

//       {/* Plantas luminosas a los lados */}
//       {Array.from({ length: 8 }).map((_, i) => (
//         <group
//           key={i}
//           position={[
//             i % 2 === 0 ? -8.5 : 8.5,
//             0,
//             -18 + i * 5
//           ]}
//         >
//           <mesh position={[0, 0.8, 0]}>
//             <coneGeometry args={[0.45, 1.8, 7]} />
//             <meshStandardMaterial
//               color="#00ff99"
//               emissive="#00ff88"
//               emissiveIntensity={2}
//             />
//           </mesh>
//         </group>
//       ))}

//       {/* Flores de energía */}
//       <EnergyFlower position={[-9, 2, -12]} />
//       <EnergyFlower position={[9, 2, 12]} />
//     </group>
//   );
// }

// export default function World({ controls }) {
//   return (
//     <>
//       <color attach="background" args={["#030817"]} />

//       <fog attach="fog" args={["#071b28", 30, 115]} />

//       <ambientLight intensity={1.4} />

//       <directionalLight
//         position={[5, 12, 5]}
//         intensity={2}
//         color="#b5dfff"
//       />

//       <hemisphereLight
//         args={["#48aaff", "#123a25", 1.1]}
//       />

//       <pointLight
//         position={[0, 8, -20]}
//         color="#00ffb3"
//         intensity={20}
//         distance={65}
//       />

//       {Array.from({ length: SEGMENT_COUNT }).map((_, i) => (
//         <RoadSegment
//           key={i}
//           index={i}
//           controls={controls}
//         />
//       ))}
//     </>
//   );
// }
