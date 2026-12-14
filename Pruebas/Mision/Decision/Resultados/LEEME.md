# Los dos sacos · Pruebas de partida

En cada ensayo se abre el juego local en Chromium 156.0.8078.79, se importa una partida y se juega con el teclado, los botones y el ratón. El control y la filmación se ejecutan por separado. Ambos usan pasos de 1/60 s y las mismas decisiones. Las frecuencias de las películas describen la salida del grabador. Para conocer la fluidez en una máquina hay que medir el juego en tiempo real.

## El silencio

En la compilación AU, identificada con la huella que empieza por `daab28aa9ffa`, parten de la misma plaza Elvira, Inés y tres clientes. Hay cinco hogazas. Tras callar hasta el día siguiente quedan tres para siete personas. El adelanto se cancela y los dos sacos siguen en el corral. Al hablar con Beltrán, su testimonio se incorpora al diario. La deuda de Martín se mantiene y aún se puede intentar repararla.

Elvira camina 9,258 m durante la toma. La preparación recorre otros 27,792 m por el eje guiado para volver al Trigo. En el tramo filmado se usan el teclado y el ratón. La repetición de la vista del puesto antes y después del amanecer difiere en 4 mm de posición de cámara. En la conversación con el cantero, la cabeza proyectada ocupa un rectángulo de unos 84 × 99 píxeles, a 299 píxeles del panel, en una imagen de 1152 × 648.

| Instante de la toma | Qué se ve |
| --- | --- |
| 00:12,467 | Primera conversación con Inés |
| 00:24,967 | Las tres vías de decisión en el diario |
| 00:40,533 | Cambian el día, las hogazas y la fila |
| 00:56,267 | Inés explica qué ocurre con el adelanto |
| 01:20,300 | Respuesta de Beltrán |
| 01:36,367 | Se señala el botón de recuperación de copia manual |
| 01:38,167 | Elvira recupera su posición antes de alejarse |
| 01:43,433 | El diario conserva la respuesta |

El máster contiene 3568 cuadros. Se revisaron las 1187 capturas distintas en hojas de miniaturas y los diálogos en tamaño original. En los dos puntos de reanudación del cálculo, cuadros 1320 y 2640, coincidieron los ocho JPEG del solape y la huella del estado. Las cuatro imágenes señaladas entre 3,733 y 3,833 s muestran un giro continuo hacia el puesto, con la flecha derecha pulsada desde el cuadro 103 al 115. La revisión de 478 cambios en movimiento no detectó pausas de 100 ms ni fotogramas negros. Los tiempos se cuentan desde el cuadro cero.

Al recuperar la partida en el cuadro 2891 el fondo bajo el panel presenta un ligero cambio de encuadre respecto al control, que reinicia Chromium en ese punto. El panel del máster tiene un índice de similitud estructural de 0,991 frente a la captura del control y la imagen entera, 0,786. Frente al JPEG de entrada del mismo cuadro la imagen alcanza 0,993. El estado guardado y las acciones coinciden en ambas ejecuciones. Las siete ventanas de audio analizadas muestran cero muestras de desfase entre el PCM y el AAC descodificado.

La [ficha de verificación](Silencio/Resumen.json) identifica la copia de distribución, de 9 582 549 bytes a 960 × 540. Conserva los 3568 cuadros y la pista AAC del máster. Se comprobó el comentario de créditos byte por byte y se revisaron 16 imágenes descodificadas de esa copia. Frente a los JPEG de entrada, la mediana de similitud estructural es 0,959 en la imagen completa y 0,952 en diez paneles, tras devolver cada cuadro a su tamaño original.

En esta versión del escenario se ven volúmenes pendientes de detallar y una arista irregular de cubierta al fondo. La mano de Beltrán se ve separada de la bolsa durante parte de su respuesta. Al seleccionar **Falta**, asoma el final de una línea de **Oído**. La posición del puesto y de la gente pertenece a la puesta en escena de la misión.

