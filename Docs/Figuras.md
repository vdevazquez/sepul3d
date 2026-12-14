# Figuras y utilería de Los dos sacos

Abre [Galeria.html](../Pruebas/Figuras/Galeria.html) en un navegador con WebGL 2. Usa el selector para ir al **ensayo 11, Subida El Salvador**. Arrastra para girar, acerca con la rueda y pulsa espacio para reanudar o detener la marcha. Puedes alternar la luz y recuperar el encuadre inicial. Hay [trece capturas](../Pruebas/Figuras/Capturas/) para consultar sin aceleración 3D.

![Elvira sube a 1,15 m/s sobre la malla de medio metro, junto al eje cartográfico](../Pruebas/Figuras/Capturas/ascenso.png)

*Subida El Salvador a 41,99 m del inicio. La pendiente local calculada sobre un metro del eje es del 23,8 %. El anillo de tierra roja marca el pie de apoyo. La malla representa el relieve estimado. Los peldaños y descansillos siguen pendientes de levantamiento.*

Las primeras diez vistas muestran figuras, animales y objetos en un plano de inspección. Las tres últimas reproducen fragmentos de 14 × 14 m del relieve del juego con su triangulación de 0,50 m y los triángulos locales del desembarco superior, sin edificios. La línea clara sigue el eje de OpenStreetMap. Las fichas muestran este y norte en metros ETRS89 / UTM 30N, cota estimada y pendiente local. Se puede inspeccionar la [bajada](../Pruebas/Figuras/Capturas/descenso.png) a 3,81 m del extremo alto y la [curva de Barbacana a Santos Justo y Pastor](../Pruebas/Figuras/Capturas/curva.png) a 152,27 m del arranque en el Trigo.

## Elvira a la altura de los ojos

[Elvira en la calle](../Arte/Figuras/Elvira/Comparar.html) compara fotogramas de la página de referencia con una prueba de gesto sobre la misma malla y otra de vestuario de viaje. Al hablar con Sol mantiene la mano izquierda cerca de la bandolera y abre la derecha. La prueba conserva los pies del juego. En la vista de seguimiento se mantiene además la cámara habitual. Para examinar el rostro y las prendas se emplea una cámara de observación a 1,65 m sobre la calle.

El archivo reúne 24 capturas sin retoque, repartidas en diez encuadres con el mismo instante y la misma lente para cada pareja. [La subida desde la espalda](../Arte/Figuras/Elvira/Vistas/subida_viaje.jpg) y [la vista desde arriba](../Arte/Figuras/Elvira/Vistas/rodilla_viaje.jpg) permiten comparar cómo cae la saya en el metro 89,4 del eje. El [archivo de Blender](../Arte/Figuras/Elvira/Elvira.blend) conserva cuatro poses editables.

Estas variantes de arte se entregan aparte. El [cuaderno de vestuario](../Arte/Figuras/Elvira/LEEME.md) señala las miniaturas del siglo XIII consultadas, las decisiones de ficción, los límites del ajuste y la fuente de las mallas. La carga, el agarre del ramal y los personajes de la partida continúan usando los modelos principales.

## El puesto de Inés

[Compara las ocho vistas de la fila](../Pruebas/Figuras/Espera/Comparar.html) con el ratón, el dedo o las flechas del teclado. Elige «Silencio» para ver el efecto de dejar a Inés sin amparo al terminar el primer día. Siete vecinos esperan ante tres hogazas. El primer cliente sujeta su bolsa y mira al mostrador. La segunda cliente sostiene una cesta vacía. Al fondo, un vecino mantiene ambas manos a la espalda.

![La fila del puesto de Inés en la rama del silencio](../Pruebas/Figuras/Espera/CalleH/09.jpg)

Las decisiones siguen determinando la oferta y la cola. En la reparación posterior quedan ocho hogazas y cuatro clientes. La [prueba de los cuatro desenlaces](../Pruebas/Figuras/Espera/LEEME.md) contrasta los objetos visibles y la conversación con Inés. Las siete siluetas añaden 1.732 triángulos y cuatro llamadas al dibujarlas juntas en el estudio. El banco para Unreal incluye siete mallas y 840 poses. Los gestos y el vestuario son interpretaciones para la ficción. En 239 de las 608 posturas de presión contra otra figura aún se intersecan triángulos, incluidos 33 casos con un artículo de la fila.

## Qué se ha creado

Las personas, herramientas y animales son modelos provisionales propios de la ficción. Su fuente es [figuras.js](../PrototipoWeb/figuras.js). El vestuario, la albarda, los colores y los patrones tienen carácter interpretativo. La forma del aro necesita revisión histórica. El sello del horno es inventado. Las muescas visibles cuentan ocho en el puesto y seis junto a Domingo. El molino y el horno son decorados independientes.

