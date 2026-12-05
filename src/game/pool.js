/**
 * Pool de objetos para el juego.
 *
 * En lugar de montar y desmontar componentes React cada vez que aparece un
 * zombie, un borojó o un proyectil (setState → render → crear Object3D →
 * recolector de basura), se montan N "ranuras" una sola vez y se reciclan:
 * activar = colocar y hacer visible; liberar = ocultar.
 */
export function createPool(size, extra = {}) {
  return Array.from({ length: size }, (_, id) => ({
    id,
    node: null, // Object3D, lo asigna el componente al montarse
    active: false,
    ...extra
  }));
}

export function acquire(pool) {
  const slot = pool.find((s) => !s.active);
  if (!slot || !slot.node) return null;
  slot.active = true;
  slot.node.visible = true;
  return slot;
}

export function release(slot) {
  slot.active = false;
  if (slot.node) slot.node.visible = false;
}

export function countActive(pool) {
  let n = 0;
  for (const s of pool) if (s.active) n++;
  return n;
}