El [control](Silencio/Control.json) recoge estados y encuadres. El [parche](Silencio/Fuentes_AU.patch) permite reproducir las entradas de esa versión en otra copia del proyecto. Las [instrucciones de ensayo](../LEEME.md) explican cómo aplicarlo.

La [partida frente a Beltrán](Silencio/03_La_bolsa_del_cantero.json) conserva el momento en que Elvira puede preguntarle por su bolsa. Se exportó en la versión AU, con el plano 9. Para recuperar el encuadre del vídeo, abre **H → Importar JSON**, selecciona la partida, vuelve a la calle y pulsa **V** si sigues viendo a Elvira en tercera persona. La opción de cámara se guarda aparte. La partida permite repetir los ensayos de conversación y comparar las miradas de quienes esperan en la fila.

## El pacto

El [control de AY1](Pacto/Control.json) usa el HTML cuya huella empieza por `c23a2b7eeaaa`. La partida comienza frente a Sol tras la confesión de Martín, con los sacos todavía en el corral. Al firmar, Elvira se hace cargo del viaje de su hermano. El juego exige mover los dos sacos por separado. Tras la primera entrega se guarda, se retrocede y se vuelve a abrir la partida desde una copia manual. Se comprueba que el primer saco está en el horno y el segundo en el corral. Después de la segunda entrega hay doce panes y dos clientes. Confirmar con Sol el turno del carro deja el viaje pendiente. El encargo remunerado de Inés ya se ha perdido.

| Instante del control | Acción o comprobación |
| --- | --- |
| 00:11,300 | Sol acepta la firma |
| 02:20,800 a 02:27,967 | Primer saco del carro a la albarda |
| 04:17,367 a 04:25,433 | Primer saco de la albarda al puesto |
| 04:38,067 | Se verifica el reparto de los sacos en el diario |
| 06:14,400 a 06:19,800 | Segundo saco del carro a la albarda |
| 08:05,700 a 08:13,300 | Segundo saco al puesto y cambio de jornada |
| 08:23,267 | Respuesta de Inés |
| 09:20,833 | Sol confirma el turno |

Se registraron 412 entradas durante 34 466 pasos. Elvira recorre 632,611 m y la mula 529,084 m. Elvira camina 277,667 m mientras la mula lleva carga. La marcha entre objetivos emplea el controlador de rutas del juego. En los tramos de intercambio, el desplazamiento del modelo animado es independiente del avance registrado en el mundo. Las dos recargas de Chromium conservaron los estados comprobados.

### Comprobación de las sombras

En una prueba anterior, AW, dos manchas de sombra quedaron separadas de los cascos al cargar el segundo saco. Elvira estaba quieta al pulsar E. La velocidad registrada para la mula era aún de 1,316 m/s. La escena reutilizaba las marcas de apoyo de la última zancada después de animar las patas quietas. AY1 vuelve a calcularlas tras el cambio de postura.

En las dos ejecuciones, las cuatro partidas anteriores a E fueron idénticas byte por byte. La incidencia se aprecia en la captura `Viaje_2_cargar_mitad.jpg` a los 377,1 s. Se midió la media de luminancia de cuatro cuadrados de 11 × 11 píxeles desde la esquina superior izquierda de las capturas JPEG a 1152 × 648, en una escala de 0 a 255.

| Centro en píxeles | Observación | AW | AY1 |
| --- | --- | ---: | ---: |
| 395, 460 | Pavimento libre | 29,55 | 115,22 |
| 218, 557 | Pavimento libre | 32,20 | 63,09 |
| 292, 507 | Bajo un casco delantero | 40,07 | 28,25 |
| 342, 522 | Bajo el otro casco delantero | 32,12 | 24,50 |

El control geométrico de la transición de marcha a reposo recorre 1697 instantes y 6788 marcas en las cuatro maniobras. En [AW](Pacto/Cascos_AW.json) llegó a medir 440 mm de desviación. Al repetir las mismas transiciones con el ajuste de [AY1](Pacto/Cascos_AY1.json), ninguna marca quedó a más de 1 mm del centro previsto. La medición comprueba el centro en planta enviado al sombreador. Las capturas permiten comprobar el resultado sobre el suelo.

