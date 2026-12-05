## Purpose

Define al personaje jugable (corredor futurista): cómo se genera, cómo se anima, cómo se controla y cómo lo sigue la cámara.

## ADDED Requirements

### Requirement: Modelo del corredor reproducible
El corredor MUST generarse con `blender_scripts/corredor/crear_corredor.py` a partir de `Human_PreRig.blend`, y el `.glb` resultante MUST contener las animaciones `Run` e `Idle`, un único esqueleto y como máximo 12 000 triángulos.

#### Scenario: Regenerar el modelo
- **WHEN** se ejecuta Blender en modo `--background` con el script sobre `Human_PreRig.blend`
- **THEN** se escriben `RUNNER_F01.blend`, `RUNNER_F01.glb` y una copia en `public/models/` sin intervención manual

#### Scenario: Animaciones exportadas
- **WHEN** se inspecciona `RUNNER_F01.glb`
- **THEN** contiene exactamente las animaciones `Idle` y `Run`, ninguna vacía ni `[Action Stash]`

### Requirement: Carrera ligada a la velocidad
El corredor MUST reproducir `Run` en bucle mientras dura la partida y su cadencia MUST aumentar con el turbo y disminuir tras un impacto.

#### Scenario: Turbo
- **WHEN** el jugador activa el turbo
- **THEN** la animación se acelera de forma suave, sin saltos de pose

#### Scenario: Impacto con zombie
- **WHEN** un zombie alcanza al corredor
- **THEN** el corredor se inclina hacia delante (tropiezo) una sola vez y corre más lento mientras dura la penalización

### Requirement: Esquivar entre carriles
El corredor MUST moverse lateralmente con A/D, flechas o los botones táctiles, sin salir de la calzada (|x| ≤ 5.5), inclinándose hacia el lado del movimiento.

#### Scenario: Esquiva a la izquierda
- **WHEN** el jugador mantiene la flecha izquierda
- **THEN** el corredor se desplaza a la izquierda, gira el cuerpo y se inclina hacia ese lado, y `controls.current.playerX` refleja su posición

### Requirement: Disparo en móvil
La pantalla táctil MUST ofrecer un botón de disparo que funcione igual que la barra espaciadora.

#### Scenario: Disparar con munición
- **WHEN** el jugador tiene proyectiles de un borojó y mantiene pulsado ✸
- **THEN** sale un proyectil desde la mano del corredor cada 0.4 s hasta soltar o agotar la munición

### Requirement: Controles de teclado sin conflictos
Cada tecla MUST tener una sola acción: Espacio dispara, W / flecha arriba / Shift activan el turbo, A-D o flechas laterales esquivan.

#### Scenario: Disparar no acelera
- **WHEN** el jugador pulsa Espacio con munición
- **THEN** sale un proyectil y la velocidad del corredor no cambia

### Requirement: Pantalla de carga
Mientras se descargan el código y los modelos 3D, el juego MUST mostrar en el centro de la pantalla una animación de carga con el porcentaje de descarga de los modelos, y MUST ocultarla con un fundido al terminar.

#### Scenario: Primera visita en celular
- **WHEN** el jugador abre el juego y los modelos aún se descargan
- **THEN** ve el borojó animado, el texto "CARGANDO BIOHAZARD" y una barra con el porcentaje, centrados en la pantalla

### Requirement: Impacto de misil contra zombie
Cuando un proyectil alcanza a un zombie, el juego MUST reproducir su animación de muerte, una explosión y una salpicadura de sangre verde que deja manchas temporales en el suelo, sin añadir luces a la escena ni crear objetos nuevos durante la partida.

#### Scenario: Zombie destruido
- **WHEN** un proyectil toca a un zombie
- **THEN** el zombie desaparece en menos de 0.2 s cubierto por la explosión, aparece la explosión con gotas verdes, la cámara se sacude brevemente, el contador ZOMBIES sube en 1 y la puntuación suma 25

#### Scenario: Zombie moribundo
- **WHEN** un zombie está en su animación de muerte
- **THEN** no puede chocar con el corredor ni recibir otro proyectil

#### Scenario: Celular a pocos FPS
- **WHEN** el juego corre a 20 FPS o menos y un proyectil cruza la posición de un zombie en su carril
- **THEN** el impacto se detecta igual (el proyectil no atraviesa al zombie)
