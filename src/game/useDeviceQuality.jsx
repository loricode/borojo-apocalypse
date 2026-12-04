
import { useEffect, useState } from "react";

export default function useDeviceQuality() {
  const [quality, setQuality] = useState({
    mobile: false,
    pixelRatio: 1,
    shadows: true,
    particles: true,
    scenery: 12
  });

  useEffect(() => {
    const mobile =
      window.matchMedia("(max-width: 768px)").matches ||
      navigator.maxTouchPoints > 0;

    setQuality({
      mobile,
      pixelRatio: mobile ? 1 : Math.min(window.devicePixelRatio, 1.5),
      shadows: !mobile,
      particles: !mobile,
      scenery: mobile ? 5 : 12
    });
  }, []);

  return quality;
}
