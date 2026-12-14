# Cómo revisar la marcha y la carrera

[Comparativa.mp4](Comparativa.mp4) muestra a Elvira con el movimiento anterior a la izquierda y la revisión B30 a la derecha. [Vistas.mp4](Vistas.mp4) repite los mismos trece segundos con tres cámaras fijas respecto del norte. Se ven a la vez la colocación del talón, la torsión del tronco, el espacio entre botas y el relevo del pie de apoyo. Ambos vídeos duran 780 cuadros a 60 Hz. La vista de frente y el perfil describen la dirección de salida. Las cámaras conservan la orientación mientras la figura gira.

| Instante | Entrada en plano horizontal | Qué mirar |
| --- | --- | --- |
| 0,00 a 0,50 s | Reposo | Separación de pies |
| 0,50 a 3,00 s | W | Arranque, brazo opuesto al pie delantero y rodadura de la suela |
| 3,00 a 5,70 s | Mayús + W | Paso al vuelo de carrera y recuperación del talón |
| 5,70 a 7,60 s | Mayús + S | Cambio de sentido en carrera |
| 7,60 a 9,00 s | Sin teclas | Apoyo final y recogida del otro pie |
| 9,00 a 10,40 s | D | Salida en ángulo recto |
| 10,40 a 11,90 s | A | Media vuelta al caminar |
| 11,90 a 13,00 s | Sin teclas | Detención |

Los dos lados de la comparación usan la misma trayectoria V13 y el mismo vestuario K. El ensayo aísla los cambios del movimiento corporal, incluso al reproducir la figura de H05. En esa primera película se da prioridad completa a la marcha sobre los gestos. En la de tres vistas se aplica también el módulo de actuación. El rasterizador ortográfico de diagnóstico dibuja las mallas reales en CPU con sus normales y colores, sobre una cuadrícula de 50 cm. La luz, la sombra y el fondo de esta prueba difieren de la escena WebGL. El suelo liso permite ver cuándo se desplaza el punto de contacto.

## Repetición

La comparativa se ejecutó en Node 24.22.3 con Three.js r170. Las pruebas usan el árbol del proyecto, incluidos los bancos de la misión, la geometría y los módulos de `PrototipoWeb`. La figura H05 se reconstruye únicamente en la memoria del proceso con el [adaptador de las dos revisiones](../../../Arte/Figuras/Movimiento/integrar.mjs). Para contrastar otra copia completa del juego se puede indicar su carpeta web mediante `MOVIMIENTO_WEB`. Los JSON guardan las firmas de los ficheros empleados. Al cambiar el controlador puede variar la traza de entrada.

Desde la raíz del proyecto, con FFmpeg con x264 y drawtext para el vídeo, y Python 3 con NumPy para las magnitudes de las articulaciones, se pueden ejecutar las siguientes pruebas.

```bash
cd Pruebas/Figuras/Movimiento
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
salida="$(mktemp -d)"
node modelo.mjs
SALIDA="$salida/Resultados.json" node ensayo.mjs
SALIDA="$salida/Contactos.json" node contactos.mjs
SALIDA="$salida/Rasante.json" node rasante.mjs
SALIDA="$salida/Ramal.json" node ramal.mjs
SALIDA="$salida/Rendimiento.json" node --single-threaded rendimiento.mjs
SALIDA="$salida/RendimientoNormal.json" node rendimiento.mjs
node cinematica.mjs | python3 referencias.py --modelos > "$salida/Cinematica.json"
bash pelicula.sh "$salida/Comparativa.mp4"
bash vistas.sh "$salida/Vistas.mp4"
```

Para aislar familias se pueden pasar sus nombres, por ejemplo `node ensayo.mjs recta virajes`. La variable `SOLO_B=1` omite el modelo anterior. El proceso de ensayo devuelve un código distinto de cero si supera alguna de las tolerancias consignadas con la propuesta. Con `--informativo` se conservan los recuentos sin ese código de salida.

## Contactos en la muestra

[Resultados.json](Resultados.json) contiene siete grupos de entradas a 60 Hz. Se midieron 118.440 posturas en cada versión. Son 287 secuencias repartidas en 15 recorridos rectos o de transición, cuatro de desnivel, tres giros en cuesta, 180 virajes, 24 series de cambios de tecla, 40 de inversiones rápidas y 21 recorridos por calles. En las nueve marchas a velocidad constante se descartaron las 150 primeras posturas para dar tiempo a establecer el paso.

