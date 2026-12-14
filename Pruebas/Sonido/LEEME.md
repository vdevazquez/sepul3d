# Apoyos y sonido

Una pisada de Elvira nace del contacto de cada pie con el suelo. Se registra el primer apoyo después de elevarse 12 mm o más. También se aplica a los cuatro cascos de la mula. Se descartan correcciones forzosas de la postura y transiciones al cargar una partida. El controlador y la animación comparten el paso de simulación.

| Recorrido a 60 Hz | Pasos de simulación | Apoyos de Elvira | Cascos | Apoyos de Elvira a más de 50 ms con el temporizador anterior | Con el disparo por apoyo |
|---|---:|---:|---:|---:|---:|
| Trigo a Azogue | 6.447 | 285 | 198 | 207 | 0 |
| Subida y vuelta a pie | 8.933 | 380 | 0 | 285 | 0 |

[Control y muestras](Pisadas.json) · [Repetir el control](../pisadas.mjs) · [Animación y contactos](../../PrototipoWeb/pisadas.js) · [Síntesis](../../PrototipoWeb/sonido.js)

Para repetir, con las dependencias del proyecto instaladas, ejecutar `node Pruebas/pisadas.mjs`. El parámetro `--guardar` regenera el registro. La prueba compara el instante de cálculo con la llamada de audio. La latencia del navegador, los altavoces, el mando y la frecuencia real de presentación siguen sin medir. Varios contactos pueden caer en un mismo cuadro lento.

La síntesis Web Audio produce una nota corta, un golpe de ruido filtrado y el roce del tejido. El timbre depende del suelo. La cota modula el aire. Las calles estrechas elevan una repetición de 84 ms. La esquila de la mula pierde fuerza con la distancia y el eco de voz animal se ensaya [por separado](../Figuras/Fauna/LEEME.md). Son aproximaciones de estudio. No se ha medido la respuesta acústica de las calles. Los diálogos se leen en pantalla.

## Mezclas compartidas

Las [tomas de juego](../Tomas/LEEME.md) usan el mismo sintetizador, con reloj de simulación y mezcla estéreo a 48 kHz. Los controles miden los archivos de distribución con FFmpeg. Las dos primeras mezclas y la decisión se grabaron en versiones anteriores. Cada ficha conserva la firma del HTML reproducido.

| Ficha | Cuadros a 30 fps | LUFS integrados | Pico verdadero |
|---|---:|---:|---:|
| [Trigo al Azogue](../Tomas/Distribucion/Sepulveda_Ruta.json) | 3.224 | −19,1 | −1,5 dBTP |
| [Subida](../Tomas/Distribucion/Sepulveda_Subida.json) | 4.467 | −21,5 | −2,7 dBTP |
| [Entrega del segundo saco](../Tomas/Distribucion/Sepulveda_El_segundo_saco.json) | 1.061 | −24,3 | −2,8 dBTP |

En el repositorio se recuperan con `python Herramientas/restaurar.py --videos`. Los registros de las tomas originales identifican sus másteres de producción, de mayor tamaño. La comparación con Unreal y la escucha con hardware de juego quedan pendientes.
