/**
 * Vida del corredor. Todo vive en controls.current (game):
 *   game.health   0..MAX_HEALTH
 *   game.hitTimer segundos de invulnerabilidad tras un golpe (y de frenazo)
 *   game.over     true al llegar a 0: se acaba la partida
 *   game.flash    { type: "hit" | "heal", n } para el destello de la HUD
 */
export const MAX_HEALTH = 100;
export const ZOMBIE_HIT_DAMAGE = 25;     // chocar con un zombie
export const ZOMBIE_SHOT_DAMAGE = 15;    // proyectil de un zombie
export const BOROJO_HEAL = 25;           // borojó de vida (anillos verdes)
const INVULNERABLE_TIME = 2.5;

let flashN = 0;

// Devuelve true si el golpe contó (no estaba invulnerable ni muerto)
export function damage(game, amount) {
  if (game.over || game.hitTimer > 0) return false;

  game.health = Math.max(0, game.health - amount);
  game.hitTimer = INVULNERABLE_TIME;
  game.shake = Math.max(game.shake || 0, 0.35);
  game.flash = { type: "hit", n: ++flashN };

  if (game.health <= 0) game.over = true;
  return true;
}

export function heal(game, amount) {
  if (game.over) return;
  game.health = Math.min(MAX_HEALTH, game.health + amount);
  game.flash = { type: "heal", n: ++flashN };
}
