# Los dos sacos · Elección, guardado y consecuencias

Las pruebas abren una copia local del HTML de juego en Chromium. Cada sesión arranca con un perfil nuevo. El navegador sirve únicamente ese documento a través del adaptador de `Pruebas/browser.py`. El juego importa una partida desde **H → Importar JSON**. Conviene conservar el HTML, los dos JSON de partida y las fuentes de la prueba de cada versión juntos. Una versión anterior del juego puede rechazar un plano más reciente.

## Qué se juega

| Recorrido | Antes de decidir | Acciones y consecuencias verificadas |
| --- | --- | --- |
| Silencio | Cuenta de Inés, prueba del corral, testimonio de Sancha, confesión y oferta de Sol en el diario | Inés ofrece cinco hogazas y hay tres clientes. Elvira abre Descanso, elige callar y amanece en el mismo lugar. Quedan tres panes para siete personas. Se cancela el adelanto y Martín sigue siendo una salida. |
| Queja pública | El mismo archivo de partida que en silencio | Elvira acude a Lope y hace pública la deuda. Sancha pierde un cliente y Martín el porte. El día siguiente hay catorce panes y una persona. Inés paga el adelanto al aceptar el encargo. |
| Pacto | Confesión de Martín, dos sacos en el corral, sin firma ni testimonio de Sancha | Elvira firma con Sol, toma el ramal y realiza dos viajes al corral. El primer saco queda en el horno al guardar. Tras recuperar la copia, entrega el segundo. En el puesto quedan doce panes y dos clientes. Confirma el trabajo con Sol. Se conserva una deuda de un viaje. |

En **silencio**, la marcha guiada previa devuelve a Elvira al Trigo. Desde la primera imagen se utilizan W, S, las flechas, la rueda, E, J, H, T, Escape y los botones de los paneles. La variante con Beltrán usa además el arrastre del ratón y V. En **pacto** y **queja** el controlador de marcha del juego sigue el eje del recorrido y pequeñas aproximaciones a los personajes a 1,65 m/s como máximo, condicionado por las colisiones, la mula y el peso. Las interacciones pasan por el teclado y los botones. Los registros separan los movimientos asistidos de las pulsaciones.

Los ensayos de control usan la opción de pruebas del propio HTML. Se reproducen pasos de simulación de 1/60 s. El modo de pruebas desactiva el autoguardado periódico y la carga automática inicial. Al recargar la página se comprueba lo escrito por el juego al salir y se invoca su función de reanudación con la copia automática. También se comprueban los guardados de las acciones y la copia manual. La filmación conserva la partida en pantalla al guardar, dar unos pasos y elegir **H → Recuperar copia manual**. Las recargas completas de la página se ensayan por separado para conservar una sola mezcla de sonido durante el vídeo.

## Ejecutar los controles

Usar Python 3.11 o posterior, Playwright para Python, Chromium, NumPy y Pillow. Para el vídeo se necesita FFmpeg con libx264, AAC, ebur128 y ffprobe. Los comandos siguientes se ejecutan desde `Pruebas/Mision/Decision`. Sustituir las dos rutas de ejemplo por las de la copia probada y una carpeta de trabajo. En Linux se usa una CPU lógica y Mesa por defecto. `CHROMIUM` permite indicar otra ruta de Chromium.

```sh
JUEGO=/ruta/a/Jugar.html
SALIDA=/ruta/a/pruebas
python -B control.py "$JUEGO" silencio "$SALIDA/Trigo" --reiniciar --fuera --fotos 02_Puesto 04_Las_tres_vias 06_Antes_de_elegir 07_Amanece 08_Menos_pan 09_Memoria_recuperar 11_Aun_hay_salida Fuera_del_Trigo
python -B queja.py "$JUEGO" "$SALIDA/Queja" --reiniciar --fotos 04_Ante_Lope 05_Restitucion 06_Un_cliente_menos 07_Fuera 08_En_el_Trigo 09_Propuesta
python -B maniobras.py "$JUEGO" pacto "$SALIDA/Pacto" --maniobras "$SALIDA/Maniobras30" --sin-msaa --reiniciar --fuera --fotos 01_Antes 02_Oferta 03_Deuda 05_Ramal \
  Viaje_1_cargar_inicio Viaje_1_cargar_mitad Viaje_1_cargar_fin Viaje_1_entregar_oferta Viaje_1_entregar_inicio Viaje_1_entregar_mitad Viaje_1_entregar_fin 07_Primera_entrega_recuperar 08_Tras_recuperar \
  Viaje_2_cargar_inicio Viaje_2_cargar_mitad Viaje_2_cargar_fin Viaje_2_entregar_oferta Viaje_2_entregar_inicio Viaje_2_entregar_mitad Viaje_2_entregar_fin 09_Alba 10_Ines 11_En_la_plaza 12_Junto_a_Sol 13_Turno 14_Confirmado 15_El_viaje_que_queda 16_Fin
python -B tension.py "$JUEGO" pacto "$SALIDA/Tension" --sin-msaa --hz-geometria 10 --entorno --siluetas --maniobras "$SALIDA/Maniobras60"
python -B oclusiones.py "$SALIDA/Tension/Recorrido.json" --salida "$SALIDA/Oclusiones.json"
python -B comparar.py "$SALIDA/Trigo" "$SALIDA/Queja" "$SALIDA/Pacto" "$SALIDA/Tension" --diario --fotos --salida "$SALIDA/Contraste.json"
```

El punto de partida predeterminado de silencio y queja es `../Llegada/Estados/libre_15.json`. El pacto parte de `../Partidas/02_Antes_del_pacto.json`. Para fijarlos en otra carpeta, pasar `--partida RUTA` tanto al control como a la grabación. `--fuera` añade una visita a Barbacana tras el final para comprobar el diario lejos del puesto. La comparación revisa el diario del pacto al llegar a Sol y el de la queja junto al Azogue. `--diario` exige que la indicación cambie según el lugar.

