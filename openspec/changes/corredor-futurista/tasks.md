## 1. Corredor en Blender

- [x] 1.1 Script `crear_corredor.py`: limpiar escena, quitar shape keys, aplicar máscara, reducir a ~9 000 triángulos y dejar 4 pesos por vértice
- [x] 1.2 Traje, casco con visor, mochila, hombreras y bandas de neón pegadas a huesos
- [x] 1.3 Acciones procedurales `Run` (20 f, bucle) e `Idle` (60 f) y exportación por pistas NLA
- [x] 1.4 Vista previa con `--preview` (lado, frente y espalda) y revisión visual del ciclo
- [x] 1.5 Brazos más separados del cuerpo en `Run` y armadura completa (casco con aleta, peto, collar, cinturón, guanteletes, guantes, musleras, rodilleras, espinilleras y botas con suela de neón); traje en dos tonos
- [x] 1.6 Accesorios unidos al cuerpo con peso 1.0 a su hueso: el corredor es 1 malla con 6 materiales (6 draw calls, 12 572 triángulos)

## 2. Juego

- [x] 2.1 `Runner.jsx` con `useAnimations`, cadencia según velocidad, inclinación y tropiezo
- [x] 2.2 Sustituir `Car` por `Runner` en `GameCanvas.jsx` y renombrar `carX` → `playerX`
- [x] 2.3 Cámara de tercera persona y radio de colisión de zombies adaptado a una persona
- [x] 2.4 Botón táctil de disparo y textos de controles
- [x] 2.4i Mando táctil (`TouchControls.jsx`): cruceta deslizable, botones de acción multitáctiles con captura de puntero, iconos SVG centrados, munición en el botón de disparo, vibración, sin selección de texto ni menú de copiar
- [x] 2.4b Corregir: Espacio activaba el turbo además de disparar; el turbo pasa a W / ↑ / Shift
- [x] 2.4c Borojó futurista `crear_borojo.py`: fruto con texturas horneadas en Cycles (color, emisión de vetas, normal 1024 px), cáliz, base tecnológica y anillos `Anillo_A`/`Anillo_B` que giran en el juego (5 500 triángulos, 646 KB)
- [x] 2.4d Pantalla de carga centrada y animada (`LoadingScreen.jsx`) con el progreso real de descarga de los modelos (`useProgress`)
- [x] 2.4e Impacto de misil: el zombie desaparece en 0.15 s ("pop") tapado por la explosión, explosión (destello, fuego, nube tóxica, onda, chispas, humo), sangre verde que salpica y deja manchas en el asfalto, sacudida de cámara (`Effects.jsx`, sin luces, partículas instanciadas y pools)
- [x] 2.4f Puntuación: +25 por zombie eliminado y las penalizaciones por choque ahora sí restan; contador ZOMBIES en la HUD
- [x] 2.4h Colisión misil-zombie por pasos con interpolación del zombie: no se atraviesan a pocos FPS (verificado a 3-9 FPS con disparos reales). Explosión más grande cuanto más lejos ocurre
- [x] 2.4g Corregir texto encimado: la HUD inferior pasa a un recuadro sobre el pie de página
- [ ] 2.5 Borrar `Car.jsx` y `public/models/VELOCITY_P01.glb` cuando ya no se necesiten como referencia
- [ ] 2.6 Animación de disparo (brazo extendido) y de impacto en Blender

## 3. Rendimiento móvil

- [x] 3.1 `mergeByMaterial.js` aplicado al mundo y a los zombies
- [x] 3.2 Quitar `pointLight` de borojó y proyectiles; reducir segmentos de sus esferas
- [x] 3.3 `useDeviceQuality` síncrono, sin sombras y `dpr` ≤ 0.85 en móvil
- [x] 3.4 Comprimir los `.glb` con `npm run models:optimize` (`scripts/optimize-models.mjs`: Meshopt + WebP): descarga de modelos 2.78 MB → 665 KB, medida en el navegador; `mergeByMaterial` pasa a float los atributos cuantizados
- [x] 3.5 Reducir triángulos del mundo: `optimizar_mundo.py` genera `BIOHAZARD_WORLD_V3_OPT.glb` (91 456 → 21 467 triángulos, 2.9 MB → 1.1 MB)
- [x] 3.6 Reutilizar zombies, borojós y proyectiles con un pool (`pool.js`) en lugar de montar/desmontar componentes React
- [x] 3.7 Quitar el estado `ammo` de `GameScene` y memorizar la escena para que la HUD no la re-renderice; munición visible en la HUD

## 4. Verificación

- [x] 4.1 Medidor `?perf` (`PerfOverlay.jsx`): FPS, peor fotograma, draw calls y triángulos. Medido en escritorio: 67 draw calls, 96 520 triángulos
- [ ] 4.1b Anotar FPS reales con `?perf` en un celular de gama media sobre la versión de Render
- [ ] 4.2 Verificación visual con `npm run dev` en escritorio y móvil (dispositivo real, no solo emulación)
