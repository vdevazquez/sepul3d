# Marcha y cámara en la escalera alta

**Paso de referencia para la subida experimental de diez módulos, 0,35 m/s.** La simulación de marcha conserva la altura de raíz de la calle y resuelve las botas sobre escalones independientes. El visor autónomo permite inspeccionar un ciclo más rápido a 0,76 m/s. La toma de referencia de movimiento se estudió después de construir ese visor. Las pruebas nuevas de ritmo y anticipación de cámara siguen en una copia.

[Comparador de cuerpo completo y transición](Cuerpo.md) · [Perfil al subir](Web/Perfil_Sube_10.png) · [Perfil al bajar](Web/Perfil_Baja_10.png) · [Procedimiento](REPETIR.md) · [Evidencia geométrica](LEEME.md)

## Antes de cambiar la marcha

El [banco de 104 recorridos](Marcha_recta.json) mueve el personaje con el motor de Three.js en ambos sentidos. Alterna cámara normal y de movimiento reducido, primera y tercera persona, desplazamiento ordinario, carrera y ayuda de subida. Los 104 llegaron al extremo durante 24.016 pasos de simulación. El contraste de los tres GLB usa 2.520 lecturas por rayo delante y detrás de las tabicas. Sirve para cotejar que el dibujo conserva las cotas previstas.

En el módulo 10 la diferencia entre el apoyo sobre la piedra y el centro de marcha de la calle llega a −28,6 cm o +16,7 cm. Se conservó la pendiente del juego para transportar el cuerpo. Elevar la raíz 20 cm de golpe en cada cambio de nivel también desplazaría la cámara. La función [escaleraAlta](recta.mjs) proporciona al controlador de pies la cota local del peldaño y sus dos frentes. Fuera de la banda devuelve el suelo de la calle. [Consulta.json](Consulta.json) registra 988.416 consultas en dieciséis orientaciones y tres alternativas.

En [la primera prueba de calzado](Botas.json) se muestrearon 192 puntos en cada suela y se comprobó el contorno de pie, pierna y saya. Se midieron 5.001 posturas por método. Superponer las gradas a la animación de la rasante producía alguna penetración mayor de 1 mm en los 5.252 apoyos. Entregar la cota escalonada al mismo solucionador todavía dejaba 2.010 de 5.253 apoyos con penetración. La fase del [visor](compas.mjs) fija el zapato a una huella y prepara con antelación el pie móvil. Los 5.028 apoyos pasaron el control en la zona central. Falta resolver las transiciones generales entre esta animación y el resto de la calle.

## Qué aporta una persona subiendo de verdad

El [contraste de tres tomas](Pasos_CMU.json) usa tiempos y cuatro marcadores de tobillo y calzado por pie del C3D junto a las articulaciones reconstruidas de los archivos ASF y AMC. La frecuencia se comprueba por toma. En 143_17 se registran 632 muestras a 60 Hz. En 83_27 y 83_35 son 120 Hz. Los apoyos se detectan por baja velocidad de los marcadores. Las dimensiones se leen sobre medianas del tobillo digital y se comparan con el marcador lateral. La punta del pie calculada tiene mayor incertidumbre.

| Toma | Avance entre tobillos | Alza entre tobillos | Apoyos por minuto |
|---|---:|---:|---:|
| 83_27 | 29,4–31,6 cm | 11,3–11,9 cm | 65–71 |
| 83_35 | 42,2–43,9 cm | 16,0–16,3 cm | 66–67 |
| 143_17 | 27,6–28,7 cm | 19,1–20,0 cm | 69–73 |

Estas medidas describen el movimiento de laboratorio. No se utilizan para determinar el número o la medida de los peldaños de Sepúlveda. El ejercicio de 143_17 es el más próximo a la hipótesis geométrica 10. En las dos subidas se toman únicamente los intervalos 51–100 y 435–487, contando la primera muestra como cero. Con huellas de 29,22 cm esos tiempos equivalen a 0,358 y 0,337 m/s. Al variar el criterio de contacto entre 0,085 y 0,20 m/s los extremos son 0,308 y 0,428 m/s. Los resultados son sensibles al inicio del apoyo. Se eligió 0,35 m/s como referencia de animación. El descenso hacia atrás de esta toma queda excluido de la comparación de bajada frontal.

La [segunda animación](paso_cmu.mjs) coloca las dos botas brevemente a la vez, eleva el talón al soltar una huella y desplaza la cadera mientras la rodilla libre se flexiona. Se ajustaron los tiempos sobre los dos intervalos ya descritos. La tabla compara las medianas para N10 en las tres líneas de paso, a 0,35 m/s. Los dos intervalos utilizados para el ajuste no constituyen una validación independiente.

| Magnitud | 143_17 | Movimiento del visor a 0,35 m/s | Segundo ensayo a 0,35 m/s |
|---|---:|---:|---:|
| Apoyos por minuto | 69,2–73,5 | 72 | 72 |
| Doble apoyo | 33–83 ms | 0 ms | 67 ms |
| Flexión máxima de la rodilla libre | 110,4°–118,4° | 105,9° | 115,0° |
| Instante de la flexión máxima entre apoyos | 65–69 % | 56 % | 66 % |
| Elevación del tobillo sobre el apoyo de llegada | 8,6–13,4 cm | 6,0 cm | 11,0 cm |
| Velocidad máxima del tobillo | 2,31–2,34 m/s | 1,72 m/s | 2,16 m/s |

