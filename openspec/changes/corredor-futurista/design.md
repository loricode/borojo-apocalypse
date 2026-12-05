## Context

- El humano base sale de `CinematicCharacterGenerator/assets/base_meshes/mpfb/Human_PreRig.blend`: malla MPFB de 37 000 triángulos con rig "game engine" cuyos huesos ya usan nombres `mixamorig:*`, 11 shape keys, 243 grupos de vértices y un modificador Mask de helpers.
- En el mismo archivo había un segundo armature de Mixamo (`Armature`, mallas `Beta_*`) y dos acciones `mixamo.com` vacías: por eso la carrera no se veía.
- El estado del juego vive en `controls.current` (objeto mutable) y la HUD se actualiza cada 0.25 s.

## Goals / Non-Goals

**Goals:**
- Un corredor animado que se genere de forma reproducible con un solo comando de Blender.
- Bajar drásticamente los draw calls sin rehacer los modelos existentes.

**Non-Goals:**
- Animaciones de captura de movimiento o retargeting de Mixamo.
- Comprimir los `.glb` (Draco/Meshopt) ni reducir los triángulos del mundo: se proponen como siguiente change.
- Rediseñar zombies o borojó.

## Decisions

- **Animación procedural en vez de Mixamo.** Las rotaciones del ciclo se escriben en el espacio del armature (X = izquierda del personaje, -Y = adelante, Z = arriba) y se convierten al espacio local de cada hueso con su matriz de reposo. Así no dependemos de los ejes locales del rig ni de un servicio externo, y el ciclo se ajusta cambiando números en `run_pose()`. Alternativa descartada: retargeting de Mixamo, que requiere descargar FBX por animación y casar dos esqueletos distintos (lo que falló).
- **Accesorios rígidos pegados a huesos** (casco, visor, mochila, bandas) en lugar de modelar ropa: cuestan pocos triángulos, no necesitan pesos y el exportador glTF los cuelga del nodo del hueso.
- **Exportación por pistas NLA** (`export_animation_mode="NLA_TRACKS"`): cada acción sale como una animación con nombre (`Run`, `Idle`); la pista automática `[Action Stash]` se elimina.
- **Fusión por material en tiempo de carga** (`mergeByMaterial`) en vez de en Blender: sirve para los `.glb` actuales y futuros sin reexportar, se cachea por escena y los clones comparten geometría. Solo se aplica a mallas no skinned (ni el mundo ni el zombie lo son).
- **Sin `pointLight` dinámicas**: en three.js, cambiar el número de luces obliga a recompilar los shaders de todos los materiales; el brillo se consigue con materiales emisivos.

## Risks / Trade-offs

- [Al fusionar, el mundo deja de poder recortarse por objeto (frustum culling)] → Cada tramo se dibuja entero si es visible; con 4 tramos el coste extra es menor que los 2 400 draw calls ahorrados.
- [La carrera procedural es menos natural que una captura] → Los parámetros están aislados en `run_pose()`; se puede sustituir la acción `Run` por otra con el mismo nombre sin tocar el juego.
- [La regla `react-hooks/immutability` de ESLint marca la mutación de `controls.current` en `useFrame`] → Es el patrón del proyecto (también en `Car.jsx`); se puede desactivar la regla para `src/game/`.
