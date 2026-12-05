
import { useRef, useState } from "react";

export function useGameState() {
  const controls = useRef({
    left: false,
    right: false,
    speed: 18,
    boost: 0,
    shield: 0,
    playerX: 0,
    distance: 0,
    score: 0
  });

  const [hud, setHud] = useState({
    speed: 65,
    score: 0,
    energy: 100,
    distance: 0
  });

  return { controls, hud, setHud };
}
