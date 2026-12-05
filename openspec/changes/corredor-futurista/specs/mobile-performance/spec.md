## Purpose

Fija los límites técnicos que permiten jugar de forma fluida en celular.

## ADDED Requirements

### Requirement: Draw calls limitados
El juego MUST fusionar por material las mallas estáticas de cada modelo cargado, de forma que una partida con 5 zombies no supere 200 draw calls por fotograma.

#### Scenario: Escena típica
- **WHEN** hay 4 tramos de mundo, el corredor y 5 zombies visibles
- **THEN** `renderer.info.render.calls` es menor que 200

### Requirement: Presupuesto de triángulos del mundo
Cada tramo de mundo MUST tener como máximo 25 000 triángulos y llegar al juego como un solo objeto; la versión optimizada MUST generarse con `blender_scripts/BIOHAZARD_WORLD_V3/optimizar_mundo.py` sin modificar el `.glb` original.

#### Scenario: Regenerar el mundo optimizado
- **WHEN** se ejecuta Blender en modo `--background` con `optimizar_mundo.py`
- **THEN** se escribe `BIOHAZARD_WORLD_V3_OPT.glb` con un objeto, los mismos materiales y no más de 25 000 triángulos

### Requirement: Objetos reciclados
Zombies, borojós y proyectiles MUST reutilizarse desde un pool de tamaño fijo montado al iniciar la escena; durante la partida MUST NOT montarse ni desmontarse componentes React para ellos.

#### Scenario: Muchos disparos seguidos
- **WHEN** el jugador dispara toda su munición contra varios zombies
- **THEN** el número de geometrías en memoria (`renderer.info.memory.geometries`) no crece

### Requirement: Medidor de rendimiento
Al abrir el juego con `?perf` en la URL, el juego MUST mostrar FPS, el peor fotograma, los draw calls y los triángulos, sin afectar al juego cuando el parámetro no está.

#### Scenario: Prueba en celular
- **WHEN** se abre la versión publicada con `?perf` en un celular
- **THEN** aparece el medidor en una esquina y se actualiza cada 0.5 s

### Requirement: Sin luces dinámicas por objeto
Los objetos que aparecen y desaparecen durante la partida (borojó, proyectiles, efectos) MUST NOT añadir luces a la escena; su brillo MUST lograrse con materiales emisivos.

#### Scenario: Aparece un borojó
- **WHEN** se genera un borojó o se dispara un proyectil
- **THEN** el número de luces de la escena no cambia y no hay recompilación de shaders

### Requirement: Calidad decidida antes del primer fotograma
La calidad gráfica (sombras, resolución) MUST calcularse antes de crear el `<Canvas>`; en móvil la resolución interna MUST ser como máximo 0.85 del tamaño en píxeles CSS y las sombras MUST estar desactivadas.

#### Scenario: Abrir en un celular
- **WHEN** el juego se abre en un dispositivo táctil
- **THEN** el renderer se crea sin mapa de sombras y con `dpr` ≤ 0.85

### Requirement: Modelos comprimidos
Los `.glb` servidos en `public/models/` MUST estar comprimidos con `npm run models:optimize` (Meshopt para geometría, WebP para texturas), y la descarga total de modelos de una partida MUST ser menor que 1 MB.

#### Scenario: Primera carga en celular
- **WHEN** el juego se abre sin caché
- **THEN** la suma de los `.glb` descargados es menor que 1 MB y los modelos se ven igual que sin comprimir

### Requirement: Mando táctil
En pantallas táctiles el juego MUST mostrar un mando con cruceta izquierda/derecha deslizable y botones de turbo y disparo que funcionen a la vez; mantener pulsado cualquier control MUST NOT seleccionar texto ni abrir menús del sistema.

#### Scenario: Pulsación larga
- **WHEN** el jugador mantiene pulsada la cruceta y el disparo durante varios segundos
- **THEN** el corredor se mueve y dispara, y no aparece selección de texto, lupa ni menú de copiar

#### Scenario: Cambiar de lado sin levantar el dedo
- **WHEN** el jugador desliza el pulgar de la mitad izquierda a la derecha de la cruceta
- **THEN** el corredor cambia de dirección sin soltar el control
