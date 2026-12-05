/**
 * Pantalla de carga centrada con un borojó animado (solo CSS).
 *
 * - Sin `progress`: se usa mientras se descarga el código del juego.
 * - Con `progress` (0-100): muestra la descarga real de los modelos 3D.
 * - `done`: se desvanece y deja de bloquear la pantalla.
 */
export default function LoadingScreen({ progress, done = false }) {
  const hasProgress = typeof progress === "number";
  const pct = hasProgress ? Math.round(progress) : null;

  return (
    <div
      className={`loading-screen${done ? " loading-screen--done" : ""}`}
      role="status"
      aria-live="polite"
    >
      <div className="loading-borojo" aria-hidden="true">
        <span className="loading-ring loading-ring--a" />
        <span className="loading-ring loading-ring--b" />
        <span className="loading-fruit" />
        <span className="loading-leaf" />
      </div>

      <p className="loading-title">
        CARGANDO <span>BIOHAZARD</span>
        <span className="loading-dots">
          <i>.</i><i>.</i><i>.</i>
        </span>
      </p>

      <div className="loading-bar">
        <div
          className={`loading-bar-fill${hasProgress ? "" : " loading-bar-fill--indeterminate"}`}
          style={hasProgress ? { width: `${pct}%` } : undefined}
        />
      </div>

      <small className="loading-pct">
        {hasProgress ? `${pct} %` : "PREPARANDO EL JUEGO"}
      </small>
    </div>
  );
}
