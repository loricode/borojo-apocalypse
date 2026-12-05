import { useEffect, useRef } from "react";
import { useFrame, useThree } from "@react-three/fiber";

/**
 * Medidor de rendimiento. Se activa añadiendo ?perf a la URL, por ejemplo
 * https://tu-juego.onrender.com/?perf — útil para probar en el celular.
 * Escribe directamente en el DOM (sin estado React) cada 0.5 s.
 */
export const PERF_ENABLED =
  typeof window !== "undefined" &&
  new URLSearchParams(window.location.search).has("perf");

export default function PerfOverlay() {
  const gl = useThree((state) => state.gl);
  const box = useRef(null);
  const acc = useRef({ time: 0, frames: 0, worst: 0 });

  useEffect(() => {
    const el = document.createElement("div");
    el.style.cssText =
      "position:fixed;top:8px;right:8px;z-index:50;padding:6px 8px;" +
      "font:11px/1.4 monospace;color:#00ffb3;background:#000c;" +
      "border:1px solid #00ffb355;border-radius:6px;pointer-events:none;white-space:pre";
    document.body.appendChild(el);
    box.current = el;
    return () => el.remove();
  }, []);

  useFrame((_, delta) => {
    const a = acc.current;
    a.time += delta;
    a.frames += 1;
    a.worst = Math.max(a.worst, delta);

    if (a.time < 0.5 || !box.current) return;

    const info = gl.info;
    box.current.textContent =
      `FPS ${Math.round(a.frames / a.time)}  peor ${Math.round(a.worst * 1000)} ms\n` +
      `draw calls ${info.render.calls}\n` +
      `triángulos ${info.render.triangles.toLocaleString("es")}\n` +
      `geometrías ${info.memory.geometries}  programas ${info.programs?.length ?? "-"}`;

    a.time = 0;
    a.frames = 0;
    a.worst = 0;
  });

  return null;
}