`tension.py` repite ambas cargas y ambas entregas. En cada una comprueba la cancelación al inicio, al tomar el saco, a mitad del camino, al depositarlo y en el último paso antes de confirmar el traslado. También intenta caminar, llamar a la mula y abrir menús en esos instantes. Durante la última entrega se recarga la página tras apoyar el saco, antes de dar por terminada la acción. El registro guarda las huellas antes y después, la ubicación de cada saco y el número de representaciones visibles del saco en movimiento.

Tras cada serie de cancelaciones se deja terminar el porte. En seis puntos se cuentan las figuras activas de la escena, incluidas las que quedan fuera de cámara. Al terminar el primer reparto debe verse el saco 1 en el puesto y seguir allí al recuperar la copia. Tras la segunda entrega los dos sacos constan en el horno, se despeja el tablero y aparecen doce hogazas. El registro exige que desaparezcan la actriz y el saco temporales de cada animación.

El tiempo disponible para cancelar se expresa en segundos de simulación. Para Esc se mide además el tiempo real entre la captura y la propagación del evento de teclado en Chromium. Se comprueba que al entrar en el controlador había un porte y al salir ya se había cancelado. El informe separa este dato del tiempo empleado en enviar la tecla desde Playwright y del necesario para reiniciar la página. El tiempo de respuesta hasta el siguiente fotograma visible queda fuera de esta medición.

### Comprobar la gente de la fila

En las versiones que permiten conversar con la fila se puede escuchar a Beltrán antes de decidir y volver a preguntarle después del amanecer. El mismo ensayo escucha a las otras seis personas, intenta repetir la anotación, recupera la copia y vuelve al lugar con el puesto cerrado.

```sh
python -B fila.py "$JUEGO" "$SALIDA/Fila" --fotos 02_Antes 04_Despues 10_Ruy 11_Escuchados 13_Ocho_recuerdos
python -B control.py "$JUEGO" silencio "$SALIDA/Beltran" --beltran --reiniciar --copias --fotos 01_Regreso 02_Puesto 03_Ines 04_Las_tres_vias 06_Antes_de_elegir 07_Amanece 07_Escuchar 08_Menos_pan 08_Junto_al_cantero 08_Pregunta 08_Beltran 09_Memoria_alejarse 09_Memoria_recuperar 10_Oido 11_Aun_hay_salida 12_Fin
python -B comparar.py "$SALIDA/Beltran" --fotos --diario --encuadres
python -B volver.py "$JUEGO" "$SALIDA/Beltran/Recorrido.json" "$SALIDA/Copias"
```

La variante `--beltran` permite filmar la réplica del cantero en una sola partida de silencio, incluida su recuperación en el diario después de guardar. El grabador identifica la variante al leer el plan. Elvira se acerca a Inés y usa la rueda y el arrastre para mirar al puesto desde dos distancias. Repite el encuadre tras el amanecer. Avanza hacia el mostrador y pulsa V para hablar con Beltrán a la altura de los ojos. Pulsa V de nuevo para retomar la vista en tercera persona antes de guardar.

La toma de silencio de la compilación AU se grabó antes de acercar la cámara a Inés y Sol en el pacto. Se conserva el guion anterior para reproducirla. En una segunda copia del proyecto, desde la carpeta de esta prueba, ejecutar `patch --batch --fuzz=0 -p1 < Resultados/Silencio/Fuentes_AU.patch`. Utilizar en esa copia el HTML de AU con el comando de Beltrán, el plan y la grabación. La prueba de pacto utiliza las fuentes actuales.

La opción `--encuadres` comprueba en estas capturas que la proyección de la cabeza del interlocutor queda a la izquierda del panel y dentro de la pantalla. Se usan todos los vértices de «Cabeza y tocado». También se verifican las siete cabezas en la vista amplia a la mañana siguiente. Se admite una diferencia de cámara de hasta 2 cm y 0,005 rad entre las vistas repetidas. Estas medidas de proyección se complementan con una inspección visual de los solapes entre figuras.

Con `--copias`, la prueba escribe cuatro estados del juego en el mismo formato de **H → Exportar JSON**. `volver.py` abre otro perfil de Chromium. Importa y vuelve a exportar cada estado desde H, verifica los bytes, repite la decisión, examina el puesto, pregunta al cantero y contrasta su respuesta con la recuperada en el diario. Tras comprobar la carga final, agrupa las partidas con instrucciones y huellas en `El_trigo_y_el_pan.zip`. La cámara a la altura de los ojos depende de los ajustes del jugador, por lo que la tercera partida requiere V para obtener la misma vista.

Para comprobar otro HTML se puede añadir `--compatibilidad` al comando de `volver.py`. En este recorrido se exige que el único dato que pueda cambiar sea la versión del plano. Cada archivo se exporta con H en el HTML nuevo, se vuelve a importar y se exporta una segunda vez. Se comparan los bytes de ambas exportaciones, las figuras activas del puesto, la conversación y su anotación en el diario. Se conservan las huellas de ambas versiones del juego y de cada partida.

### Reproducir el movimiento de cada saco

```sh
python -B maniobras.py "$JUEGO" pacto "$SALIDA/ControlManiobras" --maniobras "$SALIDA/Maniobras" --reiniciar
python -B gesto.py "$JUEGO" "$SALIDA/Maniobras/descargarS2.json" "$SALIDA/Gesto" --hz-geometria 30 --entorno --siluetas --instantes 3.6 3.8
```

Los archivos `cargarS1.json`, `descargarS1.json`, `cargarS2.json` y `descargarS2.json` son partidas del juego justo antes de pulsar E. Las fichas separadas `*_Postura.json` guardan la hora, las posiciones y las transformaciones de cámara y figuras. Solo los cuatro archivos de partida se importan en el juego.

