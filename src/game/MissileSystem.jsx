import { useEffect, useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { acquire, createPool, release } from "./pool";

const POOL_SIZE = 6;          // 1 s de vuelo / 0.4 s entre disparos → máx. 3 en el aire
const MISSILE_SPEED = 45;
const MAX_RANGE_Z = -45;
const COOLDOWN = 0.4;
const HIT_X = 0.95;   // medio ancho del zombie + radio del misil
const HIT_Z = 0.9;

function Missile({ slot, controls }) {
  useFrame((_, delta) => {
    const missile = slot.node;
    if (!missile || !slot.active) return;

    // El proyectil avanza hacia delante (-Z) en pasos de máx. 0.4 m y se
    // comprueba el contacto en cada uno, interpolando también la posición del
    // zombie dentro del fotograma. Así no se "atraviesan" cuando el celular va
    // a pocos FPS (a 20 FPS el misil recorre 2.25 m por fotograma).
    const dt = Math.min(delta, 0.25);
    const distance = MISSILE_SPEED * dt;
    const steps = Math.max(1, Math.ceil(distance / 0.4));
    const step = distance / steps;
    const targets = controls.current.zombieTargets || [];

    for (let i = 0; i < steps; i++) {
      missile.position.z -= step;
      const behind = 1 - (i + 1) / steps; // fracción del fotograma que falta

      for (const target of targets) {
        const enemy = target.node;
        if (!target.active || target.dying || !enemy) continue;

        if (
          Math.abs(missile.position.x - enemy.position.x) < HIT_X &&
          Math.abs(
            missile.position.z -
              (enemy.position.z - (target.speed || 0) * dt * behind)
          ) < HIT_Z &&
          Math.abs(missile.position.y - enemy.position.y) < 2.5
        ) {
          // Impacto: el zombie se destruye y explota donde lo tocó el misil
          target.destroy(missile.position);
          release(slot);
          return;
        }
      }
    }

    if (missile.position.z < MAX_RANGE_Z) {
      release(slot);
    }
  });

  return (
    <group ref={(object) => (slot.node = object)} visible={false}>
      {/* Cuerpo */}
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.07, 0.07, 0.65, 10]} />
        <meshStandardMaterial color="#087f9c" metalness={0.8} roughness={0.25} />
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

      {/* Sin pointLight: cada luz que aparece o desaparece obliga a
          recompilar los shaders de toda la escena (tirones en móvil). */}
    </group>
  );
}

export default function MissileSystem({ controls }) {
  const cooldown = useRef(0);
  const firing = useRef(false);
  const pool = useMemo(() => createPool(POOL_SIZE), []);

  useEffect(() => {
    const down = (event) => {
      if (event.code === "Space") {
        event.preventDefault();
        firing.current = true;
      }
    };

    const up = (event) => {
      if (event.code === "Space") firing.current = false;
    };

    window.addEventListener("keydown", down);
    window.addEventListener("keyup", up);

    return () => {
      window.removeEventListener("keydown", down);
      window.removeEventListener("keyup", up);
    };
  }, []);

  useFrame((_, delta) => {
    cooldown.current = Math.max(0, cooldown.current - delta);

    const game = controls.current;

    // Espacio en teclado o botón ✸ en pantalla táctil
    if (
      !game.over &&
      (firing.current || game.firing) &&
      (game.missiles || 0) > 0 &&
      cooldown.current <= 0
    ) {
      const slot = acquire(pool);
      if (!slot) return;

      game.missiles -= 1;
      cooldown.current = COOLDOWN;

      // Sale a la altura de la mano del corredor
      slot.node.position.set(game.playerX || 0, 1.2, -0.8);
    }
  });

  return (
    <>
      {pool.map((slot) => (
        <Missile key={slot.id} slot={slot} controls={controls} />
      ))}
    </>
  );
}
