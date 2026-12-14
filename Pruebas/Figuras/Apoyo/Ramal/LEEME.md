# La mula y los dos costados del Azogue

[Comparar las cámaras](Comparar.html) · [Planta de la maniobra](Planta.svg) · [Mediciones anteriores](antes.json) · [Revisión](despues.json) · [Suelta y nueva toma](retomar.json)

La geometría de la puerta es una hipótesis de laboratorio. Estas pruebas estudian el paso con la abertura provisional, sin modificar la cartografía. Los metros de recorrido se refieren a `pasoLab`, la línea de ensayo que atraviesa el centro de las dos bocas. El eje original se conserva en [geo.js](../../../../PrototipoWeb/geo.js). Las coordenadas de las sondas están en EPSG 25830, con origen local en 437 250 E, 4 572 050 N.

## Cómo se hace la maniobra

Se parte de una copia de la [partida 05](../../../Mision/Partidas/05_Camino_del_Trigo.json). El ensayo coloca a Elvira en el metro 181,50 y a la mula en el 183,30 para volver hasta el 154. Para la ida se parte de los metros 154 y 152,20 respectivamente y se marcha hasta el 182. Se usa el ramal, se restablece el reloj de movimiento y se quitan las posiciones previas de los dos viandantes y de la ronda de Lope. El ensayo conserva la hora de la misión. Para comparar cargas, se prueba la misma maniobra sin sacos, con S2 a la derecha y con los dos sacos.

El [banco de pruebas](banco.mjs) usa `World.step`, la animación de apoyo mediante `pisadas.avanzar`, una actualización de cámara con el tiempo transcurrido y `Stage.draw` con `cameraReady` activo. La consulta de cámara de la escena recibe tiempo cero. Se conservan las mallas de Elvira, la mula y los diez cilindros del ramal, con los mismos anclajes y transformaciones. Se omiten el contexto WebGL, los rótulos, la luz y los fondos. Se mide el estado de la animación a cada paso. Este banco no evalúa los tiempos de presentación ni las ocultaciones producidas por otros modelos.

### Holgura lateral

El [ensayo](cruce.mjs) registra el tramo que recorre Elvira entre los metros 161 y 177. El disco del controlador tiene 0,57 m de radio. Para la distancia al muro se resta ese radio al resultado de `wall` cuando la superficie próxima corresponde a la puerta. Durante los mismos cuadros se calcula la distancia de la malla de la mula y sus cargas a las jambas.

El [cálculo sobre la geometría](distancia.mjs) proyecta las posiciones de los vértices en planta tras aplicar la matriz mundial. Se comprueban las distancias de cada vértice a los bordes de [ambas jambas](../../../../Arte/Geometria/azogue_pies.json), las de cada esquina a las aristas de las mallas y los cruces de segmentos. Conserva la esquina cóncava. Un valor negativo indica la profundidad del vértice interior más alejado del contorno. Un cruce sin vértices interiores da cero. La prueba [verificar.mjs](verificar.mjs) incluye penetraciones de magnitud conocida y un caso de cruce sin vértices interiores. En la [geometría de ensayo](../../../../Arte/Geometria/azogue_tri.json), la sección horizontal de las jambas se mantiene constante entre las cotas locales de 76,938 y 80,48 m. Se controla por separado la distancia vertical entre el techo de referencia y los vértices elevados bajo el arco.

Los sacos participan solo cuando son visibles en el estado de carga. Si la cámara retira la mula completa, se consulta para la planta una réplica continua que sigue la misma posición, rumbo, velocidad y carga. La distancia a la cámara y los intervalos de ocultación quedan registrados. Las mediciones de cascos y de anclaje del ramal usan solo las figuras presentes en la escena. El control de las jambas se limita a estas maniobras, sin inferir la validez de otros ángulos ni las dimensiones reales de la puerta.

### Línea de visión

Se mide la distancia de la cámara al centro de la mula en planta y la distancia tridimensional al punto más próximo de las superficies trianguladas del animal. Se lanzan cuatro rayos por cuadro hacia Elvira. Dos apuntan a 1,58 y 1,08 m sobre el centro de la huella de la figura y los otros a los centros de las botas, 35 mm por encima del pivote. Se registra cuándo la mula intercepta cada segmento y cuándo se tapan a la vez los testigos de la cabeza y el torso. Un único rayo bloqueado puede corresponder al borde de la oreja de la mula y dejar visible buena parte del rostro de Elvira. La prueba identifica instantes que conviene inspeccionar.

### Contacto y cuerda