`tension.py` acepta también `--maniobras RUTA` y `--hz-geometria 10`. El muestreo geométrico predeterminado es de 5 Hz. Se comprueban los triángulos de Elvira y del saco contra los de las personas visibles de la fila. La prueba detecta cruces de superficies en las posturas examinadas. Puede pasar por alto contactos breves entre muestras, superficies coincidentes o un volumen contenido por completo en otro. Los cinco rayos al saco distinguen la oclusión por la propia Elvira de la causada por la mula y otras figuras cercanas. La distancia de las palmas se mide hasta sus objetivos de animación. Para valorar el contacto visual con la tela hay que revisar también las imágenes.

En cada cancelación se controla además la vuelta del primer cliente a su sitio con una tolerancia de 1 mm en planta. La opción `--entorno` de `tension.py` y `gesto.py` añade el carro, el puesto, Inés y la mula a las comprobaciones y mide la oclusión de la cabeza por otros objetos. Un apoyo de la carga sobre el tablero y un cruce de cuerpos pueden dar ambos un contacto geométrico. El informe separa las piezas y los intervalos observados. La marca `apta` indica que el ensayo del estado de la misión llegó al final. Las interferencias se valoran aparte.

### Ver cuánto se distingue del gesto

La opción `--siluetas` mide qué superficie proyectada de cada pieza queda visible desde la cámara del porte. El informe contrasta esta lectura con los cinco rayos al saco. Pueden verse los bordes de la tela aunque los cinco segmentos al centro y a los costados tropiecen antes con otra figura.

Se proyectan los triángulos de las figuras y los objetos de la misión sobre el centro de cada píxel, con las matrices del instante medido. Se conserva la superficie que ocuparía cada pieza aislada dentro de la pantalla y se cuenta qué parte se ve después de ocultar los fragmentos más lejanos. Para la mano se usa la piel de los dedos y la palma. La cara comprende piel, ojos y labios. El pelo y el tocado se cuentan al medir la cabeza. Un párpado cerrado sigue cubriendo el ojo. La proporción de superficie no sustituye a la inspección de la mirada y del gesto.

El cálculo excluye los rótulos, los edificios, el terreno, las sombras, los cambios de color del material y el antialiasing. Los intervalos muestran los instantes extremos de las muestras que cumplen cada condición. Los recortes indican que hay vértices fuera del encuadre. Una mano al otro lado del saco puede quedar completamente tapada durante un agarre correcto.

En nueve hitos del pacto `tension.py --siluetas` mide aparte las caras de Inés y Sol. Se cuenta cuántos píxeles de la cabeza, los rasgos y los ojos siguen despejados al superponer los rectángulos del panel y los avisos. Un margen positivo indica cuántos píxeles quedan entre el extremo derecho de la cabeza y el borde izquierdo del diálogo. Se aplica el criterio a la resolución ensayada.

Para comprobar el cálculo con rayos de Three.js en cuatro poses, instalar las dependencias de `PrototipoWeb` y ejecutar lo siguiente desde la misma carpeta de la prueba.

```sh
MANIOBRAS="$SALIDA/Maniobras60" node validarSiluetas.mjs > "$SALIDA/Rayos_de_control.json"
MANIOBRAS="$SALIDA/Maniobras60" node apoyos.mjs > "$SALIDA/Apoyos.json"
MANIOBRAS="$SALIDA/Maniobras30" node verCascos.mjs > "$SALIDA/Cascos.json"
MANIOBRAS="$SALIDA/Maniobras60" node barrido.mjs --hz 60 > "$SALIDA/Normal.json"
MANIOBRAS="$SALIDA/Maniobras60" node barrido.mjs --suave --hz 60 > "$SALIDA/Suave.json"
python -B oclusiones.py "$SALIDA/Normal.json" --salida "$SALIDA/Informe_normal.json"
python -B oclusiones.py "$SALIDA/Suave.json" --salida "$SALIDA/Informe_suave.json"
node concordancia.mjs "$SALIDA/Tension/Recorrido.json" "$SALIDA/Normal.json" "$SALIDA/Maniobras60" > "$SALIDA/Concordancia.json"
```

Este contraste se hace sobre las fuentes locales de la escena de prueba en Node. Los puntos de control incluyen manos, ojos, oclusiones y fondo. Se comprueba tanto la pieza más próxima a la cámara como las piezas proyectadas detrás. El informe identifica las fuentes, las partidas y el número de puntos de control.

`barrido.mjs` usa la misma mesa de ensayo para recorrer las cuatro maniobras con la cámara normal o la de movimiento reducido. La mesa omite algunos personajes secundarios y la arquitectura. Los registros del navegador conservan el hash del HTML y deben revisarse por separado.

`apoyos.mjs` reúne, en las mismas posturas, los recuentos de píxeles de los dos agarres, el saco y la cabeza, los posibles cruces con el entorno y la precisión de las palmas. Examina la flexión junto al carro, el agarre, la salida, la llegada y trece pasos centrados en el apoyo. Comprueba también que, al interrumpir el movimiento, desaparezcan las figuras temporales.

`verCascos.mjs` reproduce la velocidad de la mula registrada antes de pulsar E, aunque Elvira ya esté quieta. En cada muestra se dibuja primero la sombra de esa marcha, luego se ejecuta la pose de traslado y se comparan las cuatro marcas del sombreador con los apoyos dibujados. Así se comprueba la transición desde el último paso incluso si el juego omite imágenes intermedias. `tension.py --entorno` y `gesto.py --entorno` repiten la medida en el propio navegador. Se controla la posición de las marcas en planta. La lectura de los píxeles de sombra y su contraste sobre el pavimento requieren revisar las capturas.

`concordancia.mjs` exige los mismos cuatro estados de partida, la misma resolución y el mismo código de proyección en Chromium y Node. Alinea cada medida del navegador con el paso correspondiente de la mesa a 60 Hz. Informa del error medio y máximo en píxeles para los recuentos de superficie aislada y visible. Las mediciones de área no describen por sí solas la posición de cada píxel.

