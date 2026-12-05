## Why

Aunque los modelos mejoren, la escena seguirá viéndose plana: no hay sombras, la luz ambiente está muy alta (1.4 + hemisférica), todo emite luz propia, no hay reflejos ni postproceso, y el cielo es un color fijo. El realismo depende tanto de la luz como de la geometría, y este cambio es barato comparado con su efecto visual.

## What Changes

- Luz principal (luna o sol) con sombras dinámicas que siguen al carro; se baja la luz ambiente.
- Iluminación por imagen (HDRI) para reflejos realistas en la pintura metálica del carro y los edificios; HDRI horneado desde Blender o de una biblioteca libre (Poly Haven).
- Mapeo de tonos cinematográfico (ACES/AgX) y espacio de color correcto.
- Postproceso: bloom solo en partes emisivas (faros, neón, borojó), oclusión ambiental (SSAO/N8AO), desenfoque de movimiento ligero con turbo, viñeta y aberración cromática sutil.
- Asfalto con textura PBR (rugosidad, normales, charcos que reflejan neón) y marcas viales con desgaste.
- Cielo y atmósfera: niebla volumétrica con altura, partículas de polvo/ceniza, lluvia opcional.
- Selector de calidad gráfica (Baja / Media / Alta) con ajuste automático según los FPS.

## Capabilities

### New Capabilities
- `rendering-quality`: iluminación, sombras, materiales, postproceso y niveles de calidad gráfica.
- `environment-atmosphere`: cielo, niebla, clima y partículas ambientales de la carretera.

### Modified Capabilities
<!-- Aún no hay specs en openspec/specs/. -->

## Impact

- Código: `src/game/World.jsx` (luces, niebla, asfalto), `src/components/GameCanvas.jsx` (configuración de `<Canvas>`, efectos), `src/App.jsx` (menú de calidad).
- Dependencias: `@react-three/postprocessing` y `postprocessing`; `n8ao` opcional.
- Archivos: `public/hdri/*.hdr` (≤ 2 MB, 1k-2k), `public/textures/asphalt/*` (≤ 1.5 MB).
- Rendimiento: el postproceso cuesta GPU. Calidad Alta solo en escritorio; Baja sin SSAO, sin sombras dinámicas y con `dpr` 1. El ajuste automático evita caer por debajo de 50 FPS.
- Depende de forma opcional de `blender-asset-pipeline` (los materiales PBR de los modelos aprovechan al máximo el HDRI), pero puede aplicarse antes.
