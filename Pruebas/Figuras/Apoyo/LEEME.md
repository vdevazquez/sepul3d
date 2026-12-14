# La pisada en El Salvador

[Ver la prueba en MP4](La_pisada.mp4) · [Comparador interactivo](Comparar.html) · [Fotos de la partida](Partida/Ver.html) · [Capturas de inspección](Capturas/) · [La mula en el Azogue](Ramal/LEEME.md)

El vídeo muestra el cambio de sentido, la media vuelta y la carrera sintética. Dura 15,3 segundos. Se grabó cuadro a cuadro en Three.js y se reproduce a un tercio de velocidad con una pausa de 1,9 segundos por toma. El [control del archivo](video.json) recoge sus 306 imágenes a 1 440 × 900, la codificación H.264 y los identificadores SHA-256. El vídeo se entrega sin pista de audio.

Abre [Comparar.html](Comparar.html) en un navegador con WebGL 2. La primera toma reproduce un cambio de sentido en la parte alta de la Subida. Pulsa **−1** y **+1** para alternar los cuadros 131 y 132. En el control, la huella roja fina es la posición anterior del pie derecho. La revisión conserva la huella verde mientras levanta y gira el izquierdo. Pulsa **Avanzar ×⅓** para continuar a cámara lenta.

![Elvira invierte el sentido en la Subida](Capturas/retroceso.png)

*El mando pasa de avanzar a retroceder con la vista fija. A los 2,217 s la raíz del personaje se desplaza a 0,15 m/s sobre una pendiente interpolada del 68,5 %. En la versión anterior el pie derecho se desplaza 222,6 mm en un cuadro pese a estar apoyado. Su posición en la revisión permanece fija.*

La vista de cada lado usa la misma posición, rumbo, hora y velocidad de la simulación. Arrastra para girar los dos encuadres o acerca con la rueda. La tecla **Espacio** pausa o reanuda. Las flechas derecha e izquierda avanzan y retroceden un cuadro. **Ver cuerpo** muestra el ajuste de cadera y rodillas. **Reiniciar** vuelve al instante seleccionado para esa prueba.

| Toma | Instante de la simulación | Comprobación |
|---|---:|---|
| [Invertir el sentido](Capturas/retroceso.png) | 2,217 s | Invertir las teclas durante la frenada |
| [Último repecho](Capturas/cresta.png) · [Cuerpo entero](Capturas/cresta_entera.png) | 4,617 s | Recoger la pierna al ganar altura |
| [Media vuelta](Capturas/giro.png) | 3,950 s | Separar las botas sobre un peralte |
| [Descenso](Capturas/descenso.png) | 2,633 s | Apoyar la bota inferior sin desplazar el tobillo |
| [Parada breve](Capturas/freno.png) | 5,267 s | Reiniciar el paso tras una pausa de 0,09 s |
| [Carrera libre](Capturas/carrera.png) | 15,333 s | Girar una bota durante el vuelo a 4,20 m/s en un ensayo sintético |

El código del visor está en [vista.html](vista.html), [vista.js](vista.js) y [montar.mjs](montar.mjs). El recorte guarda las mismas cotas de 32 bits de la rejilla de 0,50 m y sus diagonales. En la parte alta usa los vértices y las caras del [detalle del desembarco](../../../Arte/Subida/Desembarco.json). El vídeo, sus capturas y el visor corresponden a la revisión anterior al perfil lateral. Las mediciones repetidas con el perfil conservan las conclusiones de ese ensayo. Reproduce el eje y el relieve, sin dibujar edificios. Las posiciones de las cinco tomas de juego provienen del motor con sus colisiones. La carrera libre recorre el eje directamente. El [control de navegador](navegador.json) comprueba las lecturas en Chromium de escritorio y el [encuadre móvil](Capturas/movil.png), incluidos el avance y el retroceso hasta recuperar exactamente los valores anteriores.

La primera cámara de la carrera dejaba que el talud ocultase parte del calzado en 17 cuadros del vídeo. Se cambió de lado la cámara de inspección y se eligió una vista frontal para distinguir el giro de la bota en vuelo. El [control de visibilidad](camara.json) lanzó 10 476 rayos desde los encuadres iniciales del visor y otros 2 340 desde los del vídeo. Tras el cambio, todos llegaron al tobillo, la punta o el talón de cada pie sin atravesar el relieve. Los rayos comprueban el terreno. La otra pierna o la saya todavía pueden ocultar un pie.

