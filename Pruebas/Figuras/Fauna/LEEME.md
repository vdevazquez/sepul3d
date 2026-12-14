# La mula y las tres ovejas

Abre [Escucha.html](Escucha.html) junto a [Voces.wav](Voces.wav) y [Mezcla.wav](Mezcla.wav). Mantén bajo el volumen al pasar al ambiente. El selector conserva el instante y cada acción tiene un botón de acceso. Se comprobaron los [siete saltos de pista](reproduccion.json) en escritorio y en una ventana de 390 píxeles de ancho. La duración es de 18 segundos. El primer registro aísla las voces. El segundo añade viento, música, esquilas, reverberación y compresión del prototipo.

La muestra reúne acciones del corral, el puesto de Inés y la Subida El Salvador. Se han usado copias de las partidas 05 y 06 con ambos sacos en el punto de origen de cada fragmento. Se aplican las acciones de la misión. Los personajes están quietos en cada corte, sin impactos de botas o cascos durante los cambios de posición. Para acercar los ejemplos se salta entre las posiciones de escucha sin reproducir el recorrido intermedio.

| Segundo | Acción | Respuesta |
|---:|---|---|
| 0,68 | Cargar S1 | La mula resopla tras ajustar la primera cincha |
| 3,07 | Cargar S2 | Segundo resoplido, algo más largo |
| 5,72 | Descargar S1 | Resuello corto al soltar la carga |
| 7,92 | Tomar el ramal | Respiración de la mula junto a Elvira |
| 10,45 | Acercarse a la primera oveja | Primer balido |
| 13,35 | Reunir la primera y acercarse a la segunda | Balido más agudo a la derecha |
| 16,10 | Reunir la segunda y acercarse a la tercera | Balido más grave a la izquierda |

## Diseño sonoro

[fauna.js](../../../PrototipoWeb/fauna.js) genera nueve señales mono a 24 kHz. Una fuente glotal asimétrica pasa por resonadores. El temblor, los cambios de tono y el ruido de aire distinguen los tres balidos. La mula combina respiración y vibración irregular de los ollares. El timbre es una interpretación propia. Quedan pendientes el contraste en campo y la escucha en los equipos finales. La síntesis se prepara por grupos de 1.792 muestras cerca de los animales y se reutiliza en el contexto de audio activo.

La función `oirAnimales(sound,w,dt)` sigue a `Sound.tick`. Utiliza su salida y su envío de eco, sin abrir dispositivos ni solicitar archivos. La posición de escucha es la de Elvira. El paneo sigue su orientación de cámara. Se calcula distancia tridimensional con el relieve y una estimación de la altura de cada hocico. Un muro en planta reduce la señal a un 24 % y suaviza las frecuencias altas. De noche queda un 57 % del volumen. La propagación y el filtro son aproximaciones sin simulación de difracción.

Solo participan las ovejas aún separadas, hasta 20 m de distancia. La búsqueda de Sancha acorta el intervalo entre llamadas. Una oveja cercana puede responder al recuperar otra. Al reunir la última, se detienen los balidos y deja de haber una distancia finita para las esquilas de oveja. La mula se oye hasta 11 m. Al andar, su respiración responde a la distancia recorrida y a los sacos que lleva. Una sola reacción animal puede sonar a la vez. El cambio de mundo o entrada en un decorado interrumpe suavemente cualquier voz que siga activa.

## Controles realizados

El [informe de Chromium 156](ensayo.json) contiene 23 casos con OfflineAudioContext y una prueba con AudioContext a 44,1 kHz. Se comprobó el arranque por gesto y la desaparición de la señal tras silenciar. La medición se hizo antes de una salida con ganancia cero. También se ensayó la galería a anchuras de 1.050 y 350 píxeles, la búsqueda por acción y el cambio de pista durante la reproducción.

- A 1,5, 8 y 16 m en planta, la misma oveja dio picos de −24,72, −33,57 y −47,67 dBFS. A 21 m hubo silencio.
- A 8 m con un muro entre ambos el pico fue de −48,58 dBFS. Se comprobó la inversión de canales al girar y la atenuación nocturna.
- Con todas las ovejas reunidas, en el molino o con sonido desactivado se registró silencio desde la capa animal. Al recoger una oveja o entrar en el horno en pleno balido también se comprobó el corte.
- En 31 s a velocidad de prueba constante de 1,48 m/s se produjeron seis resuellos con dos sacos y cuatro sin carga. Se simula esa velocidad a distancia de escucha fija para aislar el ritmo.
- Al repetir las voces solas a 24 kHz se obtuvo PCM16 idéntico. Dos mezclas completas variaron como máximo una unidad PCM16. La diferencia RMS entre la mezcla con animales y la mezcla base queda 17,04 dB por debajo de la base. El pico de la pista combinada fue de −7,62 dBFS. La prueba a 48 kHz mantuvo las siete reacciones.
- Cada paso verifica que la partida y la semilla del sonido general permanecen intactas al ejecutar el módulo. En la primera mezcla de 18 s, 1 080 pasos emplearon 279,9 ms acumulados dentro de la función. El máximo de un paso en el conjunto de pruebas fue de 48,7 ms en proceso compartido. Se mide el tiempo transcurrido durante las llamadas y se excluye el renderizado posterior de la señal.

## Banco y reproducción

Los [nueve WAV mono](Banco/) del [inventario con sumas SHA-256](banco.json) están normalizados a pico de escala completa para importar en un motor. Aplica la ganancia de reproducción antes de escucharlos. En Three.js se usan 0,021 para balidos, 0,019 para cinchas y ramal, 0,015 para reposo y 0,012 más 0,0019 por saco al andar. Son valores previos a la distancia y al volumen general.

Desde la raíz de Sepulveda, con Node.js 24 y las dependencias de PrototipoWeb instaladas mediante `npm ci`, Python 3 con NumPy y Playwright, y Chromium disponible en `CHROMIUM` o `/usr/bin/chromium`, ejecuta lo siguiente.

```sh
node Pruebas/Figuras/Fauna/banco.mjs
python Pruebas/Figuras/Fauna/comprobar.py
python Pruebas/Figuras/Fauna/escucha.py
python Pruebas/Figuras/Fauna/revisar.py
```

[ensayo.js](ensayo.js) utiliza las clases reales de sonido y mundo. [preparar.mjs](preparar.mjs) incorpora temporalmente el [reloj de las tomas](../../AudioToma.js). El navegador no necesita conexión a la red durante el ensayo. Los cálculos de distancia usan las mismas [fuentes cartográficas del proyecto](../../../Docs/Fuentes.md).
