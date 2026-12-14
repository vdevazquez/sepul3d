# Volver a tiempo con los dos sacos

El 14 de diciembre de 2026 ensayamos qué pasa al hacer un rodeo con la mula cargada, después de perder el adelanto por callar. Se compararon el trayecto directo y la vuelta por la cuenta del Museo. La hora de regreso cambia lo que permite hacer Inés antes del cierre.

## Partida

Se parte del origen técnico de la ruta anterior a la introducción por Los Fueros. Elvira calla hasta el día 2 y pide a Martín encargarse de la reparación. Vuelve andando por la mula, sin pedir que se la traigan. En el corral carga el segundo saco y después el primero. El viaje se simula físicamente. El descanso dialogado avanza el calendario.

| Acceso de vuelta al puesto | Directo | Por el Museo |
|---|---:|---:|
| Camino de Elvira | 396,934 m | 448,228 m |
| Trayecto con carga | 138,768 m | 190,061 m |
| Pasos de simulación a 60 Hz | 15.093 | 17.192 |
| Tiempo de movimiento y control | 251,55 s | 286,53 s |
| Hora de llegada del día 2 | 10:58 | 11:14 |
| Estado del puesto | Abierto | Cerrado |

En el rodeo se avanza hasta la progresiva 183 de la ruta técnica, se consulta la cuenta y se da media vuelta. Se cruza dos veces la puerta. La distancia máxima entre Elvira y la mula fue de 2,245 m. La descarga del segundo saco conserva las consecuencias del silencio. Con el primero aún pendiente, la mañana del día 3 mantiene tres hogazas y siete personas en la fila. La última entrega ese día permite una recuperación parcial el día 4, con ocho hogazas y cuatro personas. En el directo ya se alcanza esa situación el día 3. El adelanto perdido y el porte que se debe a Sol persisten.

## Contraste con cámara y terreno

En la primera configuración de la prueba de Node se usó la geometría vigente en aquel momento. En la segunda se añadieron en memoria las colisiones experimentales del remate alto de Barbacana y del zócalo del jardín. El recorrido directo conservó la misma traza. Tras el giro del Museo, con el zócalo experimental cambió el lado empleado por la cámara para rodear la mula. El mayor desplazamiento entre dos pasos subió de 0,143 a 2,400 m, en el paso 10.504. Se contaron 26 pasos con la cámara recogida al hombro. Las filas de ambos registros permiten localizar el salto. Se conservó únicamente la apariencia del jardín en esa revisión y se dejó su zócalo en estudio.

## Repetición y límites

* Desde esta carpeta, Node 24 ejecuta `node camino.mjs`. La opción `--guardar` renueva Resultado.json y las dos series Giro*.csv. Los hashes identifican el motor y la geometría del ensayo.
* `python partida.py /ruta/a/la/copia/Jugar.html` usa las utilidades de Pruebas/Mision/Jugador para manejar el navegador. La prueba histórica se hizo sobre el archivo AM conservado entonces, con Chromium 156.0.8078.79, Mesa llvmpipe y superficie de 960 × 540. Las seis capturas y Navegador.json corresponden a esa sesión. Se seleccionaron opciones del menú por teclado y se verificó la restauración de una partida cargada, con las cuatro animaciones de transferencia.
* La simulación avanza a paso fijo. La frecuencia indicada corresponde a la integración del movimiento. Una medición de fotogramas por segundo requiere otra prueba. La posición de arranque, el reparto de colisiones y la cámara han evolucionado desde esa captura. Los resultados son el registro de estas versiones concretas.

Geometría y procedencia en [Paso591](../../../../Arte/Precision/Paso591/LEEME.md). Datos de juego en [la ficha de misión](../../../../Docs/Mision.md).