## Qué fallaba

El código anterior guardaba la huella durante la marcha. Al bajar de 0,09 m/s dejaba de considerarla plantada, y una nueva orden de movimiento podía cancelar el gesto de frenada sin recoger la bota. El registro antiguo de deriva daba cero porque omitía esos cuadros.

El control nuevo considera en contacto una suela cuya elevación programada es de hasta una milésima de milímetro. Mide cuánto se trasladan y giran en coordenadas mundiales las botas en contacto durante dos cuadros consecutivos, también al arrancar y detenerse. La cifra de deslizamiento del visor es el máximo entre ambos pies. El giro incluye el vuelo. El desfase de tobillo es la distancia entre el extremo de la pierna y el pivote de la bota a 87 mm de la suela.

Elvira ahora completa el gesto de una pierna antes de soltar la otra durante la marcha. Cada transición parte de la posición mundial anterior. La bota en vuelo evita a la apoyada cuando el cuerpo gira. Se calcula el apoyo en la arista de los triángulos y se resuelve la rodilla hasta el pivote de la bota inclinada. La cintura baja al pasar por una pendiente transversal. En los intervalos largos entre imágenes se calculan poses intermedias sobre el mismo suelo, conservando al final la posición exacta del motor.

## Recorridos y resultados

[tramos.mjs](tramos.mjs) parte del eje de 92,83 m de El Salvador. La pendiente se estima sobre un metro de planta, de 0,50 m antes a 0,50 m después de cada sección. Con secciones cada 5 cm, el máximo del perfil interpolado alcanza el 69,33 % en el metro 89,70 y el máximo de los diez primeros metros llega al 48,04 % en el 3,60. Esta estimación depende de la interpolación del LiDAR y del eje de OpenStreetMap. Los escalones reales requieren medición de campo.

En cada modo de mando, andar y correr, se simularon siete pruebas a 60 Hz. La ida y vuelta completas, dos recorridos con varios giros y paradas y una inversión de teclas pasaron por el controlador del juego. En las zonas con más de un 40 % de pendiente, el controlador mantuvo los límites de 1,15 m/s al subir y 1,36 m/s al bajar, incluso al pedir carrera. Dos recorridos adicionales sobre el eje, sin colisiones ni el límite de la escalera, ensayaron la marcha a 1,65 m/s y la carrera a 4,20 m/s en ambos sentidos.

El primer cuadro de los ensayos colocados exactamente en los metros 0 y 0,56 incluye una corrección de penetración del controlador, equivalente a 8,11 y 4,15 m/s respectivamente. Las correcciones quedan registradas en el máximo de velocidad y suceden antes de dar la orden de marcha. La prueba mantiene este caso para detectar posibles arranques bruscos. Al terminar el descenso, faltan 0,109 m a lo largo del eje y 0,228 m en planta por el desplazamiento lateral junto al Teatro.

Se compararon [57 852 poses anteriores](control.json) con [57 852 poses revisadas](resultado.json). Son 14 recorridos por tres frecuencias de dibujo simuladas. El [informe de comprobaciones](pruebas.json) incluye los identificadores SHA-256 de ambas fuentes y el desglose de tiempos. [Control](Control/) conserva los registros anteriores de las pruebas generales, que corresponden a otra revisión del terreno. Para aislar los cambios de animación, las dos series de esta tabla usan el mismo terreno.

| Medida | Antes | Revisión |
|---|---:|---:|
| Deslizamiento máximo con motor a 60 Hz | 222,6 mm | < 0,01 mm |
| Giro máximo en contacto, todas las pruebas | 43,8° | < 0,01° |
| Traslación máxima al aterrizar, motor a 60 Hz | 202,8 mm | 53,2 mm |
| Giro máximo por cuadro incluido el vuelo, motor a 60 Hz | 43,8° | 9,8° |
| Giro máximo por cuadro en carrera libre a 60 Hz | 25,3° | 8,4° |
| Desfase máximo de tobillo, todas las pruebas | 76,8 mm | < 0,01 mm |
| Poses con las dos suelas elevadas más de 1 mm por debajo de 1,70 m/s | 590 | 0 |
| Poses con un vértice de bota más de 0,5 mm dentro de la otra bota | 158 | 0 |
| Separación máxima del extremo elevado de una suela apoyada | 45,7 mm | 38,8 mm |

