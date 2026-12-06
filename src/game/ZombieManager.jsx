import { useEffect, useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import Zombie from "./Zombie";
import { acquire, createPool } from "./pool";
import { damage, ZOMBIE_HIT_DAMAGE } from "./health";

const LANES = [-4, 0, 4];
const MAX_ZOMBIES = 5;
const SPAWN_Z = -85;

// Zombies tiradores: disparan mientras están en esta franja (por delante del
// corredor, lo bastante cerca para apuntar y lejos para poder esquivar)
const FIRE_FROM_Z = -55;
const FIRE_TO_Z = -14;
const nextShot = () => 1.6 + Math.random() * 0.9;

export default function ZombieManager({ controls }) {
  const timer = useRef(0);

  // Ranuras fijas: nunca se crean ni destruyen componentes durante la partida
  const pool = useMemo(() => {
    const slots = createPool(MAX_ZOMBIES, {
      speed: 16,
      spawned: false,
      dying: false,
      dieT: 0,
      shooter: false,
      fireT: 0
    });

    // Los proyectiles llaman a destroy() al impactar: animación de muerte,
    // explosión y sangre verde. Zombie.jsx lo libera al terminar.
    for (const slot of slots) {
      slot.destroy = (hit) => {
        if (!slot.active || slot.dying || !slot.node) return;
        slot.dying = true;
        slot.dieT = 0;

        const game = controls.current;
        game.kills = (game.kills || 0) + 1;

        // Punto de contacto del misil (o el centro del zombie si no se pasa)
        const p = hit ?? slot.node.position;
        game.effects?.explode(p.x, hit ? p.y : 1.1, p.z);
      };
    }
    return slots;
  }, [controls]);

  useEffect(() => {
    const game = controls.current;
    game.zombieTargets = pool;
    return () => {
      game.zombieTargets = [];
    };
  }, [controls, pool]);

  useFrame((_, delta) => {
    const game = controls.current;
    if (game.over) return;

    // Disparos de los zombies tiradores
    for (const slot of pool) {
      if (!slot.active || slot.dying || !slot.shooter || !slot.node) continue;
      const z = slot.node.position.z;
      if (z < FIRE_FROM_Z || z > FIRE_TO_Z) continue;
      slot.fireT -= delta;
      if (slot.fireT <= 0) {
        slot.fireT = nextShot();
        game.enemyFire?.(slot);
      }
    }

    timer.current += delta;

    const difficulty = Math.min((game.distance || 0) / 1500, 0.8);
    const spawnInterval = 2.5 - difficulty;

    if (timer.current < spawnInterval) return;

    const slot = acquire(pool);
    if (!slot) return; // todos ocupados: se intenta en el siguiente fotograma

    timer.current = 0;
    slot.dying = false;
    slot.speed = 16 + difficulty * 5;
    slot.spawned = true; // Zombie.jsx desfasa su animación al verlo
    // Algunos disparan: 30 % al principio, hasta 55 % con la distancia
    slot.shooter = Math.random() < 0.3 + difficulty * 0.3;
    slot.fireT = 0.3 + Math.random() * 0.6;
    slot.node.position.set(
      LANES[Math.floor(Math.random() * LANES.length)],
      0,
      SPAWN_Z
    );
  });

  // Impacto contra el corredor
  const hitZombie = () => {
    const game = controls.current;
    if (!damage(game, ZOMBIE_HIT_DAMAGE)) return;
    game.penalties = (game.penalties || 0) + 10;
    game.score = Math.max(0, (game.score || 0) - 10);
  };

  return (
    <>
      {pool.map((slot) => (
        <Zombie
          key={slot.id}
          slot={slot}
          controls={controls}
          onHit={hitZombie}
        />
      ))}
    </>
  );
}


// ===== Versión anterior (referencia) =====
/*
import { useState, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import Zombie from "./Zombie";

const LANES = [-4, 0, 4];

export default function ZombieManager({ controls }) {
  const [zombies, setZombies] = useState([]);

  const timer = useRef(0);
  const nextId = useRef(0);

  // =================================
  // GENERACIÓN DE ZOMBIES
  // =================================

  useFrame((_, delta) => {
    timer.current += delta;

    const game = controls.current;

    const difficulty = Math.min(
      (game.distance || 0) / 1500,
      0.8
    );

    const spawnInterval = 2.5 - difficulty;

    if (timer.current >= spawnInterval) {
      timer.current = 0;

      const lane =
        LANES[Math.floor(Math.random() * LANES.length)];

      const id = nextId.current++;

      setZombies((previous) => [
        ...previous,
        {
          id,
          x: lane,
          z: -85,
          speed: 16 + difficulty * 5
        }
      ]);
    }
  });

  // =================================
  // ELIMINAR ZOMBIES
  // =================================

  const removeZombie = (id) => {
    setZombies((previous) =>
      previous.filter((zombie) => zombie.id !== id)
    );
  };

  // =================================
  // SISTEMA DE IMPACTO
  // =================================

  const hitZombie = () => {
    const game = controls.current;

    // Evitar impactos consecutivos
    if (game.hitTimer > 0) return;

    // Activar penalización de velocidad
    game.hitTimer = 2.5;

    // Penalización de puntuación
    game.penalties =
      (game.penalties || 0) + 10;

    // Actualizar puntuación
    game.score = Math.max(
      0,
      (game.score || 0) - 10
    );
  };

  // =================================
  // RENDERIZADO
  // =================================

  return (
    <>
      {zombies.map((zombie) => (
        <Zombie
          key={zombie.id}
          position={[zombie.x, 0, zombie.z]}
          speed={zombie.speed}
          controls={controls}

          onHit={() => {
            hitZombie();
            removeZombie(zombie.id);
          }}

          onPass={() => {
            removeZombie(zombie.id);
          }}
        />
      ))}
    </>
  );
}
*/