Se comprueban el centro, los vértices de la cara inferior, los puntos medios de sus lados y, cuando existe, el contacto adicional sobre una arista del suelo. Se evalúan el desplazamiento y la rotación en coordenadas mundiales de cada casco y bota en dos cuadros seguidos con una elevación programada de hasta 0,001 mm. Una ocultación interrumpe la comparación. El control del ramal descuenta la prolongación de 1,5 mm que solapa cada extremo de los cilindros y contrasta sus ejes con la mano, las nueve juntas y la anilla. La curva de la cuerda es visual. Quedan fuera de esta prueba la deformación de las fibras y la presión de los dedos.

El [ensayo de suelta](retomar.mjs) recorre los primeros 75 segundos del trayecto ordinario. La orden de tomar el ramal llega al cuadro 55 y la de soltarlo a los 47 s. En otra pasada se intenta retomarlo 0,50 s más tarde sin detener la marcha. Durante el giro de cámara se registra la distancia de cada peatón a ambos cuerpos. También se ensayan la vuelta con S2 desde el metro 181,50 y la ida desde el 154, soltando el ramal a los 12 s y retomándolo a los 12,50 s. Los ensayos se repiten con el ajuste de movimiento reducido.

## Resultado en el Azogue

![Comparación de la trayectoria, las jambas y la huella del saco derecho](Planta.png)

*El momento más ajustado de la ida cae en el cuadro 791. En el control, la cámara había retirado la figura, por lo que la medición usa su copia animada. La punta de S2 se introducía 21,0 mm en la jamba. El solape era de 9,6 cm². Al centrar la marcha en el paso quedan 26,4 cm libres entre la esquina y el saco. La cuadrícula representa un metro en las dos vistas.*

El [resumen](resumen.json) reúne los controles. A 60 Hz, con la cámara normal y S2, se obtuvieron estos mínimos y recuentos en el intervalo entre los metros 161 y 177.

| Medida | Ida anterior | Ida revisada | Vuelta anterior | Vuelta revisada |
|---|---:|---:|---:|---:|
| Cuadros | 646 | 646 | 645 | 645 |
| Margen del disco, mm | 0,10 | 298,92 | 0,01 | 338,86 |
| Margen del saco, mm | −21,04 | 264,38 | 556,76 | 441,34 |
| Mula retirada por proximidad, cuadros | 88 | 0 | 0 | 0 |
| Interposición ante la cabeza, cuadros | 23 | 0 | 377 | 0 |
| Interposición ante el torso, cuadros | 249 | 99 | 567 | 10 |
| Ambos puntos tapados a la vez, cuadros | 23 | 0 | 365 | 0 |

Al volver se cedieron 11,54 cm de margen del saco derecho para que el cuerpo y el disco pasaran a mayor distancia del costado opuesto. En las seis pasadas revisadas, con las tres cargas en ambos sentidos, se examinaron 3 740 cuadros, 19 548 788 posiciones de vértices y 43 696 036 aristas de las mallas. No hubo cruces ni vértices interiores. El cuerpo quedó al menos a 44,88 cm de las jambas, la cuerda a 50,92 cm y los vértices altos bajo el vano a 43,79 cm del techo de referencia. Se registraron 7 909 pares de apoyo consecutivos de los cascos sin deslizamientos superiores a 0,01 mm. La cámara estuvo al menos a 1,21 m de las superficies del animal. Los cuatro puntos de control de Elvira conservaron un margen de pantalla de 54,75 píxeles o más en 1 280 × 720.

Persisten interposiciones breves. En el trayecto sin carga se interceptaron a la vez ambos puntos altos en nueve cuadros de cada sentido. Con dos sacos fueron nueve de ida y trece de vuelta. El [barrido S2](frecuencias.json), con y sin movimiento reducido a 30, 60 y 120 Hz, añade una comprobación de sensibilidad al intervalo entre actualizaciones. En 9 036 muestras el margen lateral mínimo de la malla fue de 26,30 cm. En la vuelta con movimiento reducido a 60 Hz una oreja pasó por el punto de la cabeza en los cuadros 825 a 827 mientras se ocultaba el torso. A 30 Hz ocurrió en los cuadros 411 a 413 en ambos modos. Estas frecuencias corresponden al paso del simulador de prueba. En el juego web la física se actualiza a 60 Hz y la frecuencia de dibujo depende del equipo.

### Arranque y giro de la mula

El primer paso mantiene el casco en el punto de apoyo durante el arranque. Cuando se levanta, se recupera la diferencia entre el apoyo inicial y la trayectoria de marcha. Se mantienen los pivotes, el alcance y las formas de los GLB. En el [control previo](salidaControl.json) y la [revisión](salida.json) se hicieron 30 arranques de 1,5 s en diez posiciones a 30, 60 y 120 Hz. En ambas series se ocultó la mula en un cuadro de los 3 150. Se omitió ese cuadro de las mediciones de apoyo. Entre dos cuadros consecutivos, la máxima deriva del casco apoyado pasó de 78,56 mm a menos de 0,01 mm. De 663 desplazamientos superiores a 0,01 mm se pasó a cero. El máximo retroceso del casco en vuelo pasó de 133,10 a 12,15 mm. No se observaron los cuatro cascos en el aire simultáneamente.

