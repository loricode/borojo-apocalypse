import { useState, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import Borojo from "./Borojo";

const LANES = [-4, 0, 4];

export default function BorojoManager({
  controls,
  onCollect
}) {
  const [borojos, setBorojos] = useState([]);

  const timer = useRef(0);
  const nextId = useRef(0);

const nextSpawn = useRef(12 + Math.random() * 6);

useFrame((_, delta) => {
  timer.current += delta;

  if (timer.current >= nextSpawn.current) {
    timer.current = 0;
    nextSpawn.current = 12 + Math.random() * 6;

    const lane =
      LANES[Math.floor(Math.random() * LANES.length)];

    const id = nextId.current++;

    setBorojos(previous => [
      ...previous,
      { id, x: lane, z: -85 }
    ]);
  }
});

  const removeBorojo = (id) => {
    setBorojos(previous =>
      previous.filter(item => item.id !== id)
    );
  };

  return (
    <>
      {borojos.map(borojo => (
        <Borojo
          key={borojo.id}
          position={[borojo.x, 1, borojo.z]}
          controls={controls}
          onCollect={() => {
            onCollect?.(5);
            removeBorojo(borojo.id);
          }}
          onPass={() => {
            removeBorojo(borojo.id);
          }}
        />
      ))}
    </>
  );
}