| Observación | H05 con el mando común | B30 con el mando común |
| --- | ---: | ---: |
| Inversión lateral de la posición de las botas | 604 de 118.440 | 0 de 118.440 |
| Penetración medida entre botas mayor de 0,5 mm | 390 de 118.440 | 0 de 118.440 |
| Vértice de bota bajo el suelo más de 1 mm | 0 de 236.880 | 0 de 236.880 |
| Extremo de caña separado del tobillo más de 0,02 mm | 966 de 236.880 | 0 de 236.880 |
| Dos pies separados del suelo más de 1 mm a menos de 1,70 m/s | 56 de 92.040 | 0 de 92.040 |
| Adelanto de mano y pie del mismo lado con más de 38 cm entre botas, sin ramal | 42.692 de 43.177 | 0 de 46.279 |
| Desplazamiento de origen mayor de 0,05 mm entre plantas planas consecutivas | 0 de 125.516 | 0 de 95.045 |
| Desplazamiento horizontal del pivote mayor de 0,05 mm en contacto continuado | 0 de 125.516 | 0 de 130.038 |
| Bota a más de 0,5 mm al otro lado de la pared próxima | 309 de 35.898 | 0 de 35.898 |
| Centro de la palma al otro lado de pared cercana más de 0,5 mm | 1.637 de 11.664 | 0 de 11.664 |

Se cuentan posturas, botas o transiciones de una misma bota, según la fila. El número de contactos cambia porque cada modelo tiene una cadencia y una duración de apoyo diferentes. Se evalúan los vértices contra los anillos convexos de la otra bota en ambos sentidos. Este método puede omitir cruces entre aristas sin vértices interiores. La medición de palma usa el centro de la mano y deja los dedos al ensayo del vestuario.

### Movimiento de la suela a ras del suelo

[Rasante.json](Rasante.json) amplía la medición del apoyo fijado por el controlador. Se comprueba la cota efectiva de los vértices y las cuatro sondas interiores de cada suela y se seleccionan dos cuadros consecutivos cuando la distancia mínima al suelo es de hasta 1 mm en los dos. En la recepción se observa el talón y en el despegue, la punta. El desplazamiento es la distancia horizontal entre las posiciones de ese mismo punto. Al cambiar directamente de extremo se sigue el anclaje geométrico de la planta.

En la revisión B30 esta prueba encuentra 137.144 pares cerca del suelo. De ellos, 129.915 corresponden a un apoyo continuo reconocido por la figura y conservan la posición dentro de 0,05 mm. En la transición de carga o de vuelo se observan 5.331 desplazamientos mayores de 2 mm, incluidos 2.167 de más de 10 mm. El máximo de 93,54 mm se produce al invertir la dirección con Mayús durante una secuencia de giros de 90° alternados cada medio segundo. La suela aún se encuentra a 0,516 mm de altura en el primer cuadro y toca el suelo en el segundo. La tolerancia geométrica es más exigente que la prueba de anclaje y revela movimientos al límite del contacto.

[Contactos.json](Contactos.json) contrasta las botas y las dos cañas con todas las aristas de pared en la zona de consulta. En los 21 trayectos urbanos se encontraron aristas a menos de 79 cm en 6.336 de 17.949 cuadros. De 3.015.936 muestras de vértice, ninguna rebasó la cara por más de 0,25 mm. Los 492 cambios de ramal sin avance de reloj dejaron los orígenes de ambas botas en las mismas coordenadas.

[Ramal.json](Ramal.json) usa el banco de la mula, su cámara, los tramos del ramal, el punto de agarre y la anilla. Cuatro recorridos de 11.248 posturas en total completaron nueve acciones de soltar o retomar. Se añadieron dos pasos junto a la mula con carga, de 645 y 646 posturas. El error máximo de unión entre extremos visibles fue inferior a 4,1 × 10⁻¹⁴ m. El banco registró cero deslizamientos en esos seis recorridos. El error de unión mide las posiciones de los anclajes virtuales durante el contacto.

## Ritmo y articulaciones

| Trayecto recto | Cadencia anterior en pasos/min | Cadencia B30 | Flexión anterior de rodilla | Flexión B30 |
| --- | ---: | ---: | ---: | ---: |
| Elvira a 1,65 m/s | 151,05 | 136,32 | 24,3° a 75,5° | 9,1° a 61,4° |
| Elvira a 3,50 m/s | 202,50 | 172,53 | 8,1° a 112,5° | 24,7° a 115,8° |
| Elvira a 4,20 m/s | 225,00 | 179,44 | 10,5° a 120,1° | 11,3° a 117,8° |
| Vecino a 1,13 m/s | 120,00 | 106,23 | 32,5° a 75,6° | 11,4° a 65,0° |
| Vecina a 1,13 m/s | 122,87 | 120,81 | 31,6° a 75,6° | 12,8° a 66,4° |
| Lope a 1,45 m/s | 133,33 | 120,00 | 27,7° a 75,5° | 9,9° a 63,0° |

