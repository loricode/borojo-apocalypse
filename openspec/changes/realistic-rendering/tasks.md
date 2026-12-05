## 1. Luz y color

- [ ] 1.1 Activar sombras y mapeo de tonos AgX en el `<Canvas>` de `GameCanvas.jsx`
- [ ] 1.2 Reemplazar las luces de `World.jsx`: bajar ambiente, una direccional con sombras que sigue al carro, quitar las `pointLight` por objeto
- [ ] 1.3 Revisar materiales: emisivos solo en partes luminosas, `castShadow`/`receiveShadow` en carro, zombies, carretera y paisaje
- [ ] 1.4 Añadir `<Environment>` con un HDRI nocturno (Poly Haven o horneado en Blender con Cycles)

## 2. Postproceso

- [ ] 2.1 Instalar `@react-three/postprocessing` y crear `src/game/Effects.jsx`
- [ ] 2.2 Configurar Bloom selectivo, N8AO, viñeta y aberración cromática sutil
- [ ] 2.3 Efecto de turbo: interpolación de FOV y desenfoque/líneas de velocidad

## 3. Entorno

- [ ] 3.1 Textura PBR de asfalto con desplazamiento UV continuo según la distancia
- [ ] 3.2 Marcas viales desgastadas y charcos reflectantes (solo Alta)
- [ ] 3.3 Cielo con degradado y niebla ajustada para que los zombies aparezcan gradualmente
- [ ] 3.4 Partículas ambientales que reaccionan a la velocidad
- [ ] 3.5 Clima de lluvia (gotas, asfalto mojado, niebla más cercana)

## 4. Calidad gráfica

- [ ] 4.1 Crear `src/game/quality.js` con los niveles Baja/Media/Alta/Automático y guardado en `localStorage`
- [ ] 4.2 Menú de calidad en la interfaz de `App.jsx`
- [ ] 4.3 Modo Automático con `PerformanceMonitor` y aviso al bajar de nivel

## 5. Verificación

- [ ] 5.1 Comparar capturas antes/después en cada nivel de calidad
- [ ] 5.2 Medir FPS en Alta (escritorio) y Baja (móvil), objetivo ≥ 55
- [ ] 5.3 Verificación visual con `npm run dev` en escritorio y móvil