| Recurso en reposo | Ancho × altura × fondo en metros | Observación |
|---|---|---|
| Elvira | 0,61 × 1,68 × 0,48 | Manteleta rojiza, saya azul, zurrón y ramal |
| Mula | 0,75 × 1,88 × 2,20 | El ancho con los dos sacos alcanza 1,05 m |
| Carro | 1,62 × 1,64 × 1,35 | Lona cerrada o recogida, dos cargas independientes |
| Puesto | 1,88 × 2,19 × 1,07 | Entre cero y catorce hogazas visibles |
| Cuenta | 0,86 × 1,38 × 0,61 | Tabla de recepción y pieza retirada |
| Horno y molino | 3,60 × 2,34 × 2,34 | Incluyen la base de exposición |

El cuerpo sigue la marcha mediante cadenas de dos segmentos. Elvira acorta la zancada en pendiente y al girar, flexiona las rodillas y recoge los pies de uno en uno al frenar. La saya se deforma por secciones entre las piernas. El peso de la carga cambia la postura de la mula. El ramal se ancla a una mano y a la anilla de la cabezada.

## Acabado de proximidad

En [El paño y la recua](../Pruebas/Figuras/Oficio/Comparar.html) puedes deslizar la línea por doce poses, incluidas la mano al sostener un saco, la cara de Elvira en sombra, la albarda y el vellón. Siete permiten aislar también el color del GLB. Esa vista reproduce el material en Three.js y sigue pendiente de validación dentro de Unreal.

![Elvira y el nuevo acabado del paño](../Pruebas/Figuras/Oficio/B/espalda.jpg)

*Los hermanos Elvira y Martín comparten la cenefa de rombos con su recua. La orla es una elección de arte. La forma del paño, el gesto de los labios y los dedos agrupados siguen siendo provisionales.*

Blender calculó 1 313 152 rayos de oclusión de proximidad por piezas articuladas. El color y las normales se entregan en los GLB. Three.js añade el tejido, el pelo, las puntadas y el parpadeo ligado al reloj de la partida. En los 16 modelos tratados se compararon 2 512 poses antes y después del acabado. Se conservaron exactamente las posiciones, los índices, las matrices de apoyo y los agarres. A seis metros se conmuta a un material más económico. En diez comparaciones a esa distancia, sobre 7 387 200 píxeles, cambió un solo píxel en tres niveles de 255.

En [Unreal](Unreal.md) se preparó un material opcional llamado `M_Tejido` con las 46 072 coordenadas de los 16 modelos y cuatro canales de textura. Se ha comprobado el orden de los datos y la compilación independiente del [programa de sombreado](../Content/Python/Tejidos.ush). La proyección de la trama es más sencilla y el parpadeo queda en Three.js. Falta comparar estos materiales dentro del motor.

En la [prueba de renderizado de figuras](../Pruebas/Figuras/Oficio/LEEME.md), el coste mediano de 84 lecturas por versión a 1 080 × 684 con Mesa llvmpipe pasó de 15,35 a 22,00 ms. En la vista de seguimiento a 3,54 m pasó de 14,1 a 15,5 ms. Los planos de manos y lana cuestan más. Estas cifras corresponden al banco de modelos sin el pueblo.

## Contacto con el terreno

La zona central usa una rejilla de **611 × 611 nodos a 0,50 m** interpolada a partir del LiDAR PNOA del 13 de septiembre de 2025, con apoyo del MDT05. La zona exterior conserva el paso de 5 m. En las zonas con detalle local, la consulta del suelo da prioridad a [los triángulos de detalle](../PrototipoWeb/borde.js). La orientación de la suela se ajusta al terreno bajo toda la huella. El cálculo comprueba el centro, el contorno, los cruces con las aristas de la rejilla y los nodos interiores. La huella permanece fija hasta que se levanta el pie. En las caras irregulares se recortan las aristas por el contorno de la suela para comprobar también los puntos interiores.

En [medidas.json](../Pruebas/Figuras/medidas.json) figuran **1 307 apoyos en 27 383 instantes**. El ensayo desplaza cada figura por el eje cartográfico a velocidad constante, sin respuesta de colisiones. Las cifras de frecuencia son pasos de simulación. El rendimiento gráfico se mide por separado.