El ensayo de interrupciones envía entradas hasta cada paso de 1/60 s. Una grabación a 30 imágenes/s permite enviarlas cada dos pasos. Es posible que Elvira o la mula lleguen con una pequeña diferencia de posición. Cada comparación debe usar las partidas del recorrido que se pretende evaluar.

## Capturar y verificar

El control debe haber terminado con `apta` y dos recargas. Se comparan las huellas de la partida, el HTML y los guiones. El piloto extrae una sola ventana continua en torno a la elección. La opción de audio reproduce el recorrido completo sin escribir imágenes. El comando por grupos procesa toda la partida y escribe un único MP4.

```sh
python -B capitulos.py "$JUEGO" "$SALIDA/Piloto" --plan "$SALIDA/Trigo/Recorrido.json" --piloto 4 --grupo 60
python -B filmar.py "$JUEGO" pacto "$SALIDA/Mezcla" --plan "$SALIDA/Pacto/Recorrido.json" --solo-audio --sin-msaa
python -B sincronia.py --ensayo "$SALIDA/Mezcla"
python -B capitulos.py "$JUEGO" "$SALIDA/Breve" --plan "$SALIDA/Beltran/Recorrido.json" --grupo 1320
python -B capitulos.py "$JUEGO" "$SALIDA/Descarga" --plan "$SALIDA/Pacto/Recorrido.json" --tramo descarga --grupo 1800
python -B capitulos.py "$JUEGO" "$SALIDA/Larga" --plan "$SALIDA/Pacto/Recorrido.json" --grupo 3600
python -B comprobar.py "$SALIDA/Breve/El_silencio.mp4" "$SALIDA/Larga/El_pacto.mp4"
python -B continuidad.py "$SALIDA/Breve/El_silencio.mp4" --salida "$SALIDA/Breve/Continuidad.json"
python -B continuidad.py "$SALIDA/Larga/El_pacto.mp4" --salida "$SALIDA/Larga/Continuidad.json"
python -B sincronia.py "$SALIDA/Breve/El_silencio.mp4"
python -B sincronia.py "$SALIDA/Larga/El_pacto.mp4"
python -B fotogramas.py "$SALIDA/Beltran/Recorrido.json" "$SALIDA/Breve/El_silencio.mp4" --salida "$SALIDA/Breve/Hitos.json"
```

La opción `--tramo descarga` mantiene un solo intervalo de la partida de pacto desde siete segundos antes de la oferta de la segunda entrega. `--tramo viaje` comienza siete segundos antes de la oferta de la segunda carga en el corral. Ambos llegan hasta la lectura del diario tras el alba en el Trigo. En los dos casos se simula la partida desde antes de elegir la vía y se conservan los mismos relojes de imagen y sonido.

Si ya existe la toma larga y se conservan las imágenes y el PCM, puede codificarse ese mismo intervalo a partir de los originales. Elegir otra carpeta para la salida. Se verifica la huella conjunta de todos los JPEG y se extraen filas contiguas de la mezcla estéreo. La ficha de la nueva toma guarda las huellas y los índices de procedencia.

```sh
python -B extraer.py "$SALIDA/Pacto/Recorrido.json" "$SALIDA/Larga/El_pacto.mp4" "$SALIDA/Extracto" --tramo descarga
python -B comprobar.py "$SALIDA/Extracto/La_descarga.mp4"
python -B sincronia.py "$SALIDA/Extracto/La_descarga.mp4"
python -B fotogramas.py "$SALIDA/Pacto/Recorrido.json" "$SALIDA/Extracto/La_descarga.mp4" --salida "$SALIDA/Extracto/Hitos.json"
```

Para continuar una sesión interrumpida, repetir la misma orden de `capitulos.py` sobre la misma carpeta. Cada grupo vuelve a simular las entradas desde el principio. Antes de añadir material nuevo se comprueba el hash de todos los JPEG existentes. Se calculan de nuevo hasta ocho imágenes de solape y se exige igualdad byte a byte en las últimas cinco disponibles. En cada pausa programada se registra también una huella de la partida, la cámara de Elvira, la animación, las pulsaciones y el estado del sintetizador. La reanudación se detiene si estas comprobaciones fallan.

Chromium proporciona una captura de pantalla por imagen. Las lecturas mantienen el fondo en pausa igual que en el juego. Los JPEG consecutivos de un panel estable pueden compartir espacio en disco después de comprobar que las dos capturas coinciden byte a byte. El audio procede de la síntesis del juego, con el reloj adaptado al tiempo de simulación. El proceso crea una única mezcla estéreo a 48 kHz y la codifica junto con los JPEG. La frecuencia de salida elegida para la película es independiente del rendimiento de la máquina. Los archivos `Avance.json` y `Calculo.json` permiten estimar el tiempo de producción. Cada captura requiere un JPEG y una huella. La mezcla consume 384.000 bytes por segundo antes de la codificación.

`comprobar.py` verifica el archivo frente a su ficha, lo descodifica, inspecciona todos los tiempos de presentación y comprueba la duración, los niveles de audio, los silencios y la variación de la imagen. Se distingue cada intervalo de dos segundos alrededor de la mitad de los cuatro traslados.

`continuidad.py` compara esa variación con los intervalos reales de teclado, ratón, marcha guiada y porte. Selecciona para inspección las pausas desde 100 ms durante el movimiento y los cambios de al menos 24 niveles de luminancia en un 30 % o más del rectángulo central. Se registran por separado las órdenes de interfaz, el cambio de vista y los límites de los traslados. Una apertura del diario o la llegada del alba pueden producir cambios grandes previstos.

`fotogramas.py` compara los fotogramas descodificados con las capturas de la partida de control. Mide el error medio de luminancia y el índice de similitud estructural en celdas de 8 × 8 píxeles. En los planos de diálogo que tienen un rectángulo de panel registrado, mide también el panel por separado. La opción `--copia RUTA.mp4` hace el mismo control sobre una copia de distribución, ajustándola al tamaño original para la comparación.

