## Purpose

Define cómo el juego descarga, muestra y anima los modelos 3D exportados desde Blender, y qué ve el jugador mientras cargan o si fallan.

## ADDED Requirements

### Requirement: Pantalla de carga
El juego MUST mostrar una pantalla de carga con el porcentaje de descarga hasta que los modelos necesarios para empezar (carro, zombie, borojó, paisaje) estén listos.

#### Scenario: Primera carga
- **WHEN** el jugador abre el juego por primera vez
- **THEN** ve el progreso de carga y la partida no empieza hasta llegar al 100 %

#### Scenario: Segunda visita
- **WHEN** el jugador recarga la página y los modelos ya están en la caché del navegador
- **THEN** la pantalla de carga desaparece en menos de 1 segundo en escritorio

### Requirement: Modelo de respaldo
Si un modelo no se puede descargar, el juego MUST mostrar en su lugar la figura geométrica actual del objeto y seguir siendo jugable.

#### Scenario: Falla la descarga del zombie
- **WHEN** la petición de `zombie.glb` devuelve error
- **THEN** los zombies aparecen con la figura de cajas actual, las colisiones siguen funcionando y se registra un aviso en la consola

### Requirement: Animación de los zombies
Los zombies MUST reproducir `walk` o `run` según su velocidad, y `hit` cuando el carro los golpea, antes de desaparecer.

#### Scenario: Zombie rápido
- **WHEN** aparece un zombie con velocidad por encima del umbral de carrera
- **THEN** reproduce la animación `run`

#### Scenario: Atropello
- **WHEN** el carro golpea a un zombie
- **THEN** el zombie reproduce `hit` (o sale despedido) durante al menos 0.4 s antes de eliminarse

### Requirement: Ruedas del carro animadas
Las ruedas del carro MUST girar a una velocidad proporcional a la velocidad del juego, y las delanteras MUST girar hacia el lado al que se conduce.

#### Scenario: Turbo
- **WHEN** el jugador activa el turbo
- **THEN** las ruedas giran más rápido que a velocidad normal

#### Scenario: Giro a la izquierda
- **WHEN** el jugador mantiene la tecla izquierda
- **THEN** las ruedas delanteras se orientan hacia la izquierda

### Requirement: Muchos objetos sin perder fluidez
El juego MUST mantener al menos 55 FPS en un portátil medio con 15 zombies y el paisaje completo visibles.

#### Scenario: Dificultad máxima
- **WHEN** la distancia recorrida lleva la aparición de zombies a su intervalo mínimo
- **THEN** la media de FPS durante 30 segundos es igual o mayor que 55 en el equipo de referencia
