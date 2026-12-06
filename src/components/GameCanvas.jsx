
import { memo, Suspense, useCallback, useEffect, useRef, useState } from "react";
import { useProgress } from "@react-three/drei";
import LoadingScreen from "./LoadingScreen";
import TouchControls from "./TouchControls";
import { Canvas, useFrame } from "@react-three/fiber";

import World from "../game/World";
import Runner from "../game/Runner";
import ZombieManager from "../game/ZombieManager";
import MissileSystem from "../game/MissileSystem";
import BorojoManager from "../game/BorojoManager";
import EnemyFire from "../game/EnemyFire";
import { BOROJO_HEAL, heal, MAX_HEALTH } from "../game/health";
import Effects from "../game/Effects";
import useDeviceQuality from "../game/useDeviceQuality";
import PerfOverlay, { PERF_ENABLED } from "../game/PerfOverlay";

const BASE_FOV = 60;   // vertical, en pantallas apaisadas
const MAX_FOV = 75;    // tope en vertical (móvil): más deforma la imagen

function FollowCamera({ controls }) {
  const aspect = useRef(0);
  const narrow = useRef(0); // 0 = apaisada, 1 = móvil en vertical

  // Cámara en tercera persona, detrás y un poco por encima del corredor
  useFrame(({ camera }, delta) => {
    // En vertical el ángulo horizontal se queda muy estrecho y el corredor
    // salía de cuadro en los extremos: se abre el FOV para mantener el ancho
    // de visión, y la cámara sigue más (y más rápido) al corredor de lado.
    if (camera.aspect !== aspect.current) {
      aspect.current = camera.aspect;
      const keepWidth =
        2 * Math.atan(Math.tan((BASE_FOV / 2) * (Math.PI / 180)) / camera.aspect) * (180 / Math.PI);
      camera.fov = Math.min(MAX_FOV, Math.max(BASE_FOV, keepWidth));
      camera.updateProjectionMatrix();
      narrow.current = Math.min(1, Math.max(0, (1 - camera.aspect) / 0.5));
    }

    const t = narrow.current;
    const follow = 0.6 + 0.25 * t;     // 0.6 apaisada -> 0.85 vertical
    const look = 0.5 + 0.3 * t;        // giro hacia el centro de la calle
    const x = controls.current.playerX;
    const k = Math.min(1, delta * 3);
    const kx = Math.min(1, delta * (3 + 7 * t));

    camera.position.x += (x * follow - camera.position.x) * kx;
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

    camera.lookAt(x * look, 1.1, -7);
  });

  return null;
}

const GAME_OVER_DELAY = 1.2; // s de caída del corredor antes de la pantalla final

// Estado inicial de una partida (también al volver a jugar)
const newGame = () => ({
  left: false,
  right: false,
  firing: false,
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
  health: MAX_HEALTH,
  over: false,
  overT: 0,
  flash: null
});

const hudFrom = (game) => ({
  speed: Math.round(game.speed * 3.6),
  score: game.score,
  distance: Math.floor(game.distance),
  missiles: game.missiles || 0,
  kills: game.kills || 0,
  health: Math.ceil(game.health),
  flash: game.flash
});

function GameUpdater({ controls, onUpdate, onGameOver }) {
  const timer = useRef(0);
  const lastFlash = useRef(null);

  useFrame((_, delta) => {
    const game = controls.current;

    // Fin de partida: se deja ver la caída y luego la pantalla final
    if (game.over) {
      game.overT += delta;
      if (game.overT >= GAME_OVER_DELAY && !game.overShown) {
        game.overShown = true;
        onUpdate(hudFrom(game));
        onGameOver();
      }
      return;
    }

    game.distance += game.speed * delta;
    // Distancia + 25 por zombie eliminado - penalizaciones por choques
    game.score = Math.max(
      0,
      Math.floor(game.distance / 2) +
        (game.kills || 0) * 25 -
        (game.penalties || 0)
    );

    timer.current += delta;

    // La HUD se refresca 4 veces por segundo, o al instante tras un golpe o
    // una curación para que el destello y la barra vayan a la par
    if (timer.current >= 0.25 || game.flash !== lastFlash.current) {
      timer.current = 0;
      lastFlash.current = game.flash;
      onUpdate(hudFrom(game));
    }
  });

  return null;
}