Si existe el directorio `Cuadros` del máster, el informe añade `imagen_sobre_jpeg` y `panel_sobre_jpeg`. Estas medidas comparan la película con la captura exacta que entró al codificador. Así se puede separar el efecto de la compresión de las diferencias entre dos ejecuciones, por ejemplo, un ligero cambio de encuadre al abrir un panel.

Algunas capturas se hacen justo antes de pulsar E, H, J o T. Si ambas acciones ocupan el mismo paso, el índice marcado corresponde al panel abierto y la última imagen de la calle es la anterior. En ese caso el informe conserva las dos comparaciones. La última imagen de la película precede en un cuadro al estado de cierre del registro.

`sincronia.py` necesita también los ficheros de trabajo de la mezcla. Compara la señal AAC descodificada con el PCM original al principio y al final, en las decisiones y en muestras de los pasos y los cuatro apoyos de saco cuando aparecen en la grabación. Registra la correlación y el desfase en muestras. En la película larga se comprueban además las siete ventanas de silencio de la primera versión de la revisión 4. Para situar esos intervalos en la nueva película se conserva la fracción del traslado antes del alba y el tiempo transcurrido después de amanecer.

Con `--ensayo` se codifica temporalmente la misma mezcla en AAC a 160 kb/s y se ejecutan los controles de sonido antes de capturar el vídeo. El resultado queda en `Ensayo_Sincronia.json`. La prueba del MP4 final se realiza por separado.

## Preparar las copias con créditos

```sh
python -B distribucion.py "$SALIDA/Breve/El_silencio.mp4" "$SALIDA/Distribucion"
python -B distribucion.py "$SALIDA/Extracto/La_descarga.mp4" "$SALIDA/Distribucion"
python -B distribucion.py "$SALIDA/Larga/El_pacto.mp4" "$SALIDA/Distribucion"
python -B fotogramas.py "$SALIDA/Beltran/Recorrido.json" "$SALIDA/Breve/El_silencio.mp4" --copia "$SALIDA/Distribucion/Sepulveda_El_silencio.mp4" --salida "$SALIDA/Breve/HitosCopia.json"
python -B resumen.py "$SALIDA/Beltran/Recorrido.json" "$SALIDA/Breve/El_silencio.mp4" "$SALIDA/Distribucion/Sepulveda_El_silencio.mp4" "$SALIDA/Breve/Resumen.json"
```

El límite de las dos películas breves es de 9 800 000 bytes. Para el pacto completo se reservan 96 000 000 bytes. Si se necesita comprimir la imagen, `distribucion.py` vuelve a los JPEG de la partida y hace dos pasadas de H.264. La pista AAC se conserva íntegra y se comprueba su huella. El vídeo mantiene los créditos visibles en el juego. El campo `comment` del MP4 incluye el texto de `Content/Datos/Creditos.txt` y se acompaña con una copia legible. Se contrasta el comentario leído por ffprobe byte a byte con la fuente. `--creditos RUTA` permite indicar el archivo de la compilación utilizada.

Junto a cada copia se entrega un archivo `*_Marcas.txt` con los controles y un índice por minutos, segundos y milésimas. Los tiempos se calculan a partir de los eventos de la partida que se grabó. Si el máster conserva `Recorrido.json` a su lado, se comprueba su huella y se incluyen también los textos de las conversaciones y las inspecciones del corral. La guía contiene detalles del desenlace.

`resumen.py` reúne las comprobaciones del original y la copia. Busca `Continuidad.json`, `Hitos.json`, `HitosCopia.json` y la ficha de sincronía junto a la película original. Contrasta las huellas de ambas películas, el índice, los créditos y las dos partidas. Exige que coincidan todas las entradas, tramos, cambios de misión y contadores del control y la filmación. Los datos de partida abarcan siempre el recorrido completo, también si se evalúa un fragmento.


### Leer el texto de la película

`subtitulos.py` genera una pista de texto opcional en español. La pista reproduce una selección literal de los diálogos, anuncios, opciones y anotaciones del diario. Los nombres indican quién habla. El sonido de estas películas procede del sintetizador del juego. Las conversaciones se presentan por escrito.

```sh
python -B subtitulos.py "$SALIDA/Breve/El_silencio.mp4" "$SALIDA/Distribucion/Sepulveda_El_silencio.mp4" "$SALIDA/Subtitulos"
python -B subtitulos.py "$SALIDA/Larga/El_pacto.mp4" "$SALIDA/Distribucion/Sepulveda_El_pacto.mp4" "$SALIDA/Subtitulos"
python -B subtitulos.py "$SALIDA/Extracto/La_descarga.mp4" "$SALIDA/Distribucion/Sepulveda_La_descarga.mp4" "$SALIDA/Subtitulos"
```

El programa coteja las huellas de las dos películas, las fichas y el registro de partida. Calcula las marcas con el cuadro de apertura y la siguiente entrada que cierra o cambia el panel. Comprueba que cada frase pertenece al panel o aviso presentado y que cada rótulo tiene hasta dos líneas. Por último lee con ffprobe los tiempos de la pista generada y los contrasta con el registro. Si cambian las palabras de un personaje, hay que revisar el texto correspondiente en el guion antes de distribuir la nueva grabación.

Para ver la pista, elegir el archivo `.es.vtt` correspondiente en un reproductor compatible. En una página web se puede incluir como elemento `track` dentro del vídeo.

```html
<track src="Sepulveda_El_silencio.es.vtt" kind="subtitles" srclang="es" label="Español · lectura de diálogos">
```

## Cámara y mandos al empezar

Los ensayos separan la primera apertura, la reproducción exacta de entradas y la medición del bucle de juego en la máquina disponible. Se abren perfiles limpios. Para el análisis sin navegador se requiere Node con importación de JSON mediante atributos de módulo, por ejemplo Node 24, y las dependencias de `PrototipoWeb`.

