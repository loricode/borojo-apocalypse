## Why

El juego nació como un carro en una carretera infinita, pero la idea cambió: el protagonista ahora es una persona futurista que corre esquivando zombies y que, al recoger un borojó, obtiene 5 proyectiles para destruirlos. El intento de animar la carrera en Blender 5.3 falló porque las acciones importadas de Mixamo (`mixamo.com`) quedaron con 0 keyframes, y además había dos esqueletos en el mismo archivo. Al mismo tiempo, la versión publicada en Render va lenta en celular: el mundo tiene 624 objetos sueltos que, clonados en 4 tramos, generan unos 2 500 draw calls por fotograma.

## What Changes

- **BREAKING**: el carro (`Car.jsx`, `VELOCITY_P01.glb`) deja de usarse; el jugador es el corredor `RUNNER_F01.glb` (`Runner.jsx`). `controls.current.carX` pasa a llamarse `playerX`.
- Script `blender_scripts/corredor/crear_corredor.py` que, a partir del humano MPFB de CinematicCharacterGenerator, limpia la escena, reduce la malla a ~9 000 triángulos, viste al personaje con armadura futurista (casco con visor, peto, guanteletes, espinilleras, botas con suela de neón, mochila) unida al cuerpo como una sola malla y genera por código las acciones `Run` (bucle de 20 fotogramas) e `Idle`, sin depender de Mixamo.
- La cadencia de la animación sigue a la velocidad del juego (normal, turbo, impacto) y el corredor se inclina al esquivar y tropieza al chocar con un zombie.
- Cámara en tercera persona más cercana, a la altura de un humano.
- Rendimiento: las mallas estáticas del mundo y de los zombies se fusionan por material al cargar (`mergeByMaterial.js`); el tramo de mundo se reduce con `optimizar_mundo.py` (-77 % de triángulos); zombies, borojós y proyectiles se reciclan con un pool (`pool.js`) en vez de montarse y desmontarse; se eliminan las `pointLight` del borojó y de los proyectiles; la calidad del dispositivo se decide antes de crear el `<Canvas>`; en móvil el `dpr` baja a 0.85; medidor `?perf`.
- Botón táctil de disparo (✸) en móvil; antes solo se podía disparar con la barra espaciadora.

## Capabilities

### New Capabilities
- `player-runner`: personaje jugable, su animación, sus controles y la cámara que lo sigue.
- `mobile-performance`: límites de draw calls, luces y resolución para que el juego sea fluido en celular.

### Modified Capabilities
<!-- Aún no hay specs archivados en openspec/specs/. El change `driving-feel-and-impacts` (vehicle-handling) queda obsoleto con este cambio. -->

## Impact

- Código: `src/game/Runner.jsx`, `mergeByMaterial.js`, `pool.js`, `PerfOverlay.jsx` (nuevos), `ZombieManager.jsx`, `BorojoManager.jsx`, `GameCanvas.jsx`, `World.jsx`, `Zombie.jsx`, `Borojo.jsx`, `MissileSystem.jsx`, `useDeviceQuality.jsx`, `index.css`, `App.jsx`.
- Modelos: nuevo `public/models/RUNNER_F01.glb` (589 KB, 12 572 triángulos, 1 malla con 6 materiales, 64 huesos, 2 animaciones). `VELOCITY_P01.glb` (458 KB) puede retirarse de `public/` cuando se borre `Car.jsx`.
- Rendimiento (medido con `?perf`): draw calls por fotograma de ~2 900 a 67; triángulos de ~380 000 a ~96 500 (mundo 365 824 → 85 868 en 4 tramos). Sin recompilaciones de shaders al aparecer borojós o proyectiles y sin montar componentes React durante la partida.
- Descarga: +469 KB por el corredor y -1.8 MB por el mundo optimizado; el juego descarga 665 KB de modelos comprimidos con Meshopt/WebP (`BIOHAZARD_WORLD_V3.glb` y `VELOCITY_P01.glb` quedan en `public/` sin usarse). 