El [control específico del desembarco](aristas.json) cubre las 71 celdas trianguladas por separado en la parte alta, 74 del recorte contiguo al pretil y 64 del [perfil lateral](../../../Arte/Subida/Planeamiento/Perfil_2.json). Se lanzaron 8 724 rayos verticales contra las caras del recorte de Three.js. La diferencia máxima respecto a la consulta de altura fue inferior a 0,001 mm. Se contrastaron además 986 880 puntos interiores y del perímetro de las suelas, de los que 974 395 pertenecían a la pieza local. Ninguna penetración superó 0,01 mm. El [control anterior al perfil](Control/AntesDelPerfil/) conserva las mediciones previas. Antes de comprobar las aristas de esta pieza, el máximo en los testigos de las 42 pruebas era de 0,57 mm.

Para verificar el contacto se midieron vértices, puntos intermedios del contorno, testigos interiores y el punto de contacto sobre una arista cuando procedía. [recoger.mjs](recoger.mjs) contrasta también los vértices de cada bota con los planos laterales de los anillos de la otra. Una intersección sin vértices interiores puede pasar inadvertida. La suela es rígida y puede apoyar sobre el borde de una cara dejando una punta en el aire. El ajuste entre la caña y el zapato, el roce de la saya y las expresiones siguen siendo provisionales. En la carrera libre a 4,20 m/s pueden asomar por la tela fragmentos de la pierna al levantar la rodilla.

La revisión conserva el apoyo durante el frenado y permite que la otra pierna termine el paso. La amplitud máxima del movimiento del pie durante la frenada a 60 Hz pasó de 39,8 a 46,9 mm entre cuadros. En carrera libre, la variación máxima de altura de la cintura pasó de 71,3 a 70,5 mm. Al bajar la frecuencia de dibujo a 15 Hz, el desplazamiento del pie entre muestras puede alcanzar 413,0 mm con el motor y 818,8 mm en carrera sintética. La animación todavía puede verse entrecortada a baja frecuencia.

## La franja lateral de la Subida

[La prueba lateral](lateral.json) repite en tercera persona los 50 trayectos de [la verificación del perfil](../../../Arte/Subida/Planeamiento/Prueba_nativa.json) que solicitan avance manual desde fuera de la franja. Se emplean las entradas de teclado, la cámara, la velocidad admitida y la actualización de pisadas del juego. Se registran las botas en el intervalo del eje entre 77,50 y 87,85 m, incluso si la vista cambia a primera persona al acercarse a una pared. Las distancias siguen el eje recto de [la medición local](../../../Arte/Subida/medicion_desembarco.json).

| Recorrido | Pasadas | Cuadros a 60 Hz | Avisos de pisada |
|---|---:|---:|---:|
| A pie | 8 | 3 012 | 145 |
| Carrera solicitada | 32 | 9 541 | 509 |
| Cruce transversal | 10 | 1 020 | 40 |

En los 13 573 cuadros coincidió la duración de cada pasada con la registrada por el ensayo del perfil. En 12 615 pares de apoyo consecutivos ninguna bota se deslizó más de 0,01 mm. Por debajo de 1,70 m/s no hubo cuadros con ambas suelas en el aire. El mayor desplazamiento entre cuadros, contando las fases de vuelo, fue de 166,4 mm. Las 694 señales de paso coincidieron con el retorno de la bota al apoyo tras elevarse al menos 12 mm. Se comprueba el aviso enviado al sistema de sonido. El tiempo de llegada al altavoz depende del dispositivo.

## Comprobación en la partida

El [álbum del recorrido](Partida/Ver.html) conserva las vistas de la cámara jugable, los extremos del encuadre y los dos indicios en el suelo. El vídeo y el comparador se grabaron antes de añadir la pieza del pretil al borde del recorte. Al ampliar la malla, se conservaron las caras que cruzan el límite del visor. Las dos series de 57 852 poses y los rayos desde los encuadres dieron de nuevo los mismos resultados.

