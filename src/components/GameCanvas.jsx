
import { memo, Suspense, useEffect, useRef, useState } from "react";
import { useProgress } from "@react-three/drei";
import LoadingScreen from "./LoadingScreen";
import { Canvas, useFrame } from "@react-three/fiber";

import World from "../game/World";
import Runner from "../game/Runner";
import ZombieManager from "../game/ZombieManager";
import MissileSystem from "../game/MissileSystem";
import BorojoManager from "../game/BorojoManager";
import Effects from "../game/Effects";
import useDeviceQuality from "../game/useDeviceQuality";
import PerfOverlay, { PERF_ENABLED } from "../game/PerfOverlay";

function FollowCamera({ controls }) {


  // Cámara en tercera persona, detrás y un poco por encima del corredor
  useFrame(({ camera }, delta) => {
    const x = controls.current.playerX;
    const k = Math.min(1, delta * 3);

    camera.position.x += (x * 0.6 - camera.position.x) * k;
    camera.position.y += (3.4 - camera.position.y) * k;
    camera.position.z += (6.2 - camera.position.z) * k;

    // Sacudida breve al explotar un zombie
    const game = controls.current;
    if (game.shake > 0) {
      game.shake = Math.max(0, game.shake - delta);
      const a = game.shake * 0.5;
      camera.position.x += (Math.random() - 0.5) * a;
      camera.position.y += (Math.random() - 0.5) * a;
    }

    camera.lookAt(x * 0.5, 1.1, -7);
  });

  return null;
}

function GameUpdater({ controls, onUpdate }) {
  const timer = useRef(0);

  useFrame((_, delta) => {
    const game = controls.current;

    game.distance += game.speed * delta;
    // Distancia + 25 por zombie eliminado - penalizaciones por choques
    game.score = Math.max(
      0,
      Math.floor(game.distance / 2) +
        (game.kills || 0) * 25 -
        (game.penalties || 0)
    );

    timer.current += delta;

    if (timer.current >= 0.25) {
      timer.current = 0;

      onUpdate({
        speed: Math.round(game.speed * 3.6),
        score: game.score,
        distance: Math.floor(game.distance),
        missiles: game.missiles || 0,
        kills: game.kills || 0,
        energy: 100
      });
    }
  });

  return null;
}

// memo: la HUD se actualiza 4 veces por segundo y no debe re-renderizar
// la escena 3D. La munición vive en controls.current.missiles.
const GameScene = memo(function GameScene({ controls, onUpdate }) {
  const addAmmo = (amount) => {
    controls.current.missiles = (controls.current.missiles || 0) + amount;
  };

  return (
    <>
      <World controls={controls} />

      <ZombieManager controls={controls} />

      <MissileSystem controls={controls} />

      <Effects controls={controls} />

      <BorojoManager
        controls={controls}
        onCollect={() => addAmmo(5)}
      />

      <Runner controls={controls} />

      <FollowCamera controls={controls} />

      {PERF_ENABLED && <PerfOverlay />}

      <GameUpdater
        controls={controls}
        onUpdate={onUpdate}
      />
    </>
  );
});

// Botón táctil que mantiene un flag activo mientras se presiona
function HoldButton({ controls, flag, label, aria, className }) {
  const set = (value) => () => {
    controls.current[flag] = value;
  };

  return (
    <button
      className={className}
      aria-label={aria ?? label}
      onPointerDown={set(true)}
      onPointerUp={set(false)}
      onPointerLeave={set(false)}
      onPointerCancel={set(false)}
    >
      {label}
    </button>
  );
}

// Progreso real de descarga de los modelos 3D (corredor, mundo, zombie, borojó)
function ModelsLoading() {
  const { active, progress } = useProgress();
  const done = !active && progress >= 100;
  return <LoadingScreen progress={progress} done={done} />;
}

export default function GameCanvas() {

  const quality = useDeviceQuality();

  const controls = useRef({
    left: false,
    right: false,
    speed: 18,
    boost: 0,
    hitTimer: 0,
    playerX: 0,
    distance: 0,
    score: 0,
    penalties: 0,
    missiles: 0,
    kills: 0,
    shake: 0,
    zombies: []
  });

  const [hud, setHud] = useState({
    speed: 65,
    score: 0,
    distance: 0,
    missiles: 0,
    kills: 0,
    energy: 100
  });

  useEffect(() => {
    const down = (e) => {
      if (e.key === "ArrowLeft" || e.key === "a")
        controls.current.left = true;

      if (e.key === "ArrowRight" || e.key === "d")
        controls.current.right = true;

      // Turbo: W, flecha arriba o Shift. Espacio queda solo para disparar
      // (lo escucha MissileSystem); antes también activaba el turbo.
      if (
        (e.key === "ArrowUp" || e.key === "w" || e.key === "W" || e.key === "Shift") &&
        controls.current.boost <= 0
      )
        controls.current.boost = 3;
    };

    const up = (e) => {
      if (e.key === "ArrowLeft" || e.key === "a")
        controls.current.left = false;

      if (e.key === "ArrowRight" || e.key === "d")
        controls.current.right = false;
    };

    window.addEventListener("keydown", down);
    window.addEventListener("keyup", up);

    return () => {
      window.removeEventListener("keydown", down);
      window.removeEventListener("keyup", up);
    };
  }, []);

  return (
    <>
      <div className="game-container">
        <Canvas
          shadows={quality.shadows}
          dpr={quality.pixelRatio}
          gl={{
            antialias: !quality.mobile,
            powerPreference: "high-performance",
            alpha: false,
            stencil: false
          }}
          camera={{
            position: [0, 3.4, 6.2],
            fov: 60,
            far: 200
          }}
        >
          {/* Los modelos .glb suspenden aquí; el progreso lo muestra LoadingScreen */}
          <Suspense fallback={null}>
            <GameScene
              controls={controls}
              onUpdate={setHud}
            />
          </Suspense>
        </Canvas>

        <ModelsLoading />

        <div className="mobile-controls">
          <div className="mobile-group">
            <HoldButton controls={controls} flag="left" label="◀" />
            <HoldButton controls={controls} flag="right" label="▶" />
          </div>

          <div className="mobile-group">
            <button
              aria-label="Turbo"
              onPointerDown={() => controls.current.boost = 3}
            >
              ⚡
            </button>
            <HoldButton
              controls={controls}
              flag="firing"
              label="✸"
              aria="Disparar"
              className="fire"
            />
          </div>
        </div>
      </div>

      <div className="live-hud">
        <span>VELOCIDAD: {hud.speed} KM/H</span>
        <span>PUNTOS: {hud.score}</span>
        <span>DISTANCIA: {hud.distance} M</span>
        <span>PROYECTILES: {hud.missiles}</span>
        <span>ZOMBIES: {hud.kills}</span>
      </div>
    </>
  );
}