| Ensayo a 60 Hz | m/s | Muestras | Apoyos | Pasos de ajuste en giro | Hueco máximo del extremo elevado |
|---|---:|---:|---:|---:|---:|
| Barbacana a pie | 1,65 | 3448 | 151 | 0 | 4,8 mm |
| Barbacana en carrera | 4,20 | 1355 | 89 | 0 | 7,2 mm |
| Barbacana, Elvira con ramal | 1,90 | 2995 | 144 | 0 | 4,3 mm |
| Barbacana, mula cargada | 1,48 | 3844 | 240 | 1 | 2,9 mm |
| Subida El Salvador | 1,15 | 4844 | 199 | 0 | 26,8 mm |
| Bajada El Salvador | 1,36 | 4096 | 182 | 0 | 25,0 mm |
| Trigo hasta el entorno del museo | 1,65 | 6801 | 302 | 2 | 6,3 mm |

En los siete ensayos se registraron cero cortes bruscos de apoyo. La deriva de la huella, la penetración en los puntos comprobados y la separación del punto más próximo al terreno fueron inferiores a 0,01 mm. La prueba incluye puntos adicionales en el interior y el perímetro. Una suela rígida puede sostenerse por un lado y dejar el otro elevado sobre un cambio de pendiente. La última columna mide ese hueco.

**Esta precisión corresponde a la simulación.** En los [datos reservados del LiDAR](../Arte/Nube/estadistica.json), el percentil 95 de la diferencia vertical en la franja de la Subida alcanzó 5,67 cm para 120 puntos. La comparación usa el mismo vuelo. La Subida salva 20,89 m estimados en 92,83 m de planta. Hace falta medir en tierra las cotas, la geometría y la posición de cada escalón antes de evaluar el contacto con peldaños físicos.

Como control de la rejilla regular se lanzaron 10 000 rayos verticales sobre la triangulación de Three.js. La diferencia máxima respecto a la consulta de apoyo fue inferior a 0,001 mm. Se excluyeron de este control las celdas trianguladas por separado. Su número y los rayos repuestos figuran en el registro de medidas. El ensayo de marcha sí consulta la superficie local de esas celdas. Se comprobaron [8 724 rayos adicionales](../Pruebas/Figuras/Apoyo/aristas.json) en 209 celdas del desembarco superior, el pretil y el perfil lateral, con una diferencia máxima inferior a 0,001 mm. En las 2 000 muestras centrales de rejilla regular, la diferencia absoluta mediana entre el relieve actual y el antiguo MDT05 interpolado fue de 0,324 m.

## Giros, frenada y navegación

El [vídeo de 15,3 segundos](../Pruebas/Figuras/Apoyo/La_pisada.mp4) muestra el cambio de sentido, la media vuelta y la carrera libre con una pausa en cada momento de interés. Abre [La pisada en El Salvador](../Pruebas/Figuras/Apoyo/Comparar.html) para comparar seis secuencias de Elvira a cámara lenta. En la primera, alterna los cuadros 131 y 132 con **−1** y **+1**. La huella roja fina señala el punto del que resbalaba el pie derecho al invertir el sentido. La revisión conserva la huella plantada y levanta el pie opuesto.

![Comparación del apoyo al invertir las teclas en El Salvador](../Pruebas/Figuras/Apoyo/Capturas/retroceso.png)

*Metro 90,28 del eje. El pie derecho se desplazaba 222,6 mm en un cuadro. Tras el ajuste, el movimiento de la huella queda por debajo de 0,01 mm en la simulación. El relieve combina la malla de medio metro y los triángulos locales del desembarco. El detalle del calzado y el roce con la falda son provisionales.*

En las [42 pruebas de la Subida](../Pruebas/Figuras/Apoyo/LEEME.md) se compararon 57 852 poses por versión. Se probaron ambos sentidos, marcha y carrera, con giros, reinicios y paradas a 60, 30 y 15 Hz. Al pedir carrera en las pendientes más fuertes, el motor limita la velocidad a 1,15 m/s al subir y 1,36 m/s al bajar. Se añadieron ensayos sobre el eje a 1,65 y 4,20 m/s sin el límite ni las colisiones. Entre las muestras revisadas desaparecieron los 158 solapes detectados de vértices de bota y las 590 pérdidas de ambos apoyos en marcha lenta. El giro máximo de una bota en carrera libre a 60 Hz pasó de 25,3° a 8,4° por cuadro.

El [registro histórico](../Pruebas/Figuras/registroInicial.json) corresponde a la rejilla anterior al retoque de Barbacana. La prueba actual a velocidad constante incluye un paso de ajuste de la mula a los 63,10 s y dos de Elvira a los 92,13 y 92,25 s. En el recorrido largo a 60 Hz el [desplazamiento máximo del pie entre cuadros](../Pruebas/Figuras/continuidad.json), incluido el vuelo, es de 97,4 mm. El máximo vertical de la cintura es de 28,4 mm.