El informe calcula la cadencia con el intervalo entre apoyos de planta completa de cada pie y expresa el resultado en pasos por minuto. La cadencia publicada por Fukuchi y cols. para correr a 3,5 y 4,5 m/s equivale a 171,36 y 183,48 pasos/min al contar ambos pies. La interpolación lineal a 4,2 m/s da 179,84 pasos/min y 116,0° de flexión máxima de rodilla. La interpolación es una referencia aproximada.

[Cinematica.json](Cinematica.json) y [Referencias.json](Referencias.json) usan el mismo análisis de posición 3D para Elvira y para las tomas de personas de la [base de CMU](../../../Arte/Figuras/Movimiento/LEEME.md#fuentes-de-contraste). El eje de avance se estima entre los dos extremos del trayecto. Se resta la tendencia lateral cuadrática antes de calcular la diferencia entre percentiles 1 y 99. La muñeca se aproxima en el extremo de la manga a 243 mm del codo, y el tobillo a 87 mm sobre la planta en la figura sin escalar. Las proporciones y los puntos anatómicos de las personas registradas difieren de los de la figura.

| Magnitud | H05 | B30 | Tomas de personas |
| --- | ---: | ---: | ---: |
| Excursión lateral de la cabeza al andar | 19,14 mm | 46,65 mm | 42,56 a 53,91 mm |
| Excursión lateral de la pelvis al andar | 0 mm | 57,79 mm | 56,78 a 71,85 mm |
| Excursión lateral de la cabeza al correr | 18,88 mm | 65,08 mm | 59,46 a 69,68 mm |
| Excursión lateral de la pelvis al correr | 0 mm | 28,94 mm | 25,98 a 34,13 mm |
| Correlación longitudinal entre apertura de tobillos y muñecas al andar | +0,997 | −0,998 | −0,981 a −0,965 |
| Misma correlación en carrera | +0,901 | −0,922 | −0,879 a −0,799 |
| Segunda diferencia de la flexión de rodilla, p95 al andar | 3,73° | 3,64° | 1,57° a 1,73° |
| Segunda diferencia de la flexión de rodilla, p95 al correr | 8,61° | 7,33° | 3,60° a 4,59° |

Se comparan 1,65 m/s con las tomas 16_21 y 16_22, de 1,63 a 1,69 m/s. La carrera compara 3,50 m/s con 09_01, 09_03, 09_07 y 09_11, de 3,43 a 3,56 m/s. En cada articulación se observa el cambio en intervalos de 1/60 s. La segunda diferencia es el valor absoluto de la diferencia entre dos cambios angulares consecutivos. La rodilla todavía cambia de velocidad angular con más brusquedad que en estas capturas. Junto al muro, en la prueba de salida del apoyo, el mayor desplazamiento por cuadro de una bota tras un contacto fue de 68,82 mm frente a 41,41 mm en H05. El pivote de la bota que sigue en contacto permaneció inmóvil dentro de la tolerancia de la prueba.

Para repetir el contraste con CMU se puede usar `python3 referencias.py CARPETA_NPZ`. La entrada son las diez tomas enumeradas en el script convertidas por cinemática directa a metros, con +Y arriba y matrices por tiempo de las articulaciones. Se requieren las claves `t`, `hz`, `root`, `head` y los extremos de los huesos `hipjoint`, `femur`, `tibia` y `radius`, con prefijo `l` o `r`. Basta el JSON agregado para leer la comparación sin disponer de esos ficheros.

## Coste del cálculo

[Rendimiento.json](Rendimiento.json) mide la llamada a `animate` de Elvira en Node con ejecución en un hilo, sin crear la malla, mover la cámara o presentar la escena. El recorrido incluye marcha, carrera, cuesta y pared. Se alterna el orden de las figuras tras el calentamiento y se conservan 9.264 mediciones por versión. En un AMD EPYC 9V74, con un núcleo disponible para el ensayo y carga compartida, se obtuvieron estos valores.

| Tiempo por muestra en ms | H05 | B30 |
| --- | ---: | ---: |
| CPU del bucle por muestra, incluida la preparación de la raíz | 0,05581 | 0,11371 |
| Tiempo transcurrido de la llamada, mediana | 0,01951 | 0,04950 |
| Percentil 95 | 0,07078 | 0,17688 |
| Percentil 99 | 0,15349 | 4,18884 |
| Máximo observado | 190,71013 | 131,66147 |
| Llamadas de más de 16,67 ms | 12 | 30 |

El gasto medio de CPU subió unos 58 µs por postura. El tiempo transcurrido incluye también las interrupciones del proceso. [RendimientoNormal.json](RendimientoNormal.json) repite el cálculo con las opciones habituales de Node. En esa repetición el percentil 95 de B30 fue de 0,167 ms y el máximo de 379,42 ms. Ambos ensayos se ejecutaron con otros procesos activos. Para evaluar la fluidez de la partida hacen falta las medidas del navegador con el motor, la cámara, la ropa y la escena completa.
