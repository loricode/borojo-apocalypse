
import { useRef, useState, useEffect } from "react";
import { useFrame } from "@react-three/fiber";

function Missile({ position, controls, onDestroy }) {
  const missile = useRef();
  const finished = useRef(false);

  useFrame((_, delta) => {
    if (!missile.current || finished.current) return;

    // El misil avanza hacia delante (-Z)
    missile.current.position.z -= 45 * delta;

    const targets =
  controls.current.zombieTargets || [];

    for (const target of targets) {
  const enemy = target.ref.current;

  if (!enemy || !enemy.visible) continue;

  const dx = Math.abs(
    missile.current.position.x - enemy.position.x
  );

  const dz = Math.abs(
    missile.current.position.z - enemy.position.z
  );

  const dy = Math.abs(
    missile.current.position.y - enemy.position.y
  );

  if (dx < 0.9 && dz < 1.1 && dy < 2.5) {
    finished.current = true;

    // Elimina el zombi mediante ZombieManager
    target.destroy();

    onDestroy();
    return;
  }
}

    // Limitar alcance
    if (missile.current.position.z < -45) {
      finished.current = true;
      onDestroy();
    }
  });

  return (
    <group ref={missile} position={position}>
      {/* Cuerpo */}
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.07, 0.07, 0.65, 10]} />
        <meshStandardMaterial
          color="#087f9c"
          metalness={0.8}
          roughness={0.25}
        />
      </mesh>

      {/* Punta */}
      <mesh position={[0, 0, -0.36]}>
        <coneGeometry args={[0.09, 0.2, 10]} />
        <meshStandardMaterial
          color="#00eaff"
          emissive="#00cfff"
          emissiveIntensity={3}
        />
      </mesh>

      {/* Propulsor */}
      <mesh position={[0, 0, 0.38]}>
        <sphereGeometry args={[0.07, 8, 8]} />
        <meshBasicMaterial color="#ff6b00" />
      </mesh>

      <pointLight
        color="#00cfff"
        intensity={2}
        distance={3}
      />
    </group>
  );
}

export default function MissileSystem({
  controls,
  onAmmoChange
}) {
  const [missiles, setMissiles] = useState([]);
  const cooldown = useRef(0);
  const counter = useRef(0);
  const firing = useRef(false);

  useEffect(() => {
    const down = (event) => {
      if (event.code === "Space") {
        event.preventDefault();
        firing.current = true;
      }
    };

    const up = (event) => {
      if (event.code === "Space") {
        firing.current = false;
      }
    };

    window.addEventListener("keydown", down);
    window.addEventListener("keyup", up);

    return () => {
      window.removeEventListener("keydown", down);
      window.removeEventListener("keyup", up);
    };
  }, []);

  useFrame((_, delta) => {
    cooldown.current = Math.max(
      0,
      cooldown.current - delta
    );

    const game = controls.current;

    if (
      firing.current &&
      (game.missiles || 0) > 0 &&
      cooldown.current <= 0
    ) {
      // Consumir munición
      game.missiles -= 1;

      onAmmoChange?.(game.missiles);

      // Crear misil
      const id = counter.current++;

      setMissiles(previous => [
        ...previous,
        {
          id,
          position: [game.carX || 0, 1.05, -1.3]
        }
      ]);

      // Tiempo entre disparos
      cooldown.current = 0.4;
    }
  });

  const removeMissile = (id) => {
    setMissiles(previous =>
      previous.filter(m => m.id !== id)
    );
  };

  return (
    <>
      {missiles.map(m => (
        <Missile
          key={m.id}
          position={m.position}
          controls={controls}
          onDestroy={() => removeMissile(m.id)}
        />
      ))}
    </>
  );
}
