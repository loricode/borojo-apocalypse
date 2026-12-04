


import { useState, useRef, useCallback } from "react";
import { useFrame } from "@react-three/fiber";
import Zombie from "./Zombie";

const LANES = [-4, 0, 4];
const MAX_ZOMBIES = 5;

export default function ZombieManager({ controls }) {
  const [zombies, setZombies] = useState([]);

  const timer = useRef(0);
  const nextId = useRef(0);

  // Inicializar registro de objetivos
  if (!controls.current.zombieTargets) {
    controls.current.zombieTargets = [];
  }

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

    if (timer.current >= spawnInterval &&
  zombies.length < MAX_ZOMBIES) {
      timer.current = 0;

      const lane =
        LANES[Math.floor(Math.random() * LANES.length)];

      const id = nextId.current++;

      setZombies(previous => [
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

  const removeZombie = useCallback((id) => {
    setZombies(previous =>
      previous.filter(zombie => zombie.id !== id)
    );
  }, []);

  // =================================
  // SISTEMA DE IMPACTO DEL VEHÍCULO
  // =================================

  const hitZombie = () => {
    const game = controls.current;

    if (game.hitTimer > 0) return;

    game.hitTimer = 2.5;

    game.penalties =
      (game.penalties || 0) + 10;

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
      {zombies.map(zombie => (
        <Zombie
          key={zombie.id}
          id={zombie.id}
          position={[zombie.x, 0, zombie.z]}
          speed={zombie.speed}
          controls={controls}

          // Impacto contra el vehículo
          onHit={() => {
            hitZombie();
            removeZombie(zombie.id);
          }}

          // El zombi pasó de largo
          onPass={() => {
            removeZombie(zombie.id);
          }}

          // Destrucción por misil
          onDestroyed={() => {
            removeZombie(zombie.id);
          }}
        />
      ))}
    </>
  );
}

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