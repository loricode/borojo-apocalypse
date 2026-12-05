## Why

Todo lo que se ve en el juego (carro, zombies, edificios, árboles, borojó) está construido con cajas, esferas y conos de Three.js escritos a mano. Eso limita el realismo: no hay silueta reconocible, ni texturas, ni animaciones con esqueleto. Blender 5.3 ya está instalado en el PC, así que es el momento de crear un flujo fijo Blender → .glb → juego, antes de que aparezcan más objetos (armas, esferas, vehículos del garaje) que habría que rehacer después.

## What Changes

- Nueva carpeta `blender/` con los archivos fuente `.blend` (carro, zombie, borojó, edificio, árbol, esfera de escudo) y convenciones de nombres, escala y orientación.
- Script de exportación por línea de comandos (`blender --background --python`) que exporta cada `.blend` a `public/models/*.glb` con texturas PBR comprimidas, sin abrir la interfaz.
- Script `npm run models` que llama a Blender y luego optimiza los `.glb` (compresión de mallas y texturas).
- Los componentes `Car`, `Zombie`, `Borojo` y el paisaje de `World` cargan los modelos `.glb`; las figuras geométricas actuales quedan como respaldo mientras el modelo carga o si falla.
- Zombies con esqueleto y animaciones (caminar, correr, recibir impacto) hechas en Blender y reproducidas en el juego.
- Carro con ruedas como objetos separados para que puedan girar y moverse con la suspensión.
- Escena de carga (pantalla de progreso) mientras se descargan los modelos.

## Capabilities

### New Capabilities
- `asset-pipeline`: cómo se producen, exportan, optimizan y validan los modelos 3D del juego a partir de Blender.
- `model-loading`: cómo el juego carga, muestra, anima y sustituye por respaldo los modelos 3D.

### Modified Capabilities
<!-- Aún no hay specs en openspec/specs/. -->

## Impact

- Código: `src/game/Car.jsx`, `Zombie.jsx`, `ZombieManager.jsx`, `Borojo.jsx`, `World.jsx`, `src/components/GameCanvas.jsx` (Suspense + pantalla de carga).
- Nuevos archivos: `blender/*.blend`, `blender/export_all.py`, `public/models/*.glb`, `scripts/build-models.mjs`.
- Dependencias de desarrollo: `@gltf-transform/cli` (optimización). Se usan `useGLTF` y `useAnimations` de drei, ya instalado.
- Rendimiento: descarga inicial objetivo ≤ 8 MB en total; carro ≤ 30 000 triángulos, zombie ≤ 8 000, edificios ≤ 3 000 cada uno. Los zombies y el paisaje usan instancias para mantener 60 FPS.
- Flujo de trabajo: modificar un modelo pasa a ser editar el `.blend` y ejecutar `npm run models`.
