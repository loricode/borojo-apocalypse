## Purpose

Define cómo se crean en Blender, se exportan y se optimizan los modelos 3D del juego para que cualquier cambio de arte llegue al juego con un solo comando y sin romper escala ni rendimiento.

## ADDED Requirements

### Requirement: Fuentes de Blender versionadas
El proyecto MUST guardar cada modelo del juego como un archivo `.blend` dentro de `blender/`, con un único objeto raíz cuyo nombre coincida con el nombre del archivo exportado.

#### Scenario: Modelo nuevo
- **WHEN** un artista añade `blender/car_interceptor.blend` con el objeto raíz `car_interceptor`
- **THEN** la exportación produce `public/models/car_interceptor.glb`

#### Scenario: Objeto raíz mal nombrado
- **WHEN** el objeto raíz de un `.blend` no coincide con el nombre del archivo
- **THEN** la exportación de ese archivo falla con un mensaje que indica el nombre esperado y el encontrado

### Requirement: Convención de escala y orientación
Los modelos MUST usar 1 unidad = 1 metro, el frente del objeto mirando hacia -Z en el juego (hacia la carretera) y el origen en el punto de apoyo sobre el suelo.

#### Scenario: Carro exportado
- **WHEN** se carga el `.glb` del carro sin aplicar escala ni rotación
- **THEN** mide entre 3.5 y 5 metros de largo, sus ruedas tocan y = 0 y su frente apunta a -Z

### Requirement: Exportación con un solo comando
El proyecto MUST ofrecer `npm run models`, que exporta todos los `.blend` a `.glb` usando Blender en modo sin interfaz y luego los optimiza.

#### Scenario: Exportación completa
- **WHEN** el desarrollador ejecuta `npm run models` con Blender 5.3 instalado
- **THEN** cada `.blend` de `blender/` tiene su `.glb` actualizado en `public/models/` y el comando termina con código 0

#### Scenario: Blender no encontrado
- **WHEN** Blender no está en la ruta configurada ni en la variable de entorno `BLENDER_PATH`
- **THEN** el comando termina con error y explica cómo configurar `BLENDER_PATH`

### Requirement: Presupuesto de rendimiento por modelo
Cada modelo exportado MUST respetar su presupuesto: carro ≤ 30 000 triángulos, zombie ≤ 8 000, edificio ≤ 3 000, árbol ≤ 4 000, objetos recogibles ≤ 2 000, y texturas de como máximo 2048 px (1024 px para zombies y paisaje).

#### Scenario: Modelo excede el presupuesto
- **WHEN** un `.glb` exportado supera su número máximo de triángulos o de resolución de textura
- **THEN** `npm run models` muestra un aviso con el modelo, el valor medido y el límite, y termina con error

### Requirement: Materiales PBR
Los modelos MUST usar materiales PBR (color base, metal/rugosidad, normal y, si brilla, emisivo) compatibles con glTF, para que reaccionen a la iluminación del juego.

#### Scenario: Partes luminosas
- **WHEN** un modelo tiene faros, ojos de zombie o el aura del borojó
- **THEN** esas partes se exportan con un mapa o color emisivo y el resto no emite luz

### Requirement: Animaciones con nombre
Los modelos con esqueleto MUST exportar sus animaciones con nombres fijos. El zombie MUST incluir al menos `walk`, `run` y `hit`.

#### Scenario: Zombie exportado
- **WHEN** se inspecciona `zombie.glb`
- **THEN** contiene las animaciones `walk`, `run` y `hit`