En la [prueba de navegación](../Pruebas/Figuras/recorrido.json) se ejecutó el controlador del juego con colisiones, seguimiento automático y frenada. Los nueve ensayos incluyen un segundo tras la parada. En la subida la distancia final en planta al objetivo es de 0,093 m, en la bajada de 0,228 m y en el recorrido largo de laboratorio de 0,107 m. El recorrido de bajada termina con un desplazamiento lateral junto al Teatro. En el recorrido largo el desplazamiento máximo del pie entre muestras pasa de 99,1 mm a 60 Hz a 375,4 mm a 15 Hz. Una cadencia gráfica baja todavía puede hacer que la animación se vea entrecortada.

Se probaron nueve distribuciones de S1 y S2 entre corral, mula y horno, ocho niveles de pan y 240 poses de anclaje por extremo del ramal. La comprobación de anclajes cubre la transformación local y mundial. Faltan la articulación de los dedos y la simulación física de la cuerda. La carrera puede mostrar intersecciones leves de manga y capa o de tela y bota. Quedan pendientes las expresiones faciales completas, la marcha de la mula con cojera, las variantes de oficio, el vestuario documentado y las animaciones finales.

En [50 pasadas por la franja lateral](../Pruebas/Figuras/Apoyo/lateral.json) del tramo alto de la Subida se registraron 13 573 cuadros y 12 615 pares de apoyo consecutivos sin deslizamientos superiores a 0,01 mm. Los 694 avisos de pisada coincidieron con el retorno de la bota al suelo después de una elevación mínima de 12 mm.

## Las huellas en la partida

Abre el [álbum de capturas](../Pruebas/Figuras/Apoyo/Partida/Ver.html) y pulsa **Ver antes** para comparar la cámara en el mismo instante, al girar en El Salvador o al salir de la Puerta del Azogue. **Marcar pies** señala el centro de cada bota. El verde indica el apoyo y el dorado, la fase de vuelo.

![Al girar en el tramo alto de El Salvador](../Pruebas/Figuras/Apoyo/Partida/encuadre_giro.jpg)

*Cuadro 451 de la inversión con W y S, en el metro 90,06. Con el encuadre anterior, el borde de la suela salía de la pantalla en 36 píxeles. La [cámara anterior](../Pruebas/Figuras/Apoyo/Control/Encuadre/encuadre_giro.jpg) y la nueva miran desde el mismo sitio. La cámara revisada deja una reserva de 14 píxeles en la ventana de 1 280 × 720.*

En la [prueba de encuadre](../Pruebas/Figuras/Apoyo/encuadre.json), los 15 945 cuadros simulados conservaron dentro de la pantalla los doce vértices de cada suela y la cabeza. El margen inferior mínimo fue de 14,00 píxeles al invertir el sentido en la cresta, de 18,84 en la Subida completa con regreso y de 23,02 desde el Trigo al Azogue. Estas cifras se refieren a los tres recorridos de prueba con la cámara por defecto. Un giro libre, el zoom, las oclusiones y las posiciones muy próximas a la pared pueden producir otros encuadres.

Al repetir los 15 945 cuadros en el navegador, los tres mínimos de margen inferior coincidieron con el cálculo de Node.js. El álbum conserva también el cambio de luz entre compilaciones. En el [giro de la cresta](../Pruebas/Figuras/Apoyo/Partida/desnivel_giro.jpg), el [paso del Azogue](../Pruebas/Figuras/Apoyo/Partida/desnivel_ruta.jpg) y el [último tramo de la Subida](../Pruebas/Figuras/Apoyo/Partida/desnivel_subida.jpg) se guardaron los instantes de mayor diferencia de cota en el contacto de la suela con el pavimento. El máximo fue de 0,00518 mm. La mayor discrepancia entre la malla del pavimento y la del relieve alcanzó 0,00660 mm [al comenzar el ascenso](../Pruebas/Figuras/Apoyo/Partida/desnivel_arranque.jpg). Las medidas comprueban la coincidencia entre superficies digitales. El [informe de apoyos](../Pruebas/Figuras/Apoyo/LEEME.md) detalla las 495 766 muestras.