El [control de encuadre](encuadre.json) usa la óptica de 56° en vertical y una ventana de 1 280 × 720. Proyecta el contorno de ambas suelas y todos los vértices de la cabeza y el tocado. En la [prueba inicial](Control/Encuadre/) el pie trasero se perdía al invertir el sentido en la cresta o al franquear la puerta. En el giro, la cámara ahora baja la mirada hasta 3,27° más cuando aumenta la pendiente del terreno. En la puerta se ajustan el rumbo, la posición lateral y el brazo de la cámara antes de entrar en el vano.

| Recorrido | Cuadros | Contornos con recorte inicial | Máximo recorte inicial | Margen inferior revisado | Margen superior revisado |
|---|---:|---:|---:|---:|---:|
| [Inversión con W y S](Partida/teclas.json) | 565 | 15 | 36,19 px | [14,00 px](Partida/encuadre_giro.jpg) | 285,59 px |
| [Trigo a Azogue](Partida/ruta.json) | 6 447 | 37 | 95,40 px | [23,02 px](Partida/margen_ruta.jpg) | 265,09 px |
| [Subida y regreso](Partida/subida.json) | 8 933 | 0 | 0 px | [18,84 px](Partida/margen_subida.jpg) | 269,13 px |

Los márgenes se miden desde el borde del lienzo. Para comparar la misma posición en la puerta, abre el cuadro 5816 [antes](Control/Encuadre/encuadre_ruta.jpg) y [después](Partida/encuadre_ruta.jpg). La altura mínima revisada aparece en el cuadro 5876. En la Subida, el mínimo de la marcha automática aparece en el cuadro 32. El extremo de la inversión sobre la cresta sigue en el cuadro 451. Los controles de proyección verifican que los puntos quepan en pantalla. El terreno, la otra pierna, la ropa o los rótulos aún pueden ocultarlos.

El botón **Ver antes** compara el mismo cuadro en dos compilaciones del juego. En ambas se verificó la misma posición de Elvira. Las capturas anteriores proceden del HTML con huella SHA-256 que comienza por `f379ce9cf217`. Las 29 actuales proceden de `cebca365fc7f`, que incorpora también cambios de luz y de materiales del entorno. El [control del álbum](Partida/album.json) comprueba las dos comparaciones, las marcas de apoyo y la carga de las 29 fotos en Chromium, con ventanas de 1 366 × 884 y 390 × 844. Para abrir el álbum sin conexión, conserva junto a él las imágenes y la carpeta de control.

### Comprobación contra los triángulos de la partida

[calle.py](calle.py) abre el juego con `?qa=1` en Chromium. Una secuencia de pulsaciones y pausas con **W** y **S** comienza en el metro 88,41 del eje. [reproducir.js](../../reproducir.js) controla los otros dos recorridos, incluida la toma del ramal y su liberación. [calle.js](calle.js) avanza el motor, la cámara y las matrices a 60 Hz. Solo los cuadros elegidos se envían a WebGL, de modo que esta repetición no mide la fluidez. Los tres mínimos de margen inferior coincidieron con el cálculo independiente en Node.js, en el mismo cuadro y con menos de 0,001 píxeles de diferencia.

Se registraron 714 comienzos de apoyo contando los pies inicialmente plantados, 16 830 observaciones de bota apoyada y 16 116 pares de cuadros consecutivos en contacto. La deriva entre dos poses consecutivas en contacto quedó por debajo de 0,01 mm. Se contrastaron 495 766 puntos del contorno y del interior de las suelas con los triángulos de relieve del juego. De ellos, 339 364 caían además sobre las piezas de pavimento. Para el contacto con el pavimento se usa el punto más bajo de cada suela con todos sus testigos sobre dicho material. En la ruta quedaron otras 47 observaciones parciales en el borde del pavimento.

| Prueba | Suelas con todos los puntos sobre pavimento | Mayor diferencia de cota en el contacto | Máxima diferencia entre relieve y pavimento |
|---|---:|---:|---:|
| Invertir el sentido | 646 | [0,00351 mm en el giro](Partida/desnivel_giro.jpg) | 0,00351 mm |
| Trigo a Azogue | 1 455 | [0,00393 mm en el paso](Partida/desnivel_ruta.jpg) | [0,00573 mm al llegar al Azogue](Partida/desnivel_azogue.jpg) |
| Subida y regreso | 9 404 | [0,00518 mm en el repecho](Partida/desnivel_subida.jpg) | [0,00660 mm al arrancar](Partida/desnivel_arranque.jpg) |

