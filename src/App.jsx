import { lazy, Suspense } from "react";
import "./index.css";
import LoadingScreen from "./components/LoadingScreen";


const GameCanvas = lazy(() => import("./components/GameCanvas"));


 function App() {

  

  return (
    <main className="game-screen">

      <header className="game-header">
        <div className="game-logo">
          BOROJO <span>APOCALYPSE</span>
        </div>

        <div className="online-status">
          <span className="online-dot" />
          MODO DEMOSTRACIÓN
        </div>
      </header>

      <section className="game-hud">
        <div className="hud-item">
          <small>VELOCIDAD</small>
          <strong>120 KM/H</strong>
        </div>

        <div className="hud-item">
          <small>ENERGÍA</small>
          <strong>100%</strong>
        </div>

        <div className="hud-item">
          <small>ESCUDO</small>
          <strong>ACTIVO</strong>
        </div>
      </section>
      {/* Mientras se descarga el código del juego */}
      <Suspense fallback={<LoadingScreen />}>
        <GameCanvas />
      </Suspense>

      <div className="game-footer">
        <span>A-D / ← → ESQUIVAR · W / ↑ TURBO · ESPACIO DISPARA</span>
        <span>SUPERVIVE. ACELERA. SOBREVIVE.</span>
      </div>

    </main>
  );
}

export default App;