Las [pistas de la misión](../Pruebas/Figuras/Apoyo/pistas.json) son elementos de ficción. El rastro de la mula deja granos con su surco y hebras de cáñamo. La revisión de los raspones sustituyó las cuatro pisadas de la primera maqueta por dos marcas anchas y la pasada oblicua de una rueda sobre el extremo de una de ellas. La cota de cada vértice se calcula en su sitio. Los dos indicios se pueden examinar en [primera persona](../Pruebas/Figuras/Apoyo/Partida/grano_vista.jpg). El [trigo de cerca](../Pruebas/Figuras/Apoyo/Partida/grano_detalle.jpg) y la [rodada](../Pruebas/Figuras/Apoyo/Partida/huellas_detalle.jpg) se muestran con una cámara especial de inspección. El perfil fino de las semillas pequeñas y el desgaste del barro son detalles del material de Three.js.

## La mula bajo el Azogue

![Control de visibilidad al volver con S2](../Pruebas/Figuras/Apoyo/Ramal/Revision.png)

*Vuelta con S2, cuadro 311 del recorrido de laboratorio, con la cabeza y el torso de Elvira señalados en ambas vistas. A la izquierda, Lope y la mula se cruzan delante de ella. A la derecha, el nuevo seguimiento la muestra al acercarse a la puerta. La abertura y la forma de las jambas son provisionales.*

El [álbum de diez parejas](../Pruebas/Figuras/Apoyo/Ramal/Comparar.html) muestra la marcha, el cambio de hombro de la cámara, la suelta y la nueva toma del ramal desde ambos lados del umbral. La [planta de la maniobra](../Pruebas/Figuras/Apoyo/Ramal/Planta.svg) explica una corrección anterior. El disco de la mula pasaba por la puerta, pero el saco derecho sobresalía y penetraba 21,0 mm en la jamba. En la [prueba con la albarda ajustada](../Pruebas/Figuras/Corral/Azogue.json), con S2 como única carga, quedan 27,8 cm de margen al ir y 45,7 cm al volver a 60 Hz. El ensayo suma 3.740 cuadros en seis recorridos, con la mula vacía, con S2 y con los dos sacos en ambos sentidos. No se detectaron cruces con las jambas de la malla de ensayo.

En 30 arranques el deslizamiento máximo del casco apoyado pasó de 78,56 mm a menos de 0,01 mm. Al tomar la cuerda por primera vez, el desplazamiento de la punta de la oreja entre cuadros se redujo de 39,99 a 6,97 cm. Se conservaron las trayectorias y las 18 acciones de los ocho ensayos. El [informe de la mula](../Pruebas/Figuras/Apoyo/Ramal/LEEME.md) recoge también las interposiciones breves que persisten, la rapidez de algunos pasos fuera del apoyo y la prueba de proximidad a la cabeza en pendientes. El ajuste corresponde al prototipo Three.js.

## La mano y el ramal

En la [maniobra de Barbacana](../Pruebas/Figuras/Continuidad/Maniobra/LEEME.md) se suelta el ramal antes de retomarlo un cuarto de segundo después. El cabo corre por la mano y el salto entre dibujos al volver al agarre pasa de 86,05 a 5,91 cm. La suelta se prolonga solo al caminar en espacio libre con la mula por detrás. La toma tardía desde el suelo y algunas posturas contra muros conservan problemas de contacto. La cabeza y el cuello del animal pueden tapar la mano durante el cruce de peatones.

La [prueba de visibilidad de la mano](../Pruebas/Figuras/Continuidad/Maniobra/Lectura/LEEME.md) cambia el giro del brazo y la caída del cordón manteniendo la trayectoria de cámara. Entre 40 y 42 s, con cámara normal, hay 37 cuadros de 60 con al menos diez píxeles de mano y cinco del segundo tramo, frente a 14 en el control. Con cámara suave se pasa de 17 a 44. El primer tramo aún puede quedar oculto. Los roces con la saya y las intersecciones bajo presión deliberada se contabilizan aparte.

El [control de Fernán González](../Pruebas/Figuras/Fernan/LEEME.md) comprueba que la pareja se detiene frente al pretil, conserva una ruta por cada cota y puede girar sin atravesar el cierre. Las dos guías ensayadas desplazan la marcha dentro de la calle sin mover el eje cartográfico. El control separa los intentos de paso en marcha de la adaptación de antiguas partidas cuyo origen quedaría dentro de un obstáculo nuevo.

## El traslado de cada saco

![Elvira sube el saco marcado por encima del costado del carro](../Pruebas/Figuras/Oficio/Calle/cargarS1_eleva.jpg)

*Corral del Azogue, 0,935 s desde la elección de S1. La primera cámara dejaba a Elvira detrás de un panel del carro. La vista corregida encuadra la elevación por el lado abierto. Las construcciones del fondo pertenecen a la maqueta catastral provisional.*