```sh
RAIZ=../../..
node entrada.mjs "$RAIZ" "$SALIDA/Banco" prisaS ruedaFina paredMira deriva carrera giroSuave topeMira trigo
node entrada.mjs "$RAIZ" "$SALIDA/Frenada" frenada inclinaciones
node entrada.mjs "$RAIZ" "$SALIDA/Giros" giros
python -B entrada_web.py "$JUEGO" "$SALIDA/Portada" --inicio-real
python -B entrada_web.py "$JUEGO" "$SALIDA/Mandos" --tramos prisaS ruedaFina paredMira deriva carrera giroSuave topeMira trigo
python -B entrada_web.py "$JUEGO" "$SALIDA/Reloj" --en-vivo --ahorro --ancho 960 --alto 540
python -B resumen_entrada.py "$SALIDA/Portada" --salida "$SALIDA/Portada.json"
python -B resumen_entrada.py "$SALIDA/Mandos" --banco "$SALIDA/Banco" --salida "$SALIDA/Mandos.json"
python -B resumen_entrada.py "$SALIDA/Reloj" --salida "$SALIDA/Reloj.json"
```

- **Portada** abre el juego sin parámetros de prueba y observa la carga, el título, las ayudas y el primer autoguardado. El tiempo de pared depende del navegador y del equipo. Las capturas también pueden retrasar la presentación.
- **Mandos** parte de `?qa=1&inicio=1`. Chromium entrega los eventos de teclado, ratón y rueda. El juego ejecuta su física a 60 Hz. Se vuelven a dibujar los puntos de inspección y se registra la vista calculada en todos los pasos. Al comenzar otro recorrido se repone la misma partida inicial. El comparador comprueba la posición, orientación, velocidad, zoom y cámara frente al motor sin navegador. `--informar` conserva la primera diferencia para investigarla. También se puede comprobar la lectura de una pista WebVTT con `--vtt ARCHIVO`.
- **Reloj** deja activo el bucle de presentación de Chromium con la opción `live`. Se mantienen teclas pulsadas durante varios cuadros reales y se asigna un giro con el ratón. El informe separa tiempo simulado, tiempo de pared e intervalos entre llamadas a `requestAnimationFrame`. Para interpretar sus datos hay que conservar los ajustes y el identificador de GPU. La medición de ese navegador depende del trabajo simultáneo en el equipo.

En cada pulsación de la prueba de reloj se anotan la duración observada, los pasos y el desplazamiento entre los eventos de pulsar y soltar. El apartado `motor` cuenta además los pasos que recibieron esa dirección, incluso si se procesaron después de soltar la tecla. El tiempo al primer paso se mide desde el evento de teclado del navegador hasta la llamada a la simulación. La presentación del resultado en pantalla puede ser posterior. El registro usa un observador temporal de `World.step` durante el recorrido, sin cambiar el reloj ni la entrada.

Cada fila de un recorrido en `entrada.js` contiene la duración en pasos, las teclas sostenidas, el arrastre horizontal y vertical en píxeles y el incremento inicial de rueda. Un signo + entre las teclas indica Mayús. Las instrucciones sin movimiento reproducen una espera. `entrada.mjs` admite el nombre del recorrido con el sufijo `_suave` o `_ojo` para probar por separado la cámara suave o la perspectiva desde los ojos. Sin lista de recorridos ejecuta todas las variantes normales.

El recorrido especial `frenada` de Node repite 15 veces una retirada hacia la pared del Trigo. En cada partida se mantiene Mayús + S entre 147 y 161 pasos y se sueltan ambas teclas durante ocho segundos. Los campos `reposoConTrama` y `presenciaFinal` del índice permiten distinguir una transición fugaz de una figura que sigue semitransparente cuando está quieta. Para repetir un caso se puede indicar `soltar154` o `soltar154_suave`.

La serie `inclinaciones` repite la retirada de 154 pasos, espera dos segundos y prueba la respuesta de la figura a un arrastre vertical de 180 píxeles de ida y vuelta. Compara siete velocidades de ratón, de uno a dieciocho segundos por sentido, con dos segundos de pausa al cambiar de sentido y al terminar. `saltoPresencia` indica el paso y la magnitud del mayor cambio de opacidad entre dos instantes consecutivos. `inclinar120` reproduce la variante de dos segundos por sentido.

La serie `giros` ensaya 62 maniobras de `giros.js`. Las retiradas alternan giros a izquierda y derecha con Elvira quieta ante el muro. Las carreras varían el lado y el tiempo de llegada a la esquina. Cada maniobra se puede reproducir por separado. Las siguientes órdenes muestran los dos sentidos del giro tras retroceder 169 pasos.

```sh
python -B entrada_web.py "$JUEGO" "$SALIDA/EnLaPared" --detalle --tramos hombroI169 hombroD169
python -B resumen_entrada.py "$SALIDA/EnLaPared" --banco "$SALIDA/Giros" --salida "$SALIDA/EnLaPared.json"
```

Para repetir el control visual de trece recorridos se reúnen ocho maniobras de apertura y cinco casos de los giros anteriores. Se conserva el orden para que la primera pulsación sea una retirada ante el cartel de título. La prueba incluye 6 500 pasos y 310 puntos de inspección. La opción `--breve` recoge máximos y diferencias por campo tras comprobar los registros completos.

```sh
set -- prisaS ruedaFina paredMira deriva carrera giroSuave topeMira trigo hombroI169 quinaI144g88 giroI80 giroD240 hombroD169
node entrada.mjs "$RAIZ" "$SALIDA/Trece" "$@"
python -B entrada_web.py "$JUEGO" "$SALIDA/Detalle" --detalle --tramos "$@"
python -B resumen_entrada.py "$SALIDA/Detalle" --banco "$SALIDA/Trece" --breve --salida "$SALIDA/Detalle.json"
```

En `entrada_web.py`, `--detalle` añade capturas durante el primer avance y en las transiciones de cámara seleccionadas. La posición del título se contrasta con un eje aproximado entre la cabeza y los pies de Elvira. El destino de opacidad y el valor que aplica el navegador pueden diferir durante la transición CSS. El ensayo por pasos recoge los valores actuales de la interfaz en los cuadros de inspección. Para medir duraciones de presentación se usa la prueba de portada con el reloj libre.

