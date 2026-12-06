import { useEffect, useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { useAnimations, useGLTF } from "@react-three/drei";
import { SkeletonUtils } from "three-stdlib";

const MODEL = "/models/RUNNER_F01.glb";

// Velocidades del juego (m/s)
const SPEED_NORMAL = 18;
const SPEED_BOOST = 32;
const SPEED_HIT = 7;

const LATERAL_SPEED = 8;
const LIMIT_X = 5.5;

// El ciclo "Run" se diseñó para ~SPEED_NORMAL: a más velocidad, más cadencia
const BASE_CADENCE = 1.15;

export default function Runner({ controls }) {
  const root = useRef();
  const body = useRef();
  const stumble = useRef(0);
  const wasHit = useRef(false);
  const runAction = useRef(null);

  const { scene, animations } = useGLTF(MODEL);

  const model = useMemo(() => {
    const clone = SkeletonUtils.clone(scene);
    clone.traverse((o) => {
      if (o.isMesh) {
        // El esqueleto se mueve fuera de la caja original del modelo
        o.frustumCulled = false;
      }
    });
    return clone;
  }, [scene]);

  const { actions } = useAnimations(animations, body);

  useEffect(() => {
    const run = actions.Run;
    if (!run) return;
    run.reset().fadeIn(0.2).play();
    runAction.current = run;
    return () => {
      runAction.current = null;
      run.fadeOut(0.2);
    };
  }, [actions]);

  useFrame((_, delta) => {
    if (!root.current || !controls.current) return;

    const game = controls.current;

    // Sin vida: se detiene y cae de bruces; ya no esquiva ni corre
    if (game.over) {
      game.speed = 0;
      const k = Math.min(1, delta * 5);
      root.current.rotation.x += (-1.45 - root.current.rotation.x) * k;
      root.current.rotation.z *= 1 - k;
      if (runAction.current) runAction.current.timeScale *= 1 - k;
      return;
    }

    // Tropiezo una sola vez por impacto
    if (game.hitTimer > 0 && !wasHit.current) {
      wasHit.current = true;
      stumble.current = 0.45;
    }

    if (game.hitTimer > 0) {
      game.hitTimer = Math.max(0, game.hitTimer - delta);
    } else {
      wasHit.current = false;
    }

    if (game.boost > 0) {
      game.boost = Math.max(0, game.boost - delta);
    }

    game.speed =
      game.hitTimer > 0
        ? SPEED_HIT
        : game.boost > 0
        ? SPEED_BOOST
        : SPEED_NORMAL;

    // Cadencia de la animación según la velocidad
    const run = runAction.current;
    if (run) {
      const target = BASE_CADENCE * (game.speed / SPEED_NORMAL);
      run.timeScale +=
        (Math.max(0.55, target) - run.timeScale) * Math.min(1, delta * 6);
    }

    // Movimiento lateral
    const x = root.current.position.x;
    let next = x;
    if (game.left) next -= LATERAL_SPEED * delta;
    if (game.right) next += LATERAL_SPEED * delta;
    next = Math.max(-LIMIT_X, Math.min(LIMIT_X, next));
    root.current.position.x = next;
    game.playerX = next;

    // Inclinación y orientación al esquivar
    const dir = game.left ? 1 : game.right ? -1 : 0;
    const k = Math.min(1, delta * 8);
    root.current.rotation.z += (dir * 0.1 - root.current.rotation.z) * k;
    root.current.rotation.y += (dir * 0.25 - root.current.rotation.y) * k;

    // Tropiezo breve al chocar con un zombie (se inclina hacia delante)
    if (stumble.current > 0) {
      stumble.current = Math.max(0, stumble.current - delta);
      root.current.rotation.x =
        -Math.sin((stumble.current / 0.45) * Math.PI) * 0.35;
    } else {
      root.current.rotation.x *= 1 - k;
    }
  });

  return (
    <group ref={root} position={[0, 0, 0]}>
      {/* El modelo mira hacia +Z (cámara); el jugador corre hacia -Z */}
      <group ref={body} rotation={[0, Math.PI, 0]}>
        <primitive object={model} />
      </group>
    </group>
  );
}

useGLTF.preload(MODEL);
