import { lazy, Suspense } from "react";
import "./index.css";
import LoadingScreen from "./components/LoadingScreen";


const GameCanvas = lazy(() => import("./components/GameCanvas"));


 function App() {

  

  return (
    <main className="game-screen">

      {/* Mientras se descarga el código del juego */}
      <Suspense fallback={<LoadingScreen />}>
        <GameCanvas />
      </Suspense>

    </main>
  );
}

export default App;