Elige la carga en el corral o la entrega a Inés. Durante el traslado, **Esc** cancela la acción y la tecla de interacción, **E** por defecto, la completa. En Ajustes se puede desactivar «Animar la carga y descarga». La opción de cámara suave reduce el giro del plano.

[porte.js](../PrototipoWeb/porte.js) lee el ID y la posición anterior a la decisión. Oculta solo las copias fijas del saco seleccionado y traslada una malla entre los puntos de origen y destino. Elvira flexiona las rodillas, se inclina, toma la tela con ambas manos y da pasos calculados en las coordenadas del juego. Camina alrededor del carro, de la mula y de la cola de clientes. La albarda desciende con el peso y se inclina hacia el costado cargado. Cada saco llega a su extremo de la mesa, donde queda sitio para el pan de la jornada. La hornada de más de ocho hogazas vuelve a ocupar la mesa.

Si la mula llega a ocupar el costado de trabajo, el controlador puede apartarla unos pasos antes del traslado. Al descargar, el primer cliente puede ceder el paso y volver a su turno. En el [ensayo de cascos](../Pruebas/Figuras/Corral/LEEME.md) doscientas trayectorias cubren avances, retrocesos y pasos laterales entre 14 y 165 cm, sobre el terreno del corral y planos inclinados de prueba. En cada muestra quedan al menos dos cascos apoyados.

El controlador mantiene el mundo en pausa hasta que se completa o cancela el gesto. La partida conserva la posición jugable de Elvira. El plano de detalle usa una figura temporal que se sitúa al alcance de la carga. Al volver al control hay un cambio de plano. Durante el gesto se ocultan el ramal, los rótulos y los viandantes de paso que invaden el espacio de trabajo. El relato permite pedir ayuda. En ese caso sigue siendo Elvira quien aparece trasladando el saco. Quedan pendientes el mozo, la sujeción de las ataduras y la simulación del peso y la deformación del grano. Las manos y el giro de la mula emplean animación calculada.

Las fotografías de esta tabla conservan la versión anterior del carro y la postura de toma, antes de apartar la mula y de que el primer cliente cediese el paso.

| Escena Three.js | Toma | Elevación | Recorrido | Depósito | Retirada |
|---|---|---|---|---|---|
| Carga S1 | [0,53 s](../Pruebas/Figuras/Oficio/Calle/cargarS1_toma.jpg) | [0,94 s](../Pruebas/Figuras/Oficio/Calle/cargarS1_eleva.jpg) | [3,72 s](../Pruebas/Figuras/Oficio/Calle/cargarS1_camina.jpg) | [6,91 s](../Pruebas/Figuras/Oficio/Calle/cargarS1_deja.jpg) | [7,51 s](../Pruebas/Figuras/Oficio/Calle/cargarS1_retira.jpg) |
| Carga S2 | [0,53 s](../Pruebas/Figuras/Oficio/Calle/cargarS2_toma.jpg) | [0,94 s](../Pruebas/Figuras/Oficio/Calle/cargarS2_eleva.jpg) | [2,77 s](../Pruebas/Figuras/Oficio/Calle/cargarS2_camina.jpg) | [5,01 s](../Pruebas/Figuras/Oficio/Calle/cargarS2_deja.jpg) | [5,61 s](../Pruebas/Figuras/Oficio/Calle/cargarS2_retira.jpg) |
| Descarga S1 | [0,53 s](../Pruebas/Figuras/Oficio/Calle/descargarS1_toma.jpg) | [0,94 s](../Pruebas/Figuras/Oficio/Calle/descargarS1_eleva.jpg) | [3,93 s](../Pruebas/Figuras/Oficio/Calle/descargarS1_camina.jpg) | [7,34 s](../Pruebas/Figuras/Oficio/Calle/descargarS1_deja.jpg) | [7,94 s](../Pruebas/Figuras/Oficio/Calle/descargarS1_retira.jpg) |
| Descarga S2 | [0,53 s](../Pruebas/Figuras/Oficio/Calle/descargarS2_toma.jpg) | [0,94 s](../Pruebas/Figuras/Oficio/Calle/descargarS2_eleva.jpg) | [3,85 s](../Pruebas/Figuras/Oficio/Calle/descargarS2_camina.jpg) | [7,18 s](../Pruebas/Figuras/Oficio/Calle/descargarS2_deja.jpg) | [7,78 s](../Pruebas/Figuras/Oficio/Calle/descargarS2_retira.jpg) |

![Elvira trae el segundo saco entre Inés y los vecinos junto a la mesa](../Pruebas/Figuras/Oficio/Calle/descargarS2_camina.jpg)