La [prueba de la oreja](oreja.json) compara la misma toma de ramal con el [giro instantáneo](motorToma.js.txt) y con el límite normal de giro. En el cuadro 55, a 60 Hz, el cambio de rumbo pasó de 22,23° a 2,77° y el recorrido de la punta de la oreja de 39,99 a 6,97 cm. Se conservó la misma secuencia de posiciones de Elvira y la mula en las ocho pasadas, comprobada por SHA-256, y se aceptaron las mismas 18 acciones. De los 22 496 cuadros, 18 736 fueron con el ramal tomado. En todos estos se mantuvieron la mula y la cuerda, con error de unión por debajo de 0,01 mm. Las cifras se refieren a los ejes de agarre.

El gesto libre aún puede ser rápido. En el conjunto de las ocho pasadas la mayor traslación entre cuadros fue de 10,77 cm en la punta de la oreja y de 20,18 cm en un casco durante el vuelo. En el segundo siguiente a la suelta se registró un máximo de 18,75 cm de desplazamiento de cámara por cuadro y 4,01 cm de cambio de altura. En [18 interrupciones](interrumpir.json) de la marcha guiada se pulsó avance durante 29 cuadros y se soltó durante otros 39. La cámara recorrió hasta 8,78 cm en el primer cuadro y hasta 10,45 cm durante la prueba. Ninguna de sus posiciones entró en las paredes según el controlador o en la reserva de 14 cm bajo el dintel.

### Pendientes fuera del paso

Se buscaron situaciones en las que mirar desde arriba pudiera atravesar la oreja de la mula. En [pendientes.json](pendientes.json) se examinaron 12 933 posiciones sobre 59 tramos de calle cada 25 cm. Se excluyeron los puentes, túneles, escaleras, obstáculos y el entorno inmediato del Azogue. Se ordenaron 1 772 candidatas por la elevación prevista del extremo alto del animal, estimada a partir de dos cotas a 35 cm del centro de la figura. Se seleccionaron 44 casos separados entre sí por al menos 95 cm. El animal está quieto, sin carga y con un segundo de animación. Se coloca a Elvira en hasta quince posiciones admisibles y se dirige la cámara hacia la parte más alta con seis variantes por posición.

De 3 577 intentos, 3 565 quedaron a menos de 1,28 m en planta y a 2,12 m o más sobre la cota del animal, sin invadir muros. Se midió en tres dimensiones la distancia del ojo a cada triángulo. En 406 casos la puntería coincidía con la oreja y en 1 198 la distancia a la superficie era inferior a 15 cm. La prueba adicional comprueba si el ojo está dentro de un radio de 74 cm del pivote animado de la cabeza. En tales casos la figura se oculta. La protección retiró 2 390 vistas, incluidas todas las cercanas a la superficie. En las 1 175 conservadas quedaron al menos 59,49 cm libres. El filtro es conservador, también retira vistas con holgura suficiente. La muestra busca situaciones extremas y no estima su frecuencia en partida.

El [control en Chromium](Altura/datos.json) repite en la calle de Fernán González el caso del eje 292739207, metro 63,30. Allí una oreja alcanza 2,244 m sobre el origen de la figura en este relieve. A [43,19 cm del pivote de la cabeza](Altura/cercana.jpg) se retira la mula y a [96,50 cm](Altura/libre.jpg) se reactiva la malla, aunque la orientación la deja fuera de plano. En una [tercera toma](Altura/abierta.jpg), con el brazo a 2,85 m, la cámara queda a 97,21 cm del pivote y se comprueba la proyección en pantalla de la cabeza y la oreja. La mula ocupa el primer plano y tapa parte de Elvira en esta situación extrema. Las fachadas de ese sector siguen representadas por volúmenes de estudio. Son cotas de la malla digital de 0,5 m. No se ha medido la pendiente física en ese punto. En la misma compilación se comprobó que la mula seguía presente al retomar el ramal de [ida](Altura/ida_s2.jpg) y [vuelta](Altura/vuelta_s2.jpg) con S2. En ambos casos se comprobó también que la cabeza y la oreja quedaban dentro del encuadre.

### Capturas a pie de calle