El cuadro 4116 de la Subida registra el máximo error de contacto con el pavimento. El 190 registra la mayor diferencia entre las dos superficies. Los valores miden la coincidencia entre mallas y postura en la simulación. La incertidumbre del levantamiento real es mucho mayor.

### Los indicios de Los dos sacos

Las [mediciones de las pistas](pistas.json) usan posiciones de ficción expresadas en EPSG 25830. Hay un lote principal de trigo, 24 que deja la mula y una pieza de barro. En la primera versión, 482 de 483 volúmenes de prueba quedaban a más de 0,01 mm del suelo. La separación máxima alcanzaba 11,14 mm. El grupo giraba siguiendo la pendiente media, sin ajustar la altura de cada pieza. Además, se representaban cuatro pisadas en un lugar donde la misión describe dos raspaduras y la pasada de una rueda.

La revisión apoya por separado cada vértice sobre la superficie de la partida. Se comprobaron 3 378 piezas conexas y 349 361 puntos. Se probaron los vértices usados, los nodos de terreno interiores a cada cara, los cruces con las aristas de la rejilla y 21 posiciones baricéntricas por triángulo. El contacto más bajo de cada pieza quedó a menos de 0,001 mm del terreno digital. Las siluetas del material recortan algunos fragmentos al dibujar, por lo que este ensayo comprueba la geometría previa al sombreado.

En el [cuadro 56 de la partida](Partida/ruta.json) se volvieron a comprobar los 18 377 vértices de las 26 pistas desplegadas. Los 752 vértices del barro estaban en la zona pavimentada. La diferencia entre el punto más bajo de la mancha y el pavimento fue de 0,00044 mm. Desde la cámara de seguimiento el trigo se aprecia como una línea discontinua tenue. El surco de cada semilla y el cáñamo se distinguen al acercarse con la [cámara de inspección](Partida/pistas.json).

| Pista | Vista de seguimiento inclinada | Primera persona | Cámara de inspección |
|---|---|---|---|
| Trigo y cáñamo | [Calle](Partida/grano_calle.jpg) | [Lectura](Partida/grano_vista.jpg) | [Detalle](Partida/grano_detalle.jpg) |
| Dos raspones y una rodada | [Calle](Partida/huellas_calle.jpg) | [Lectura](Partida/huellas_vista.jpg) | [Detalle](Partida/huellas_detalle.jpg) |

En cada lote hay doce granos modelados con volumen, 120 siluetas pequeñas de dos triángulos y tres hebras. La imagen de detalle permite distinguir el surco del grano. Las dimensiones son una decisión visual de la ficción. El número de semillas y su reparto no reconstruyen el contenido de un saco histórico. Las dos raspaduras comparten una sola malla con la marca de la rueda. Las 26 pistas reúnen 15 696 triángulos, 998 más que las anteriores. El contorno de las semillas pequeñas y el desgaste del barro dependen de un material de Three.js. Los GLB conservan el perfil básico y el color por vértice. Al colocar estas piezas en un motor se añade a cada cota de suelo la altura local de su vértice sin inclinar el conjunto.

La [prueba de coste](costePistas.json) concentra la colocación de las 26 pistas en una llamada por lote. Tras dos pasadas de calentamiento se ensayaron 40 primeras colocaciones y 800 repeticiones sin movimiento. La mediana de la primera colocación conjunta pasó de 0,074 a 6,168 ms. El percentil 95 fue de 42,07 ms, el 99 y el máximo de 53,41 ms. El 10 % superó 16,67 ms en esta prueba. Al conservar las posiciones se evita recalcular las mallas. En reposo la mediana fue de 0,004 ms, el percentil 95 de 0,030 ms, el 99 de 0,076 ms y el máximo de 0,427 ms. La llegada normal de la mula despliega el rastro por tramos. Cargar una partida avanzada puede reunir todas las pistas en un solo dibujo.

## Coste y regresiones

Se midió en Node.js la llamada de pose con la consulta de suelo y la actualización de matrices. Cada versión se ensambló del mismo modo. Tras una tanda de calentamiento se hicieron cinco repeticiones del retroceso y los giros altos, alternando el orden de las dos versiones. Estos tiempos incluyen la carga concurrente del equipo de pruebas. El coste gráfico se mide por separado. El máximo y la proporción de llamadas por encima de 16,67 ms corresponden a la revisión. El umbral es el presupuesto de un cuadro completo a 60 Hz.