*Plaza del Trigo, descarga de S2 a los 3,85 s. La cola tapaba el traslado en una primera pasada. Se corrigió el seguimiento de cámara. Las [veinte capturas](../Pruebas/Figuras/Oficio/Calle/capturas.json) corresponden al juego web durante la misión. El [control anterior](../Pruebas/Figuras/Porte/) conserva las cinco fases de cada acción antes del cambio de materiales y de las pequeñas correcciones de posición de la mula. Los fondos y la ropa siguen en estudio.*

### Prueba de carga y descarga

[porte.json](../Pruebas/Figuras/porte.json) recoge 16 combinaciones a 60 Hz en las posiciones de las partidas 05 y 06. Se cambió el reparto de los dos sacos en copias de prueba para ensayar ambos órdenes. Se usaron pantalla apaisada 16∶9 y pantalla vertical 9∶16 con cámara suave. El evento de carga o descarga se aplicó una sola vez al final. Se comprobó que la animación conservaba la partida y la identidad del otro saco.

- El **contacto** se midió en 11.552 posiciones de palma durante el agarre. En 2.904 mediciones entre los triángulos de la palma y de la tela, la compresión visual sobre el eje de contacto fue de 1,78 a 2,71 mm, con objetivo de 2 mm. Es una medida sobre un eje. No descarta cruces entre los bordes de mangas, falda y elementos del carro. La deriva máxima del pie apoyado fue de 0,00179 mm en el modelo.
- Para la **cámara** se comprobaron 6.864 instantes. El personaje y la cámara permanecieron fuera de los muros. Los controles de oclusión sobre personas próximas, la mula y la utilería usan 3.456 rayos a intervalos de ocho cuadros. En las dos orientaciones de pantalla quedaron libres los rayos al centro del saco, la cabeza y las palmas. La prueba no incluye la posible ocultación de una mano por el saco o por el propio cuerpo de Elvira.
- El **tiempo de actualización** de JavaScript en Node.js fue de 0,379 ms de mediana, 16,0 ms en el percentil 95, 46,7 ms en el 99 y 250,1 ms de máximo. El 4,72 % de las actualizaciones superó 16,67 ms en esta ejecución. Preparar una ruta y su cámara costó entre 12,9 y 796,1 ms al iniciar cada traslado. Son tiempos transcurridos en una máquina compartida, sin dibujar el mapa. La primera reacción puede demorarse en un equipo cargado. La prueba de fotogramas por segundo se realiza por separado.
- Las **colocaciones adicionales** conservan la posición de Elvira, varían la de la mula entre 1,73 y 5,30 m y piden ayuda en la distancia larga. En [el plano 10](../Pruebas/Figuras/variantesPorte.json) se admitieron 154 casos sintéticos. Hubo 36 retiradas previas de la mula y 8 gestos del primer cliente para dejar paso. [Al migrar desde el plano 9](../Pruebas/Figuras/Corral/DesdePlano9.json) se admitieron 162 casos con 41 retiradas y 8 gestos. En ambos grupos se comprobó la cancelación sin cambiar la partida. No aparecieron fallos de alcance superiores a 5 mm, rutas sin resolver ni pérdidas de encuadre en las muestras. La [explicación de los filtros](../Pruebas/Figuras/Corral/LEEME.md) distingue ambas series del control anterior de 168 casos.

## Escucha de los animales

[Escucha.html](../Pruebas/Figuras/Fauna/Escucha.html) permite alternar entre las voces y el ambiente del juego, o saltar a cualquiera de las siete respuestas de la mula y las ovejas. Son 18 segundos de prueba con cortes entre las posiciones de la misión. Los sonidos son síntesis propias. El [informe de audio](../Pruebas/Figuras/Fauna/LEEME.md) recoge las comprobaciones de distancia, muros, marcha, recogida de ovejas y mezcla, junto al banco mono para el motor.

## Arbolado y coches del vuelo de 2023

[Comparar las dos ortoimágenes](../Pruebas/Figuras/Alzado/Comparar.html) permite revisar en las mismas coordenadas doce copas y tres coches. Los controles ocultan las marcas, amplían las parejas de vistas o aíslan C09, C12 y C13. En estas tres copas hay pocos retornos compatibles con vegetación y el vuelo expedito de 2025 presenta diferencias. Las otras nueve alturas se estiman con el percentil 95 de los retornos LiDAR filtrados. La especie, los fustes y las ramas son provisionales. Los coches reproducen la disposición de julio de 2023 y sus dimensiones aparentes. Su permanencia actual queda sin confirmar.

![Ajuste de las ruedas al relieve de medio metro](../Pruebas/Figuras/Alzado/Capturas/rueda.jpg)

