## Purpose

Define la iluminación, sombras, reflejos y postproceso que dan aspecto realista a la escena, y los niveles de calidad que la mantienen fluida en cada equipo.

## ADDED Requirements

### Requirement: Sombras dinámicas
En calidad Media y Alta, el carro, los zombies y los objetos del paisaje cercanos MUST proyectar sombras sobre la carretera desde la luz principal.

#### Scenario: Carro en movimiento
- **WHEN** el carro cambia de carril en calidad Alta
- **THEN** su sombra se desplaza con él sobre el asfalto sin parpadeos visibles

#### Scenario: Calidad Baja
- **WHEN** el jugador elige calidad Baja
- **THEN** las sombras dinámicas se sustituyen por una sombra de contacto fija bajo el carro

### Requirement: Reflejos del entorno
Las superficies metálicas (carro, edificios) MUST reflejar un mapa de entorno coherente con el cielo de la escena.

#### Scenario: Pintura del carro
- **WHEN** la cámara sigue al carro
- **THEN** la carrocería muestra reflejos del cielo y de las luces de neón, no un color plano

### Requirement: Brillo solo en partes emisivas
El efecto de brillo (bloom) MUST aplicarse a faros, luces traseras, neón, ojos de zombie y el borojó, y MUST NOT difuminar el asfalto ni las superficies no emisivas.

#### Scenario: Faros encendidos
- **WHEN** se ve el carro desde atrás de noche
- **THEN** las luces traseras tienen halo y la carrocería mantiene bordes nítidos

### Requirement: Mapeo de tonos cinematográfico
La escena MUST usar un mapeo de tonos de rango alto (ACES o AgX) con exposición ajustable, de modo que los neones intensos no se vean como manchas blancas saturadas.

#### Scenario: Borojó cerca de la cámara
- **WHEN** el borojó pasa junto al carro
- **THEN** conserva su color morado/naranja en el centro en lugar de verse blanco

### Requirement: Efecto de velocidad con turbo
Al activar el turbo, el juego MUST aumentar la sensación de velocidad con desenfoque de movimiento ligero o líneas de velocidad y un aumento del campo de visión, y MUST volver a la normalidad al terminar.

#### Scenario: Turbo activado
- **WHEN** el jugador pulsa espacio o el botón ⚡
- **THEN** el campo de visión aumenta de forma suave y aparece el efecto de velocidad durante el turbo

### Requirement: Niveles de calidad gráfica
El juego MUST ofrecer los niveles Baja, Media y Alta, recordar la elección del jugador entre sesiones y, en modo Automático, bajar de nivel si la media de FPS cae por debajo de 50 durante 3 segundos.

#### Scenario: Equipo lento en modo Automático
- **WHEN** la media de FPS es 42 durante 3 segundos en calidad Alta
- **THEN** el juego baja a Media y muestra un aviso breve

#### Scenario: Preferencia guardada
- **WHEN** el jugador elige Baja y recarga la página
- **THEN** el juego arranca en calidad Baja
