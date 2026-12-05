
import { useState } from "react";

// Se calcula en el primer render: el <Canvas> no debe crearse con sombras
// activadas en móvil y luego cambiarlas (el renderer ya quedó configurado).
function detectQuality() {
  const mobile =
    window.matchMedia("(max-width: 768px)").matches ||
    navigator.maxTouchPoints > 0;

  return {
    mobile,
    // En móvil se renderiza por debajo de 1:1; la diferencia casi no se ve
    pixelRatio: mobile
      ? Math.min(window.devicePixelRatio, 0.85)
      : Math.min(window.devicePixelRatio, 1.5),
    shadows: false,
    particles: !mobile,
    scenery: mobile ? 5 : 12
  };
}

export default function useDeviceQuality() {
  const [quality] = useState(detectQuality);
  return quality;
}