| Dibujos simulados por segundo | Muestras por versión | Mediana anterior | Mediana actual | P95 actual | P99 actual | Máximo | Más de 16,67 ms |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 60 | 9 345 | 0,027 ms | 0,044 ms | 0,156 ms | 12,176 ms | 72,70 ms | 0,631 % |
| 30 | 4 675 | 0,034 ms | 0,067 ms | 0,216 ms | 8,240 ms | 86,67 ms | 0,428 % |
| 15 | 2 340 | 0,025 ms | 0,160 ms | 0,623 ms | 8,525 ms | 40,69 ms | 0,598 % |

Se conservan la [primera medición concurrente](Control/medicionConcurrente.json) y la [medición anterior al ajuste del ramal](Control/medicionPreviaAlRamal.json). La actualización de las partidas 05 y 06 cambió la posición de la mula en unos 0,7 y 17,8 mm, respectivamente. Los [registros anteriores del traslado](Control/Porte/) corresponden a las posiciones previas. En las [16 escenas actuales](porteActual.json) las dos ejecuciones con las mismas partidas conservaron los valores geométricos. Se comprobó que repetir la misma pose durante una pausa mantenía las matrices de apoyo y que los archivos GLB y ciclos planos seguían reproduciéndose. Este ajuste dinámico al terreno corresponde a Elvira en Three.js.

## Repetir las pruebas

Desde la raíz de Sepulveda, con las dependencias de PrototipoWeb instaladas, Node.js 24 y Chromium con Playwright disponibles, ejecuta las órdenes siguientes. Para grabar el vídeo se requieren también FFmpeg y ffprobe. La reconstrucción parte del motor y el terreno presentes en el proyecto. El control de animación usa [figurasPrevias.js.txt](figurasPrevias.js.txt).

```sh
ANTES=1 node Pruebas/Figuras/Apoyo/recoger.mjs
node Pruebas/Figuras/Apoyo/recoger.mjs
node Pruebas/Figuras/porte.mjs
SALIDA=Pruebas/Figuras/Apoyo/porteActual.json node Pruebas/Figuras/porte.mjs
node Pruebas/Figuras/Apoyo/verificar.mjs
node Pruebas/Figuras/Oficio/conservar.mjs
node Pruebas/Figuras/verificar_ciclos.mjs
node Pruebas/Figuras/Apoyo/aristas.mjs
node Pruebas/Figuras/Apoyo/lateral.mjs
node Pruebas/Figuras/Apoyo/camara.mjs
node Pruebas/Figuras/Apoyo/encuadre.mjs
node Pruebas/Figuras/Apoyo/pistas.mjs
node Pruebas/Figuras/Apoyo/costePistas.mjs
MESA=1 python Pruebas/Figuras/Apoyo/calle.py
MESA=1 python Pruebas/Figuras/Apoyo/pistas.py
python Pruebas/Figuras/Apoyo/album.py
python Pruebas/Figuras/Apoyo/revisarAlbum.py
node Pruebas/Figuras/Apoyo/montar.mjs
MESA=1 python Pruebas/Figuras/Apoyo/capturas.py
MESA=1 python Pruebas/Figuras/Apoyo/video.py
```

Las pruebas de la partida buscan `PrototipoWeb/Jugar.html` o su copia en `Jugar/Sepulveda.zip`. La variable `JUEGO` permite indicar otro HTML compilado. Los registros de la carpeta [Partida](Partida/) identifican el HTML utilizado por su huella SHA-256.

Para conservar una traza completa por cuadro se puede ejecutar `DIV=1 TRAZA=/tmp/retroceso.json node Pruebas/Figuras/Apoyo/recoger.mjs retroceso_andar`. En el visor, `window.prueba("retroceso",132)` recupera una de las seis secuencias y `window.avanzar(133)` avanza hasta el cuadro indicado. Las capturas son de la simulación, con la cámara y las marcas de inspección.

El visor incluye Three.js bajo licencia MIT. Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Obra derivada de MDT05 © Instituto Geográfico Nacional, CC BY 4.0. Ejes derivados de © OpenStreetMap contributors bajo ODbL 1.0. Véanse las [fuentes y licencias](../../../Docs/Fuentes.md).
