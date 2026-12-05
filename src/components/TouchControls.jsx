import { useRef } from "react";

/**
 * Mando táctil para celular.
 *
 * - Cruceta izquierda/derecha en una sola pieza: se puede deslizar el pulgar
 *   de un lado al otro sin levantarlo, como en un mando real.
 * - Botones de acción (turbo y disparo) independientes: funcionan a la vez
 *   que la cruceta (multitáctil).
 * - Captura del puntero: si el dedo se sale del botón, el botón no se queda
 *   "pegado" ni se pierde el soltar.
 * - Sin selección de texto, menú de copiar, lupa ni zoom por doble toque
 *   (ver .touch-controls en index.css y el preventDefault de contextmenu).
 * - Vibración corta al pulsar (Android) y estado visual de pulsado aplicado
 *   directamente al DOM, sin re-renderizar React.
 */

const vibrate = (ms = 8) => {
  if (navigator.vibrate) navigator.vibrate(ms);
};

const noMenu = (e) => e.preventDefault();

function IconArrow({ dir }) {
  return (
    <svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true">
      <path
        d={dir === "left" ? "M15.5 4.5 7 12l8.5 7.5" : "M8.5 4.5 17 12l-8.5 7.5"}
        fill="none"
        stroke="currentColor"
        strokeWidth="3"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function IconBolt() {
  return (
    <svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true">
      <path
        d="M13.5 2 5 13.2h5.6L9.8 22 19 10.4h-5.7L13.5 2Z"
        fill="currentColor"
        stroke="currentColor"
        strokeWidth="1.2"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function IconFire() {
  // Mira de disparo
  return (
    <svg viewBox="0 0 24 24" width="32" height="32" aria-hidden="true">
      <circle cx="12" cy="12" r="7.2" fill="none" stroke="currentColor" strokeWidth="2.2" />
      <circle cx="12" cy="12" r="2.6" fill="currentColor" />
      <path
        d="M12 1.8v4.4M12 17.8v4.4M1.8 12h4.4M17.8 12h4.4"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
      />
    </svg>
  );
}

// Cruceta horizontal: el lado lo decide la posición del dedo
function DPad({ controls }) {
  const pad = useRef(null);
  const side = useRef(0); // -1 izquierda, 1 derecha, 0 nada

  const apply = (next) => {
    if (side.current === next) return;
    side.current = next;
    const game = controls.current;
    game.left = next === -1;
    game.right = next === 1;
    pad.current.dataset.side = next === -1 ? "left" : next === 1 ? "right" : "";
    if (next !== 0) vibrate(6);
  };

  const fromEvent = (e) => {
    const r = pad.current.getBoundingClientRect();
    return e.clientX < r.left + r.width / 2 ? -1 : 1;
  };

  return (
    <div
      ref={pad}
      className="dpad"
      role="group"
      aria-label="Moverse a izquierda o derecha"
      onContextMenu={noMenu}
      onPointerDown={(e) => {
        e.preventDefault();
        e.currentTarget.setPointerCapture(e.pointerId);
        apply(fromEvent(e));
      }}
      onPointerMove={(e) => {
        if (side.current !== 0) apply(fromEvent(e));
      }}
      onPointerUp={() => apply(0)}
      onPointerCancel={() => apply(0)}
      onLostPointerCapture={() => apply(0)}
    >
      <span className="dpad-half dpad-left">
        <IconArrow dir="left" />
      </span>
      <span className="dpad-divider" />
      <span className="dpad-half dpad-right">
        <IconArrow dir="right" />
      </span>
    </div>
  );
}

// Botón de acción: onPress al tocar, onRelease al soltar
function ActionButton({ label, className, onPress, onRelease, children, badge }) {
  const press = (e) => {
    e.preventDefault();
    e.currentTarget.setPointerCapture(e.pointerId);
    e.currentTarget.classList.add("is-pressed");
    vibrate(10);
    onPress?.();
  };

  const release = (e) => {
    e.currentTarget.classList.remove("is-pressed");
    onRelease?.();
  };

  return (
    <button
      type="button"
      className={`action-btn ${className}`}
      aria-label={label}
      onContextMenu={noMenu}
      onPointerDown={press}
      onPointerUp={release}
      onPointerCancel={release}
      onLostPointerCapture={release}
    >
      {children}
      {badge !== undefined && <span className="action-badge">{badge}</span>}
    </button>
  );
}

export default function TouchControls({ controls, missiles }) {
  return (
    <div className="touch-controls" onContextMenu={noMenu}>
      <DPad controls={controls} />

      <div className="action-group">
        <ActionButton
          label="Turbo"
          className="action-boost"
          onPress={() => {
            if (controls.current.boost <= 0) controls.current.boost = 3;
          }}
        >
          <IconBolt />
        </ActionButton>

        <ActionButton
          label="Disparar"
          className={`action-fire${missiles > 0 ? "" : " is-empty"}`}
          badge={missiles}
          onPress={() => (controls.current.firing = true)}
          onRelease={() => (controls.current.firing = false)}
        >
          <IconFire />
        </ActionButton>
      </div>
    </div>
  );
}