Con `--detalle`, `lente.js` inspecciona las mallas visibles de Elvira en el instante del dibujo. Calcula la caja de cada triángulo en coordenadas de cámara y una esfera que contiene las cuatro esquinas del plano cercano. Si la caja queda totalmente delante del plano o fuera de la esfera, ese triángulo no puede atravesar el rectángulo de recorte. El resumen conserva la menor separación respecto de la esfera. En `por_revisar` figuran las fotos donde las cotas conservadoras no bastan para descartar el cruce. Solo se miden las poses fotografiadas.

En `entrada.mjs`, `--sin-consulta` guarda la vista del paso de física directamente. El recorrido habitual vuelve a consultar la cámara con tiempo cero, como hace la presentación del juego. Para comprobar si esa segunda consulta cambia las posiciones se comparan las filas de `serie` con los mismos mandos en ambas modalidades.

`comparar_entrada.py` requiere que los dos bancos contengan los mismos tramos, mandos, modos y número de pasos. Con `--tramos` se elige una lista presente en ambos. Para cada recorrido se mide la diferencia entre el ángulo pedido y el de la cámara en cada paso, el cambio de la longitud del brazo y la magnitud del desplazamiento de la cámara en el espacio. Los ángulos adicionales reflejan el ajuste del encuadre durante el movimiento. La longitud del brazo se mide desde el eje de Elvira. La prueba contrasta entradas idénticas. Si cambia la forma de caminar, también puede variar el punto donde la cámara encuentra una esquina.

La sección `oscilacion` comprueba ventanas de 200 ms en las que Elvira permanece a 0,02 m/s o menos y el giro avanza al menos 0,08 radianes en un único sentido, sin tocar el zoom. Se suma lo que ha variado la longitud del brazo y se resta el cambio neto en valor absoluto. La diferencia indica cuánto recorrido adicional se debe a ir y volver. Cada inversión contabilizada requiere dos cambios sucesivos de más de 1 cm en sentidos opuestos. Las ventanas se solapan y un mismo temblor puede afectar a varias.

```sh
python -B comparar_entrada.py "$ANTERIOR/Banco" "$SALIDA/Banco" "$SALIDA/Contraste.json" --tramos prisaS ruedaFina paredMira deriva carrera giroSuave topeMira trigo
python -B comparar_entrada.py "$ANTERIOR/Giros" "$SALIDA/Giros" "$SALIDA/Extremos.json" --extremos
```

La opción `--agrupar-raton N` de Node permite medir la sensibilidad al momento en que llega un arrastre. El primer paso de cada grupo recibe el desplazamiento acumulado de N pasos. Los demás pasos del grupo conservan la dirección. El reloj de la simulación sigue a 60 Hz. Cada instrucción empieza un grupo nuevo y el último grupo puede ser más corto. Es una simulación de entrega concentrada de eventos. Las medidas reales de teclado y de tiempo corresponden al ensayo `Reloj` en Chromium.

```sh
node entrada.mjs "$RAIZ" "$SALIDA/Raton60" deriva giroSuave giroI80 giroD240
node entrada.mjs "$RAIZ" "$SALIDA/Raton30" --agrupar-raton 2 deriva giroSuave giroI80 giroD240
python -B comparar_entrada.py "$SALIDA/Raton60" "$SALIDA/Raton30" "$SALIDA/Raton.json"
```

En las versiones que incluyen `teclado.mirar`, la prueba `--fechar-raton` entrega por adelantado el mismo lote con una marca de tiempo para cada movimiento. El módulo de teclado y ratón del juego decide cuándo leer los eventos. Las órdenes siguientes comparan la entrega de seis pasos de una vez con la referencia paso a paso. Si la cola conserva la trayectoria, las series completas de posición y cámara coinciden.

```sh
node entrada.mjs "$RAIZ" "$SALIDA/RatonFechado" --agrupar-raton 6 --fechar-raton deriva giroSuave giroI80 giroD240
python -B comparar_entrada.py "$SALIDA/Raton60" "$SALIDA/RatonFechado" "$SALIDA/Fechas.json" --extremos --exigir-iguales
```

Para estimar el coste de la simulación sin imágenes, Node 24 mide el consumo de CPU del hilo principal y el tiempo transcurrido en microsegundos. Se toma una pasada inicial de cada recorrido y se cronometran tres series completas. Se exige que todas las posiciones de cada réplica coincidan con su referencia. En `Coste.json` aparecen por separado el paso de física, la cámara, la consulta posterior sin avanzar el reloj y el total. La sección `verificacion` estima el coste de dos lecturas seguidas del reloj.

El contador `process.threadCpuUsage()` puede avanzar por bloques. En `cpu` se conservan la media de la serie y el número de intervalos en que no se detectó incremento. Los percentiles de `transcurrido` proceden de `performance.now()` e incluyen las esperas provocadas por otras tareas. Ambas cifras incluyen la instrumentación. Se excluyen el dibujo, las mallas, el sonido y la interfaz. Estos tiempos parciales no indican la velocidad de presentación del juego.

```sh
node entrada.mjs "$RAIZ" "$SALIDA/Coste" --coste prisaS deriva giroSuave trigo quinaI144g88 giroD240
```

### Cambiar de sentido y salir del rincón de la parcela 0543

Las 58 [medias vueltas](vueltas.js) y las 17 [llegadas al muro](roces.js) se miden por separado de las 62 maniobras de cámara. Cada prueba vuelve a la posición inicial de la primera partida. El segundo comando mide el avance y el desplazamiento perpendicular en el eje que pide la tecla. El tercero vuelve a consultar la pared con la geometría del juego y las posiciones del registro.

