## 1. Preparación

- [ ] 1.1 Crear `blender/README.md` con convenciones (1 u = 1 m, frente a -Z en el juego, origen en el suelo, nombre del objeto raíz = nombre del archivo, nombres de ruedas y animaciones)
- [ ] 1.2 Añadir `@gltf-transform/cli` como dependencia de desarrollo y el script `"models"` en `package.json`
- [ ] 1.3 Configurar Git LFS para `*.blend` y texturas fuente (`blender/textures/`)

## 2. Exportación

- [ ] 2.1 Escribir `blender/export_all.py`: comprobar versión 5.3, validar objeto raíz, exportar `.glb` con animaciones a `public/models/`
- [ ] 2.2 Escribir `scripts/build-models.mjs`: localizar Blender (`BLENDER_PATH` o ruta por defecto), ejecutar el export de cada `.blend`, optimizar con gltf-transform
- [ ] 2.3 Añadir la validación de presupuestos (triángulos y resolución de texturas) con error al superarlos
- [ ] 2.4 Crear un `.blend` de prueba (cubo) y comprobar que `npm run models` lo exporta y lo valida

## 3. Modelos en Blender

- [ ] 3.1 Modelar el borojó (fruta + anillo de energía) con material emisivo
- [ ] 3.2 Modelar el carro con carrocería, cabina, faros emisivos y cuatro ruedas separadas `wheel_*`
- [ ] 3.3 Modelar, aparejar (rig) y animar el zombie con `walk`, `run` y `hit`
- [ ] 3.4 Modelar edificio futurista, árbol de selva y planta luminosa dentro de presupuesto

## 4. Carga en el juego

- [ ] 4.1 Añadir `<Suspense>` y la pantalla de carga con `useProgress` en `GameCanvas.jsx`
- [ ] 4.2 Mover las figuras primitivas actuales a `src/game/fallbacks/` y crear el `ErrorBoundary` de modelo
- [ ] 4.3 Cargar el borojó con `useGLTF` en `Borojo.jsx`
- [ ] 4.4 Cargar el carro en `Car.jsx` y girar las ruedas según velocidad y dirección
- [ ] 4.5 Reescribir `ZombieManager` con una pila fija de 20 zombies clonados y animaciones `walk`/`run`/`hit`
- [ ] 4.6 Dibujar el paisaje de `World.jsx` con instancias y quitar las `pointLight` por segmento

## 5. Verificación

- [ ] 5.1 Medir FPS con 15 zombies en pantalla (objetivo ≥ 55) y tamaño total de `public/models/` (objetivo ≤ 8 MB)
- [ ] 5.2 Probar el respaldo renombrando temporalmente `zombie.glb`
- [ ] 5.3 Verificación visual con `npm run dev` en escritorio y móvil
