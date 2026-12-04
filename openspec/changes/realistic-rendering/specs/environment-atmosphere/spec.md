## Purpose

Define el cielo, el asfalto, la niebla, el clima y las partículas ambientales que hacen creíble la carretera postapocalíptica.

## ADDED Requirements

### Requirement: Asfalto realista
La carretera MUST mostrar textura de asfalto con rugosidad variable, grietas y marcas viales desgastadas, y la textura MUST desplazarse con la velocidad del juego sin saltos visibles entre segmentos.

#### Scenario: Unión de segmentos
- **WHEN** un segmento de carretera se recicla al frente
- **THEN** no se ve costura ni salto en la textura del asfalto

### Requirement: Charcos con reflejos
En calidad Alta la carretera MUST tener zonas húmedas que reflejen las luces de neón y los faros.

#### Scenario: Neón reflejado
- **WHEN** un edificio con ventanas de neón está junto a un charco
- **THEN** el charco muestra un reflejo de esas luces

### Requirement: Cielo y niebla
La escena MUST tener un cielo con degradado o HDRI acorde a la noche futurista, y una niebla que oculte la aparición de objetos al fondo.

#### Scenario: Aparición de zombies
- **WHEN** un zombie aparece en el punto más lejano de la carretera
- **THEN** surge gradualmente de la niebla, no de golpe

### Requirement: Partículas ambientales
El juego MUST mostrar partículas ambientales (polvo, ceniza o esporas luminosas) que se mueven en relación con la velocidad del carro, con una cantidad que depende del nivel de calidad.

#### Scenario: Velocidad alta
- **WHEN** el carro va con turbo
- **THEN** las partículas pasan más rápido junto a la cámara que a velocidad normal

### Requirement: Lluvia opcional
El juego MUST poder activar lluvia como clima, con gotas visibles, asfalto más reflectante y menor visibilidad, sin cambiar las reglas de juego.

#### Scenario: Activar lluvia
- **WHEN** el clima de la partida es lluvia
- **THEN** caen gotas, el asfalto se ve mojado y la niebla empieza más cerca
