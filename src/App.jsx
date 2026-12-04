import { lazy, Suspense } from "react";
import "./index.css";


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
  <Suspense fallback={<div>Cargando BIOHAZARD...</div>}>
       <GameCanvas /> 
  
  </Suspense>

      <div className="game-footer">
        <span>WASD / FLECHAS PARA CONDUCIR</span>
        <span>SUPERVIVE. ACELERA. SOBREVIVE.</span>
      </div>

    </main>
  );
}

export default App;