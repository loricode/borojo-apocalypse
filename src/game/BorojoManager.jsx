import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import Borojo from "./Borojo";
import { acquire, createPool } from "./pool";

const LANES = [-4, 0, 4];
const POOL_SIZE = 2;
const SPAWN_Z = -85;

const nextDelay = () => 12 + Math.random() * 6;

export default function BorojoManager({ controls, onCollect }) {
  const timer = useRef(0);
  const nextSpawn = useRef(nextDelay());
  const pool = useMemo(() => createPool(POOL_SIZE), []);

  useFrame((_, delta) => {
    timer.current += delta;
    if (timer.current < nextSpawn.current) return;

    const slot = acquire(pool);
    if (!slot) return;

    timer.current = 0;
    nextSpawn.current = nextDelay();
    slot.node.position.set(
      LANES[Math.floor(Math.random() * LANES.length)],
      1,
      SPAWN_Z
    );
  });

  return (
    <>
      {pool.map((slot) => (
        <Borojo
          key={slot.id}
          slot={slot}
          controls={controls}
          onCollect={() => onCollect?.(5)}
        />
      ))}
    </>
  );
}