*V01 en un recorte de terreno sin edificios. Los neumáticos se inclinan con el conjunto y corrigen por separado la altura de rodadura. Sobre la malla de medio metro, los doce apoyos quedan a menos de 0,12 mm del suelo modelado. La prueba cuantifica la colocación virtual.*

Las [ocho capturas de alzado](../Pruebas/Figuras/Alzado/Capturas/), incluidas la [copa C04](../Pruebas/Figuras/Alzado/Capturas/barbacana.jpg) y la [agrupación C05–C07](../Pruebas/Figuras/Alzado/Capturas/jardin.jpg), muestran únicamente esta capa y el suelo. El [informe de alzados](../Pruebas/Figuras/Alzado/LEEME.md) recoge coordenadas, incertidumbres, tiempos, licencia, comprobación en Blender y dos GLB adicionales para el motor.

## Exportación y reconstrucción

Los [25 archivos GLB](../Pruebas/Figuras/GLB/) tienen un nodo de transformación identidad, una malla y un material mate con colores lineales por vértice. Están expresados en metros, con Y arriba, frente local −Z y origen entre los pies o en la base. El puesto y los carros se exportan vacíos para poder representar cada unidad por separado. El zócalo de los decorados baja 0,151 m respecto al suelo de exposición.

Blender 4.3.2 importó los 25 recursos y comprobó escala, vértices, número de triángulos, atributo de color y pivote. Véase [importacion_blender.json](../Pruebas/Figuras/importacion_blender.json). El script también puede crear una escena editable de inspección. En Blender el frente del modelo queda hacia +Y y la vertical en +Z. Conservar los colores de vértice en el material de destino y aplicar la conversión a centímetros solo una vez.

Los JSON de marcha contienen matrices en orden de columnas. Para cada rango de vértices contiguos se multiplica la matriz del cuadro por la inversa de la matriz base. La costura de la falda se ajusta con cinco tramos por sección. Son ciclos en el sitio. El ajuste al terreno descrito arriba corresponde al prototipo Three.js.

| Ciclo | Velocidad en m/s | Cuadros | Rangos |
|---|---:|---:|---:|
| Elvira | 1,65 | 24 | 55 |
| Mula | 1,48 | 32 | 17 |
| Vecino | 1,13 | 30 | 57 |
| Vecina | 1,13 | 29 | 55 |
| Lope | 1,45 | 27 | 55 |

[comparacion_ciclos.json](../Pruebas/Figuras/comparacion_ciclos.json) verifica la reconstrucción en Node.js frente a las posiciones originales de Three.js con errores máximos inferiores a 0,001 mm. Falta validar en Unreal el resultado en pantalla, las colisiones por recurso y el coste frente al mapa vacío.

Para repetir desde la raíz de Sepulveda, instala las dependencias de PrototipoWeb con `npm ci` en ese directorio. Se comprobaron Node.js 24, Blender 4.3.2 y [Chromium 156 mediante Playwright](../Pruebas/Figuras/navegador.json). Puedes indicar la ruta del navegador con `CHROMIUM`. La última orden con `--guardar` crea Muestrario.blend dentro de Pruebas/Figuras. Omite los dos últimos argumentos para validar sin guardar una escena.

```sh
node Pruebas/Figuras/apoyos.mjs
node Pruebas/Figuras/paso.mjs
node Pruebas/Figuras/recorrido.mjs
node Pruebas/Figuras/porte.mjs
node Pruebas/Figuras/variantesPorte.mjs
node Pruebas/Figuras/variantesPorte.mjs --desde-guardado
node Pruebas/Figuras/variantesPorte.mjs --sin-obras
node Pruebas/Figuras/Corral/posiciones.mjs
node Pruebas/Figuras/Corral/apoyos.mjs
node Pruebas/Figuras/Corral/carga.mjs
node Pruebas/Figuras/Corral/huellas.mjs
python Pruebas/Figuras/capturasPorte.py
node Pruebas/Figuras/galeria.mjs
python Pruebas/Figuras/capturas.py
node Pruebas/Figuras/exportar.mjs
node Pruebas/Figuras/ciclos.mjs
node Pruebas/Figuras/verificar_ciclos.mjs
blender -b --factory-startup --python-exit-code 1 --python Pruebas/Figuras/verificar_blender.py -- --guardar
```

La galería incluye Three.js bajo licencia MIT. Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Obra derivada de MDT05 © Instituto Geográfico Nacional, CC BY 4.0. El recorrido usa ejes derivados de © OpenStreetMap contributors bajo ODbL 1.0. Véanse las [fuentes y licencias](Fuentes.md).
