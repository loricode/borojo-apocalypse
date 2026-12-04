## Context

Hoy cada objeto es un árbol de `<mesh>` con geometrías primitivas (ver `src/game/Car.jsx`, `Zombie.jsx`, `World.jsx`). `World.jsx` repite 12 objetos de paisaje y varias `pointLight` en cada uno de los 4 segmentos de carretera, y `ZombieManager` crea un componente React por zombie. Blender 5.3 está instalado en `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` y trae Python 3.13 integrado.

## Goals / Non-Goals

**Goals:**
- Un único comando reproducible para pasar de `.blend` a `.glb` optimizado.
- Sustituir las figuras primitivas por modelos sin cambiar la lógica del juego (colisiones, velocidad, puntuación).

**Non-Goals:**
- Garaje con varios vehículos (cambio posterior; esta propuesta deja la convención lista).
- Daños visuales deformando la malla del carro.
- Generar los modelos de forma procedimental con IA: el arte se hace a mano en Blender.

## Decisions

1. **glTF binario (.glb) como formato único.** Es el formato nativo de Three.js, guarda materiales PBR, esqueletos y animaciones en un solo archivo. Alternativas: FBX (requiere cargador extra y peor soporte de materiales), OBJ (sin animaciones).

2. **Exportación por script `blender/export_all.py` ejecutado con `blender --background <archivo> --python export_all.py`.** El script valida nombre del objeto raíz, aplica transformaciones y llama a `bpy.ops.export_scene.gltf` con `+Y up` y animaciones NLA. Alternativa: exportar a mano desde la interfaz; se descarta porque provoca diferencias de configuración entre exportaciones.

3. **Optimización con `@gltf-transform/cli` (`optimize`: meshopt + texturas WebP/KTX2, deduplicado, poda).** Se orquesta desde `scripts/build-models.mjs` (Node), que también comprueba los presupuestos de triángulos y texturas. Alternativa: compresión Draco desde el exportador de Blender; meshopt descomprime más rápido y también cubre animaciones.

4. **Carga con `useGLTF` + `useAnimations` de drei, dentro de `<Suspense>`, y `useProgress` para la pantalla de carga.** Se precargan con `useGLTF.preload`. El respaldo por error usa un `ErrorBoundary` por modelo que renderiza la figura primitiva actual (se mueve a `src/game/fallbacks/`).

5. **Zombies: un modelo esquelético clonado con `SkeletonUtils.clone` y una pila (pool) fija de 20 instancias** en vez de crear y destruir componentes con `setState`. El paisaje estático (edificios, árboles, plantas) se dibuja con `<Instances>`/`InstancedMesh`, una llamada de dibujo por tipo. Esto reemplaza las `pointLight` por segmento por emisivos + bloom (ver cambio `realistic-rendering`).

6. **Ruedas como nodos con nombre fijo (`wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`)** con el origen en el eje, para rotarlas desde código.

7. **Ruta de Blender configurable** por variable `BLENDER_PATH`; por defecto la ruta de instalación conocida.

## Risks / Trade-offs

- [El exportador glTF cambia entre versiones de Blender] → fijar la versión 5.3 en `blender/README.md` y que el script compruebe `bpy.app.version`.
- [Archivos `.blend` grandes en el repositorio] → usar Git LFS para `*.blend` y texturas fuente.
- [Modelos con demasiados polígonos bajan los FPS en móvil] → presupuestos obligatorios en el script de compilación y variante LOD opcional (`_lod1`) para paisaje.
- [El ErrorBoundary oculta errores reales] → registrar siempre el error en consola en desarrollo.

## Migration Plan

Se migra objeto por objeto (borojó → carro → zombie → paisaje). Cada componente mantiene la figura primitiva como respaldo, así que el juego funciona en cada paso. Volver atrás = borrar el `.glb` correspondiente.

## Open Questions

- ¿Estilo final realista o "realista estilizado" (tipo neón)? Afecta a las texturas, no a la arquitectura.