### Limitaciones observadas en AY1

Al seleccionar **Recua** el borde de las pestañas tapa parte de una línea de la sección anterior. Los dos destinos de los sacos quedan legibles. En la primera entrega la cola parece interrumpirse donde se une a la grupa de la mula. En el puesto se ven pavimentos en estudio y algunas fachadas del fondo aún carecen de detalle.

## Cómo se mueven los personajes en las tomas de referencia

Estos tres controles sirven para repetir un gesto concreto durante el desarrollo. Cada uno corresponde a la versión que se indica. Las cifras se obtienen de las posturas del juego al repetir sus entradas. Los tiempos se cuentan a 30 cuadros por segundo desde el cuadro cero.

| Toma | Instantes para repetir | Observación |
| --- | --- | --- |
| [Ruta del hito 05](Movimiento/Marcha_H05.json) | 01:25,467 y 01:25,833 | Al caminar sin el ramal, Elvira adelanta brazo y pierna del mismo lado. En el primer instante la bota derecha se adelanta 626 mm respecto a la izquierda y la palma derecha, 351 mm. En el segundo se adelantan las dos extremidades izquierdas. |
| [El silencio, AU](Movimiento/Atencion_base.json) | 01:14,500 a 01:28,000 | Durante la conversación, Beltrán conserva la postura de espera. A 01:20,300, cuando responde a Elvira, su cabeza sigue girada 34,5° en planta respecto a ella. |
| [El pacto, AY1](Movimiento/Esfuerzo_AY1.json) | 02:21,333 a 02:21,500 | Al tomar el primer saco, Elvira lo eleva 75,9 mm mientras la pelvis aún baja 15,2 mm. Al caminar con él mantiene el tronco a 5,1°. Falta una transición que haga perceptible el peso. |

El control de marcha coteja 214 posiciones de la [ruta grabada](../../../Tomas/H05/Ruta.json). Entre los cuadros 1600 y 3099, 888 de las 1500 posturas presentan una separación longitudinal de las botas de al menos 380 mm. En esas 888 se adelanta también la mano del mismo lado. El control de atención mide la orientación de la cabeza sin seguimiento ocular. El del esfuerzo abarca las dos cargas y las dos entregas, con 847 posturas y entre 3,74 y 4,20 apoyos por segundo en los tramos con avance.

### Repetición con los personajes de P8

Se reprodujeron las mismas entradas y guardados con los personajes de la versión de ensayo P8. Los cuadros de referencia corresponden a las películas originales. Las lecturas de P8 proceden del motor con las mallas animadas.

- En la [repetición de la ruta](Movimiento/Marcha_P8.json) coinciden las 214 posiciones, el rumbo, el ramal y la velocidad. Los cambios en el seguimiento de la cámara alcanzan 8,5 cm de distancia respecto a Elvira y 15 cm de altura. En 936 de las 1500 posturas a 30 Hz se alcanzan los 380 mm entre botas. En las 936 avanza la mano opuesta. En la serie a 60 Hz se cumple la misma relación en 1877 de 1877 posturas seleccionadas. Al caminar en la recta entre los cuadros 2025 y 2119 la cabeza recorre 48,3 mm entre los dos extremos laterales respecto del eje del personaje.
- Al repetir [la charla con Beltrán](Movimiento/Atencion_P8.json), el eje horizontal de su cabeza queda a 0,03° de Elvira a los 300 ms de abrir la conversación. Al responder, en el cuadro 2409, la diferencia es de 0,04° en planta y 0,35° en tres dimensiones. Entre los cuadros 2408 y 2409 la palma se desplaza 0,51 mm.

Al repetir las cargas y entregas cambió la duración de cada gesto. La prueba toma el primer cuadro de cada uno como origen y comprueba la huella de las cuatro partidas. Las 847 posturas de [AY1](Movimiento/Gestos_AY1.json) coinciden con la serie original al descontar el número del cuadro inicial. En [P8](Movimiento/Gestos_P8.json) se midieron 1425 posturas.