[Comparar las diez parejas](Comparar.html) permite alternar las versiones, mostrar ambas y marcar en pantalla la cabeza y el torso. El álbum usa los archivos [Control](Control/datos.json) y [Partida](Partida/datos.json) con las huellas SHA-256 de los dos HTML y la misma partida 05. Son los ensayos de cámara de la revisión web identificada por la firma corta `b279bcd56fac`. Son anteriores al ajuste del perfil lateral de la Subida y al cambio de aparición de Lope al conmutar el paso. En este contraste visual ambas versiones ya tienen el centrado del animal. La [lámina en planta](Planta.svg) estudia el cambio anterior, cuando se corrigió esa trayectoria. En las pruebas de soltar y tomar la cuerda en marcha, la versión anterior retiró la mula en 37 cuadros de ida y 53 de vuelta dentro del tramo observado. Se pasó a cero en ambos sentidos.

![Lope y la mula entre la cámara y Elvira, antes y después](Revision.png)

*Vuelta, cuadro 311, con Elvira en el metro 174,00 del trayecto. El control de triángulos mide solo las interposiciones debidas a la mula. La imagen permite ver también el efecto de Lope, que atraviesa la vista de la cámara anterior.*

Las imágenes salen del lienzo WebGL del juego a 1 280 × 720, con la hora solar fijada en las 09:00 y sin los rótulos HTML. Cada ensayo parte de una carga nueva del juego. Se ejecutan la lógica y la cámara del mundo a 60 Hz y la actualización de la escena en todos los cuadros. Solo se envían a WebGL los instantes elegidos. Es un ensayo de visibilidad y continuidad. El [control del álbum](album.json) comprueba las veinte fotos y los modos de pantalla a 1 366 × 884 y 390 × 844.

## Repetición

Se necesita Node.js 24 con las dependencias de [PrototipoWeb](../../../../PrototipoWeb/). Para el contraste geométrico independiente y la lámina vectorial se usan Python, NumPy y Shapely 2. La lámina toma los triángulos del instante más comprometido del saco S2 en cada ensayo de ida a 60 Hz. [planta.py](planta.py) calcula su unión proyectada y comprueba la distancia o la penetración del vértice registrado contra los polígonos. Los [resultados geométricos](planta.json) incluyen la superficie solapada en planta.

Desde esta carpeta, en una terminal compatible con las asignaciones de entorno de POSIX, ejecuta las órdenes siguientes. Las dos salidas intermedias de la proyección pueden guardarse en cualquier carpeta temporal. Inkscape convierte la lámina a PNG.

```sh
node verificar.mjs
ANTES=1 PLANTA=/tmp/azogue-antes.json node cruce.mjs
PLANTA=/tmp/azogue-despues.json node cruce.mjs
BREVE=1 SUAVE=1 HZ=30,60,120 SALIDA=frecuencias.json node cruce.mjs
FIGURAS=figurasPrevias.js.txt SALIDA=salidaControl.json DIAGNOSTICO=1 node salida.mjs
node salida.mjs
MOTOR=motorToma.js.txt SALIDA=tomaPrevia.json node retomar.mjs
node retomar.mjs
node oreja.mjs
node interrumpir.mjs
node pendientes.mjs
python planta.py /tmp/azogue-antes.json /tmp/azogue-despues.json
inkscape --export-width=1740 --export-filename=Planta.png Planta.svg
SIN_FOTOS=1 python resumen.py
```

Con `SALIDA` puedes guardar otro registro sin sustituir el principal. `HZ=30,60,120` selecciona varias frecuencias de simulación para el cruce, `SUAVE=1` añade la cámara de movimiento reducido y `BREVE=1` limita el cruce a la variante con S2. La comparación de trayectorias conserva el [controlador](motorPrevio.js.txt) y la [escena](escenaPrevia.js.txt) anteriores. Para aislar la toma del ramal se usa únicamente el [motor con giro instantáneo](motorToma.js.txt). Para el arranque se cambia la [figura](figurasPrevias.js.txt) manteniendo las otras piezas.

Los controles visuales necesitan Chromium y Playwright para Python. Los registros de partida indican la compilación probada. `calle.py` y `altura.py` buscan el HTML generado en el proyecto o en su ZIP de juego. Aceptan las variables `JUEGO` con la ruta absoluta de un HTML y `DESTINO` para escribir en otra carpeta. La revisión de pantalla mantiene las capturas del control histórico. Ese HTML intermedio se identifica por su firma y se omite del paquete. Para reconstruir el álbum con las imágenes suministradas bastan las tres últimas órdenes.

```sh
MESA=1 python calle.py
MESA=1 python altura.py
python album.py
python revisarAlbum.py
python resumen.py
```

Consulta las [fuentes y licencias](../../../../Docs/Fuentes.md). Los datos catastrales proceden de la Dirección General del Catastro. El eje de calle se deriva de © OpenStreetMap contributors, ODbL 1.0.