En la [prueba de cadencia](Cadencia.json) se compararon 6.750 posturas de subida de cada variante y otras 6.750 de bajada a 0,35, 0,65 y 0,76 m/s. En el segundo ensayo se comprobaron 2.592.000 puntos de las suelas, 13.500 posturas de tobillo y los vértices de las piezas inferiores. Ninguno atravesó en más de 1 mm la piedra ensayada. La movilidad máxima de una suela plantada entre dos pasos de cálculo fue de 0,47 mm. Los casos rápidos sirven para detectar contactos. A 0,76 m/s, un pie libre alcanza una velocidad mediana de pico de 4,68 m/s en N10. Se mantiene la lectura más lenta para estudiar un paso normal.

**Alcance.** Se mide el área a más de 22 cm de los frentes extremos, en movimiento longitudinal continuo. La aparición de la primera grada, la salida al atrio, el cambio de sentido, la carga, una interrupción a mitad de paso y el giro bajo las copas requieren ensayos adicionales. La mula sigue excluida del tramo de escalera de la partida.

### Enlace con el nuevo controlador

El [adaptador de apoyo](enlace.mjs) entrega al controlador de prueba dos planos de bota, el giro, la altura de cadera y la fase prevista a partir de las coordenadas del escalón. En [el control separado de ese enlace](Enlace.json) se recorren tres líneas con orientación exacta o desviada 0,083 radianes en ambos sentidos, sobre tres módulos y a tres velocidades. En 13.500 posturas, 5.184.000 sondas de suela y comprobaciones de vértices no se detectó una penetración superior a 1 mm. En subida de N10 a 0,35 m/s la flexión máxima mediana fue de 113,1° y la elevación del tobillo de 10,1 cm. El controlador se activa antes del tramo regular para poder medirlo estable. El resultado excluye los dos encuentros con la marcha ordinaria.

## Cámara

El [control específico](Impulsos.json) detectó una contracción de hasta 94,3 cm en una actualización de cámara en una trayectoria de descenso a E −0,87 m. La [propuesta](enfoque.mjs) vigila el pretil y la salida de la lente sobre la cresta. Cerca de una rama baja vuelve a comprobar durante los próximos 180 ms el rayo que usaría el controlador si continuara el avance. Se acota la aceleración extrapolada y se limita la recuperación del brazo. El resultado nunca puede superar la distancia autorizada por la colisión del motor. El límite de 1,17 m para ocultar el personaje al acercarse demasiado se conserva.

Se hicieron dos comparaciones sobre copias de los mismos estados y con el mismo paso de simulación, a 60 Hz. En cada pareja alterna el orden de los controladores. El recorrido de la actriz no se recalcula al cambiar de cámara.

| Comprobación | [208 recorridos y giros](Giros_recta.json) | [256 diagonales adicionales](Giros_adicionales.json) |
|---|---:|---:|
| Lecturas | 45.198 | 40.719 |
| Recorridos terminados | 208 | 256 |
| Saltos mayores de 27 cm | 232 → 0 | 793 → 0 |
| Salto máximo | 174,3 → 21,5 cm | 191,5 → 22,2 cm |
| Centro a menos de 12 cm de N10 | 182 → 0 | 346 → 0 |
| Cambios de modo cercano | 182 → 170 | 395 → 361 |
| Lecturas cercanas en tercera persona | 2.646 → 2.887 | 3.438 → 4.313 |
| Distancia mediana al punto de referencia | 2,87 → 2,09 m | 2,46 → 1,45 m |
| Tiempo mediano de cámara en CPU | 119 → 128 µs | 120 → 140 µs |

Los ocho recorridos de primera persona de la primera batería conservan las 2.026 lecturas en modo ocular. Se excluyen del recuento en tercera persona. Las diagonales se concentran a propósito hacia las copas y alternan inclinación, velocidad y distancia de cámara. Geometría y prisma de colisión pertenecen al plano de partida. La comparación contra N10 mide únicamente la altura sobre las huellas en la banda central.

**Limitación decisiva.** La anticipación reduce las sacudidas y mantiene a salvo la lente. También acerca demasiado el encuadre en algunos giros y conserva más tiempo el modo que oculta al personaje. Antes de incorporarla conviene probar esta misma comparación con las restricciones de marcha a pie de escalera y la salida lateral libre. Es una propuesta aislada.

## Equipo y visor

Linux, Node 24.22.3, Three.js r170 y un hilo de CPU AMD EPYC 9V74 compartida con otros trabajos. Las pruebas de cámara excluyen el renderizado. [Navegador.json](Navegador.json) recoge otra prueba con Chromium 156 y WebGL 2 mediante SwiftShader, sin multisampling. La revisión autónoma examinó 56 modelos cargados desde el mismo HTML, ocho lecturas de imagen, doce acciones y la anchura del lienzo a 1420, 768 y 390 píxeles. La ejecución duró 270 s, incluido el arranque en software de unos 62 s. No se registraron solicitudes adicionales, errores ni avisos. Estos tiempos incluyen el entorno compartido y la extracción de capturas. No se han medido fotogramas por segundo en una tarjeta de usuario.

Las cámaras K30 y K04 reproducen las coordenadas de control del modelo sin distorsión radial a menos de 0,002 píxeles en Three.js. Esta prueba evalúa la transferencia de orientación y focal desde Blender. Las discrepancias reales de las fotografías están en el [informe de perspectiva](LEEME.md).

## Procedencia del movimiento

[Base de captura de movimiento de Carnegie Mellon](http://mocap.cs.cmu.edu/) · [Comprobación de fotogramas y tiempos](../../../Pruebas/Movimiento/Cotejo_CMU.json) · [Procedimiento de lectura de la compañía](../../../Pruebas/Movimiento/LEEME.md).

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