// memo: la HUD se actualiza 4 veces por segundo y no debe re-renderizar
// la escena 3D. La munición vive en controls.current.missiles.
const GameScene = memo(function GameScene({ controls, onUpdate, onGameOver }) {
  // Todo borojó da 5 proyectiles; los de anillos verdes además dan vida
  const collect = (heals) => {
    const game = controls.current;
    game.missiles = (game.missiles || 0) + 5;
    if (heals) heal(game, BOROJO_HEAL);
  };

  return (
    <>
      <World controls={controls} />

      <ZombieManager controls={controls} />

      <MissileSystem controls={controls} />

      <EnemyFire controls={controls} />

      <Effects controls={controls} />

      <BorojoManager
        controls={controls}
        onCollect={collect}
      />

      <Runner controls={controls} />

      <FollowCamera controls={controls} />

      {PERF_ENABLED && <PerfOverlay />}

      <GameUpdater
        controls={controls}
        onUpdate={onUpdate}
        onGameOver={onGameOver}
      />
    </>
  );
});

// Progreso real de descarga de los modelos 3D (corredor, mundo, zombie, borojó)
function ModelsLoading() {
  const { active, progress } = useProgress();
  const done = !active && progress >= 100;
  return <LoadingScreen progress={progress} done={done} />;
}

function HealthBar({ health }) {
  const level = health > 50 ? "ok" : health > 25 ? "warn" : "low";
  return (
    <div className={`health-hud health-hud--${level}`} aria-label={`Vida ${health}%`}>
      <span className="health-label">VIDA</span>
      <span className="health-track">
        <span className="health-fill" style={{ width: `${health}%` }} />
      </span>
      <span className="health-value">{health}%</span>
    </div>
  );
}

export default function GameCanvas() {

  const quality = useDeviceQuality();

  const controls = useRef(null);
  if (controls.current == null) controls.current = newGame();

  const [hud, setHud] = useState(() => hudFrom(newGame()));
  const [gameOver, setGameOver] = useState(false);
  const [round, setRound] = useState(0); // al cambiar, se vuelve a montar la escena

  const showGameOver = useCallback(() => setGameOver(true), []);

  // Volver a jugar: estado nuevo y escena montada de cero (los modelos ya
  // están en caché, así que es inmediato)
  const restart = () => {
    const game = controls.current;
    for (const key of Object.keys(game)) delete game[key];
    Object.assign(game, newGame());
    setHud(hudFrom(game));
    setGameOver(false);
    setRound((r) => r + 1);
  };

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
          // Con la pantalla final delante la escena se congela (ahorra batería)
          frameloop={gameOver ? "never" : "always"}
          camera={{
            position: [0, 3.4, 6.2],
            fov: 60,
            far: 200
          }}
        >
          {/* Los modelos .glb suspenden aquí; el progreso lo muestra LoadingScreen */}
          <Suspense fallback={null}>
            <GameScene
              key={round}
              controls={controls}
              onUpdate={setHud}
              onGameOver={showGameOver}
            />
          </Suspense>
        </Canvas>

        <ModelsLoading />

        {!gameOver && <TouchControls controls={controls} missiles={hud.missiles} />}
      </div>

      <HealthBar health={hud.health} />

      {/* Destello rojo al recibir daño, verde al curarse */}
      {hud.flash && (
        <div key={hud.flash.n} className={`screen-flash screen-flash--${hud.flash.type}`} />
      )}

      {gameOver && (
        <div className="game-over" role="dialog" aria-labelledby="game-over-title">
          <div className="game-over-card">
            <h2 id="game-over-title">FIN DEL JUEGO</h2>
            <p className="game-over-sub">Los zombies te alcanzaron</p>
            <div className="game-over-stats">
              <div>
                <strong>{(hud.distance / 1000).toFixed(2)} KM</strong>
                <small>RECORRIDO</small>
              </div>
              <div>
                <strong>{hud.kills}</strong>
                <small>ZOMBIES ANIQUILADOS</small>
              </div>
            </div>
            <p className="game-over-question">¿Quieres volver a jugar?</p>
            <button className="game-over-btn" onClick={restart} autoFocus>
              VOLVER A JUGAR
            </button>
          </div>
        </div>
      )}

      <div className="live-hud">
        <span>RECORRIDO: {(hud.distance / 1000).toFixed(2)} KM</span>
        <span>ZOMBIES ANIQUILADOS: {hud.kills}</span>
      </div>
    </>
  );
}