```sh
node entrada.mjs "$RAIZ" "$SALIDA/Vueltas" vueltas roces
python -B medias_vueltas.py "$SALIDA/Vueltas" "$SALIDA/Vueltas.json"
node pared.mjs "$RAIZ" "$SALIDA/Vueltas" "$SALIDA/Pared.json"
python -B entrada_web.py "$JUEGO" "$SALIDA/GiroEnJuego" --detalle --tramos Mquieto4 Mquieto6 Cfrente5 roceD0
python -B resumen_entrada.py "$SALIDA/GiroEnJuego" --banco "$SALIDA/Vueltas" --breve --salida "$SALIDA/GiroEnJuego.json"
```

- **M** indica marcha y **C** carrera con Mayús. En `Mws5` se avanza con W, se espera cinco pasos y se pulsa S. En `Mquieto5` se pulsa S desde la parada. En `Mtocar5` se suelta al cabo de ocho pasos. En `Mfrente5` se pulsa S justo al soltar W. En estos tres últimos casos el 5 corresponde al ratón centrado y los sufijos 4 y 6 desplazan la mirada un píxel hacia la izquierda o la derecha.
- **Giro casi quieto** cuenta los pasos de la última pulsación con una velocidad inferior a 2 cm/s y un giro corporal de más de 0,3° por paso. Se informa también del avance mínimo, el desvío lateral y la separación entre las posiciones finales cuando el arrastre cambia de −1 a +1 píxel.
- **Roce** parte de los primeros 348 pasos de `deriva`. Se mantiene Mayús + W otros 151 pasos. En `roceD0` el jugador conserva el rumbo de 0,712 radianes. En los demás casos se rectifica al empezar el paso 349 con el número de píxeles indicado hacia la izquierda (**I**) o la derecha (**D**).
- **Racha opuesta** cuenta la mayor serie continua de pasos con desplazamiento mayor que 0,05 mm en sentido opuesto al pedido. Unos pasos al invertir la marcha pueden corresponder a la frenada. Al mantener la carrera contra una pared, una racha persistente puede indicar que el deslizamiento sigue la tangente contraria.
- **Contacto** registra las paredes a menos de 1 mm del borde del círculo de colisión, de 275 mm de radio en estos ensayos. `pared.mjs` conserva el identificador de la más próxima y el número de pasos. Marca como posible penetración una distancia al centro inferior al radio menos 0,51 mm, incluido el margen de redondeo de posición.

## Lectura del movimiento de los personajes

```sh
node marcha.mjs "$RAIZ" ../../Tomas/H05/Ruta.json "$SALIDA/Marcha.json"
python -B movimiento.py marcha "$SALIDA/Marcha.json" "$SALIDA/Marcha_resumen.json"
node atencion.mjs "$SALIDA/Beltran/Recorrido.json" "$SALIDA/Beltran/Partidas/03_La_bolsa_del_cantero.json" "$SALIDA/Atencion.json"
python -B movimiento.py atencion "$SALIDA/Atencion.json" "$SALIDA/Atencion_resumen.json"
MANIOBRAS="$SALIDA/Maniobras30" node esfuerzo.mjs "$SALIDA/Pacto/Recorrido.json" "$SALIDA/Esfuerzo.json"
python -B movimiento.py esfuerzo "$SALIDA/Esfuerzo.json" "$SALIDA/Esfuerzo_resumen.json"
```

`marcha.mjs` necesita la raíz del proyecto que produjo el vídeo o la variante que se quiere cotejar. Usa el guion de la [Ruta del hito 05](../../Tomas/H05/Ruta.json). Comprueba las huellas de `maniobra.js`, `balcon.js` y `reproducir.js` antes de ejecutar el guion. Registra los pasos de la simulación y las posturas de 30 Hz tras ajustar el ramal. El último paso de la simulación cae entre cuadros y se excluye de la segunda serie. Las distancias longitudinales se calculan en los ejes locales de Elvira. Un valor positivo indica que el lado derecho está por delante del izquierdo. Para comparar otra cámara se admite `--otra-camara`, que sigue informando de su diferencia y mantiene la comprobación de posiciones, velocidad, ramal y rumbo.

`atencion.mjs` parte del guardado y las pulsaciones del encuentro con Beltrán. Comprueba la respuesta a dos réplicas seguidas, el cierre y la recuperación de las posturas originales. La medida angular compara la normal de la cabeza con el punto de vista de Elvira. No mide la dirección independiente de las pupilas. Un cuarto argumento permite analizar otra carpeta con los módulos de actuación. El valor `-` selecciona la postura de base.

`esfuerzo.mjs` lee las cuatro partidas anteriores a la carga o entrega. Evalúa cada postura de 30 Hz y contrasta la duración de cada traslado con el guion del juego. Registra las alturas locales de pelvis y saco, el ángulo del tronco, ambos codos y las marcas de apoyo. Para separar el avance de los giros cortos, el resumen de cadencia incluye los intervalos entre apoyos en los que la raíz se desplaza más de 160 mm. El cálculo usa los tiempos del porte y la posición del cuadro de 30 Hz más cercano para decidir la inclusión. El peso percibido es una valoración del gesto. Estas medidas no permiten deducir la masa de los sacos.

Si una variante cambia el tiempo de los traslados, la opción `--por-gesto` usa las mismas partidas y cuenta los cuadros desde cero en cada maniobra. El análisis termina en el último cuadro anterior a la duración calculada por el motor. La línea de tiempo local excluye el paso de la mula antes de inclinarse Elvira. El resumen indica en qué cuadro el saco se eleva 2 mm respecto al instante de toma y cuántos cuadros lo separan del mínimo de la pelvis. Un valor negativo indica que el saco ya estaba subiendo mientras la pelvis aún bajaba.

```sh
MANIOBRAS="$SALIDA/Maniobras30" node esfuerzo.mjs --por-gesto "$SALIDA/Gestos.json"
python -B movimiento.py esfuerzo "$SALIDA/Gestos.json" "$SALIDA/Gestos_resumen.json"
```