| Medida en las cuatro maniobras | AY1 | P8 |
| --- | ---: | ---: |
| Instante en que el saco sube 2 mm desde la toma, respecto al punto más bajo de la pelvis | 4 a 6 cuadros antes | 5 cuadros después |
| Desplazamiento vertical del saco al llegar la pelvis al punto más bajo | 74 a 92 mm hacia arriba | Entre −0,2 y +0,2 mm |
| Apoyos por segundo en los pasos con avance | 3,74 a 4,20 | 1,92 a 2,01 |
| Inclinación del tronco al caminar | 5,1° constante | 1,6° a 6,7° |

En P8 la pelvis inicia el esfuerzo antes de levantar el saco. Cuando este alcanza los 2 mm de alzada, la pelvis ya ha recuperado entre 5,7 y 6,2 mm. La película de AY1 conserva el gesto anterior.

## Primeros pasos en el Trigo

Las versiones de ensayo AY1, P7 y P8 se identifican por las primeras doce cifras de la huella SHA-256 del HTML. Son `c23a2b7eeaaa`, `178710091171` y `7edead17e433`, respectivamente. Los controles se repiten con las fuentes de cada compilación. Las [62 maniobras](../giros.js) parten de la primera partida. Combinan giros a ambos lados, carrera hacia una esquina y retirada hasta la pared con el personaje de pie. El banco ejecuta 28 390 pasos a 60 Hz por versión.

| Máximo entre dos pasos de simulación | [AY1](Movimiento/GirosAY1_P8.json) | [P7](Movimiento/GirosP7_P8.json) | P8 |
| --- | ---: | ---: | ---: |
| Desplazamiento de la cámara | 3,747 m | 0,238 m | 0,237 m |
| Variación de inclinación | 27,93° | 1,45° | 1,45° |
| Cambio de visibilidad de Elvira, de 0 a 1 | 1,000 | 0,183 | 0,170 |

En las tres series, el punto de cámara queda libre en la comprobación de paredes a 18 cm. En P7, al girar el ratón suavemente sin caminar, la distancia de cámara oscilaba hacia delante y atrás. Se registraron 261 ventanas de 200 ms con tres o más inversiones de más de 1 cm. En P8 hubo cero en las mismas 6 069 ventanas de análisis. Son ventanas solapadas. El [método](../LEEME.md) permite localizar los casos por maniobra y paso.

Para comprobar la entrega de movimientos de ratón en grupo se repitieron trece recorridos con el módulo de entrada de P8. Cinco proceden de la serie anterior. En la segunda ejecución se entregaron hasta seis pasos de una sola vez, conservando el tiempo de cada movimiento. [Los 6 500 pasos](Movimiento/FechasP8.json) coinciden en todos los campos del registro a cinco decimales. Este ensayo mide la respuesta del motor con entradas conocidas.

### Coste de los mandos y la cámara

Se midieron seis recorridos en Node 24.22.3 sobre Linux x64. La primera pasada fijó las trayectorias esperadas y las tres siguientes reprodujeron exactamente las posiciones de referencia de cada versión, con 11 535 pasos cronometrados por variante.

| Versión de ensayo | CPU media del hilo por paso | Mediana de tiempo transcurrido por paso | Medianas en las tres repeticiones |
| --- | ---: | ---: | ---: |
| [P6](Movimiento/Coste_P6.json), HTML `16713120e962` | 251 μs | 185 μs | 184, 186 y 183 μs |
| [P8](Movimiento/Coste_P8.json) | 259 μs | 180 μs | 184, 170 y 188 μs |

Cada paso incluye la física, el ajuste de la cámara y la segunda consulta de la vista. Falta el trabajo de animación, dibujo, sonido e interfaz. El contador de CPU avanzó por bloques. En más de 10 000 intervalos de cada variante devolvió el mismo valor en dos lecturas seguidas. Otros procesos compartían el núcleo y hubo esperas de más de un segundo. Las cifras sirven para acotar el coste parcial del cálculo en estas condiciones. No permiten atribuir a los cambios una mejora de velocidad ni estimar imágenes por segundo en una máquina de juego.
