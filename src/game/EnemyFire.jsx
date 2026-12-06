import { useEffect, useMemo } from "react";
import { useFrame } from "@react-three/fiber";
import { AdditiveBlending, IcosahedronGeometry, MeshBasicMaterial } from "three";
import { acquire, createPool, release } from "./pool";
import { damage, ZOMBIE_SHOT_DAMAGE } from "./health";

/**
 * Proyectiles de los zombies tiradores: una bola tóxica verde.
 *
 *  1. Carga (CHARGE_TIME): la bola crece en la mano del zombie y se mueve con
 *     él. Es el aviso para que el jugador se prepare a esquivar.
 *  2. Vuelo: sale hacia donde estaba el corredor al lanzarla (sin
 *     anticipación), así que cambiar de carril la esquiva.
 *
 * Uso: controls.current.enemyFire(zombieSlot)
 */

const POOL_SIZE = 6;
const CHARGE_TIME = 0.45;
const SHOT_SPEED = 30;        // m/s hacia el corredor (+Z)
const HAND = [0, 1.25, 0.6];  // salida respecto al zombie (mira hacia +Z)
const TARGET_Y = 1.0;
const HIT_X = 0.75;           // medio ancho del corredor + radio de la bola

const core = new IcosahedronGeometry(0.22, 1);
const coreMat = new MeshBasicMaterial({ color: "#b6ff4a" });
const haloMat = new MeshBasicMaterial({
  color: "#39ff14",
  transparent: true,
  opacity: 0.35,
  blending: AdditiveBlending,
  depthWrite: false
});

function Shot({ slot, controls }) {
  useFrame((state, delta) => {
    const ball = slot.node;
    if (!ball || !slot.active) return;

    const game = controls.current;
    const dt = Math.min(delta, 0.25);

    // Pulso del halo
    const pulse = 1 + Math.sin(state.clock.elapsedTime * 25) * 0.12;

    if (slot.charging) {
      const z = slot.zombie;
      // El zombie murió o desapareció mientras cargaba: no hay disparo
      if (!z.active || z.dying || !z.node || game.over) {
        release(slot);
        return;
      }

      slot.t += dt;
      const k = Math.min(1, slot.t / CHARGE_TIME);
      const p = z.node.position;
      ball.position.set(p.x + HAND[0], p.y + HAND[1], p.z + HAND[2]);
      ball.scale.setScalar(0.2 + 0.8 * k * pulse);

      if (k >= 1) {
        // Lanzamiento: apunta a la posición actual del corredor
        slot.charging = false;
        const time = Math.max(0.3, -ball.position.z / SHOT_SPEED);
        slot.vx = ((game.playerX || 0) - ball.position.x) / time;
        slot.vy = (TARGET_Y - ball.position.y) / time;
      }
      return;
    }

    ball.scale.setScalar(pulse);

    const prevZ = ball.position.z;
    const prevX = ball.position.x;
    ball.position.x += slot.vx * dt;
    ball.position.y += slot.vy * dt;
    ball.position.z += SHOT_SPEED * dt;

    // Cruza el plano del corredor (z = 0) en este fotograma: se calcula la x
    // exacta del cruce para no fallar a pocos FPS
    if (prevZ < 0 && ball.position.z >= 0) {
      const f = -prevZ / (ball.position.z - prevZ);
      const x = prevX + (ball.position.x - prevX) * f;
      if (Math.abs(x - (game.playerX || 0)) < HIT_X) {
        damage(game, ZOMBIE_SHOT_DAMAGE);
        release(slot);
        return;
      }
    }

    if (ball.position.z > 6) release(slot);
  });

  return (
    <group ref={(object) => (slot.node = object)} visible={false}>
      <mesh geometry={core} material={coreMat} />
      <mesh geometry={core} material={haloMat} scale={1.9} />
    </group>
  );
}

export default function EnemyFire({ controls }) {
  const pool = useMemo(
    () => createPool(POOL_SIZE, { charging: false, t: 0, vx: 0, vy: 0, zombie: null }),
    []
  );

  useEffect(() => {
    const game = controls.current;
    game.enemyFire = (zombie) => {
      const slot = acquire(pool);
      if (!slot) return;
      slot.zombie = zombie;
      slot.charging = true;
      slot.t = 0;
      const p = zombie.node.position;
      slot.node.position.set(p.x + HAND[0], p.y + HAND[1], p.z + HAND[2]);
      slot.node.scale.setScalar(0.2);
    };
    return () => {
      game.enemyFire = null;
    };
  }, [controls, pool]);

  return (
    <>
      {pool.map((slot) => (
        <Shot key={slot.id} slot={slot} controls={controls} />
      ))}
    </>
  );
}
