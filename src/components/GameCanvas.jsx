
import { useEffect, useRef, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";

import World from "../game/World";
import Car from "../game/Car";
import ZombieManager from "../game/ZombieManager";
import MissileSystem from "../game/MissileSystem";
import BorojoManager from "../game/BorojoManager";
import useDeviceQuality from "../game/useDeviceQuality";

function FollowCamera({ controls }) {


  useFrame(({ camera }, delta) => {
    const x = controls.current.carX;

    camera.position.x +=
      (x * 0.55 - camera.position.x) * delta * 3;

    camera.position.y +=
      (5.5 - camera.position.y) * delta * 3;

    camera.position.z +=
      (9 - camera.position.z) * delta * 3;

    camera.lookAt(x * 0.4, 0, -8);
  });

  return null;
}

function GameUpdater({ controls, onUpdate }) {
  const timer = useRef(0);

  useFrame((_, delta) => {
    const game = controls.current;

    game.distance += game.speed * delta;
    game.score = Math.floor(game.distance / 2);

    timer.current += delta;

    if (timer.current >= 0.25) {
      timer.current = 0;

      onUpdate({
        speed: Math.round(game.speed * 3.6),
        score: game.score,
        distance: Math.floor(game.distance),
        energy: 100
      });
    }
  });

  return null;
}

function GameScene({ controls, onUpdate }) {

  const [ammo, setAmmo] = useState(0);

  const addAmmo = (amount) => {
    const current = controls.current.missiles || 0;
    const total = current + amount;

    controls.current.missiles = total;
    setAmmo(total);
  };

  return (
    <>
      <World controls={controls} />

      <ZombieManager controls={controls} />

      <MissileSystem
        controls={controls}
        onAmmoChange={setAmmo}
      />

      <BorojoManager
        controls={controls}
        onCollect={() => addAmmo(5)}
      />

      <Car controls={controls} />

      <FollowCamera controls={controls} />

      <GameUpdater
        controls={controls}
        onUpdate={onUpdate}
      />
    </>
  );
}

export default function GameCanvas() {

  const quality = useDeviceQuality();

  const controls = useRef({
    left: false,
    right: false,
    speed: 18,
    boost: 0,
    hitTimer: 0,
    carX: 0,
    distance: 0,
    score: 0,
    penalties: 0,
    missiles: 0,
    zombies: []
  });

  const [hud, setHud] = useState({
    speed: 65,
    score: 0,
    distance: 0,
    energy: 100
  });

  useEffect(() => {
    const down = (e) => {
      if (e.key === "ArrowLeft" || e.key === "a")
        controls.current.left = true;

      if (e.key === "ArrowRight" || e.key === "d")
        controls.current.right = true;

      if (e.key === " " && controls.current.boost <= 0)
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
            position: [0, 5, 10],
            fov: 60
          }}
        >
          <GameScene
            controls={controls}
            onUpdate={setHud}
          />
        </Canvas>

        <div className="mobile-controls">
          <button
            onPointerDown={() => controls.current.left = true}
            onPointerUp={() => controls.current.left = false}
            onPointerLeave={() => controls.current.left = false}
            onPointerCancel={() => controls.current.left = false}
          >
            ◀
          </button>

          <button
            onPointerDown={() => controls.current.right = true}
            onPointerUp={() => controls.current.right = false}
            onPointerLeave={() => controls.current.right = false}
            onPointerCancel={() => controls.current.right = false}
          >
            ▶
          </button>

          <button
            onPointerDown={() => controls.current.boost = 3}
          >
            ⚡
          </button>
        </div>
      </div>

      <div className="live-hud">
        <span>VELOCIDAD: {hud.speed} KM/H</span>
        <span>PUNTOS: {hud.score}</span>
        <span>DISTANCIA: {hud.distance} M</span>
      </div>
    </>
  );
}
