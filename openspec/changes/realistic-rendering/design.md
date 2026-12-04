## Context

`World.jsx` usa `ambientLight` 1.4 + `hemisphereLight` 1.1 + `directionalLight` sin sombras + una `pointLight` por árbol y flor en cada segmento (unas 50 luces puntuales en total), y casi todos los materiales son emisivos. El `<Canvas>` de `GameCanvas.jsx` no activa sombras ni define mapeo de tonos. El fondo es un color fijo `#030817`.

## Goals / Non-Goals

**Goals:**
- Aspecto nocturno cinematográfico con contraste real entre luz y sombra.
- Coste controlado mediante niveles de calidad.

**Non-Goals:**
- Trazado de rayos o iluminación global en tiempo real.
- Ciclo día/noche completo (se deja preparado con la luz principal como parámetro).

## Decisions

1. **Una sola luz direccional con sombras que sigue al carro** (cámara de sombras ajustada a ~40 m alrededor del jugador, mapa 2048 en Alta, 1024 en Media). Las luces puntuales por objeto se eliminan: el color de neón llega con emisivos + bloom. Alternativa: mantener las luces puntuales; se descarta porque cada luz encarece todos los materiales.

2. **HDRI con `<Environment>` de drei**, solo para reflejos (`background` aparte con degradado propio). Se puede hornear un HDRI personalizado en Blender (escena nocturna con neones, render Cycles equirectangular) para que los reflejos encajen con el estilo del juego.

3. **`@react-three/postprocessing`** con `EffectComposer`: `Bloom` con `luminanceThreshold` ≈ 1 (solo emisivos con intensidad > 1), `N8AO` para oclusión, `ToneMapping` AgX, `Vignette`, `ChromaticAberration` mínima. Alternativa: `UnrealBloomPass` de three directamente; peor integración con React.

4. **Asfalto**: textura PBR repetida (`RepeatWrapping`) cuyo desplazamiento UV se calcula desde `controls.current.distance`, en lugar de mover cada segmento con una textura propia; así no hay costuras. Charcos con `MeshReflectorMaterial` de drei solo en Alta.

5. **Partículas** con `<Points>`/`InstancedMesh` y un shader simple; cantidades 300/800/2000 por nivel.

6. **Niveles de calidad** en un objeto de configuración (`src/game/quality.js`) guardado en `localStorage`; el modo Automático usa `PerformanceMonitor` de drei.

7. **Turbo**: el FOV pasa de 65 a ~78 con interpolación; en Alta se añade un pase de desenfoque radial ligero.

## Risks / Trade-offs

- [Bloom y SSAO caros en móvil] → Baja desactiva ambos y fija `dpr` 1; Automático por defecto en móvil.
- [Sombras con dientes de sierra] → cámara de sombras pequeña que sigue al carro y `shadow-bias` ajustado.
- [La escena queda demasiado oscura al quitar la luz ambiente] → ajustar exposición del mapeo de tonos y añadir luz de relleno débil desde la cámara.

## Migration Plan

Primero mapeo de tonos y luces (sin dependencias nuevas), después postproceso, después asfalto y atmósfera. Cada paso es independiente y reversible.
