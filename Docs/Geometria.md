# Geometría y arquitectura de Sepúlveda

**Sepúlveda de hoy. Una historia de 1300.** Se ha conservado la escala local de un metro, el orden de las huellas y el relieve. La equivalencia de archivos está comprobada. La réplica visual de la villa sigue en estudio. **Ningún frente ha superado todavía una validación de campo.** Los controles se hicieron con Blender 4.3.2, Chromium y análisis geoespacial local. Las imágenes de este cuaderno son de Blender y de los visores.

## Por dónde empezar

**Archivos vigentes del hito.** [Entrega.json](../Arte/Geometria/Entrega.json) reúne las rutas y firmas del montaje y los registros. Para fachadas usar [Frentes.csv](../Arte/Geometria/Frentes.csv) y [Tomas.csv](../Arte/Geometria/Tomas.csv). Para las cámaras, [Opticas.json](../Arte/Geometria/Opticas.json) contiene las 113 perspectivas y [Camaras.csv](../Arte/Geometria/Camaras.csv) selecciona los 16 encuadres de ida y vuelta. [Visibilidad.csv](../Arte/Geometria/Visibilidad.csv) relaciona cada arista con hasta tres encuadres generales. En la portada y en la placa de la esquina de la Plaza del Trigo se suma un cuarto encuadre de detalle.

1. Abrir [Atlas.html](../Arte/Geometria/Atlas.html) en un navegador. Funciona sin servidor. Seleccionar uno de los seis itinerarios, acercarse con la rueda y arrastrar la planta. El control bajo la gráfica sitúa el punto sobre el eje e informa de coordenadas, cota y separación horizontal. Pulsar una arista o elegir su identificador y **Enfocar**. En la ficha aparecen las vistas disponibles en Blender. Abrir una para ver el encuadre, usar las flechas para alternar posiciones y pulsar Esc para cerrar. También se pueden consultar las 113 perspectivas en **Capturas de Blender**, aunque la cámara mire a un camino o a un muro. Elegir una y pulsar **Abrir**. Mantener la carpeta Capturas junto al archivo HTML. Los accesos de Trigo 5, Azogue y el cruce ante el museo llevan a los tres contrastes locales. Las capas muestran los vuelos de 2023 y 2025, huellas, frentes prioritarios, cubiertas de ensayo, copas y vehículos aparentes, firmes, el borde de Barbacana y los catorce recortes de suelo. El trazo discontinuo identifica las intervenciones locales.
2. Abrir [Estudio_Sepulveda.blend](../Arte/Geometria/Estudio_Sepulveda.blend) y elegir la escena en la esquina superior derecha. Para mirar desde una cámara, seleccionarla en el árbol, utilizar `Ctrl + 0 del teclado numérico` y pulsar `F12` para el render. El modo de materiales o de render permite comprobar superficies y color. El modo sólido facilita la revisión de masas.
3. En [Portales](../Arte/Geometria/Portales/LEEME.md) se distingue el dato de la dirección, el edificio y el punto exacto de colocación de una placa. El [comparador de España 5–7 y 18–20](../Arte/Geometria/Portales/Soportales/Comparar.html) reúne 12 pasos, la distancia a los apoyos, la cota disponible y la prueba de salida con cámara a 60 Hz.
4. Abrir la [lectura del Plan Especial y las intervenciones recientes](../Arte/Geometria/Planeamiento/LEEME.md) para ver de dónde proceden las aproximaciones del Azogue, el Teatro, Trigo 5, el reloj de sol y la Barbacana. La [variante de Barbacana 6](../Arte/Geometria/Planeamiento/Comparar.html) se estudia por separado.
5. Comparar [la espadaña, las campanas y el nido desde la plaza](../Arte/Geometria/Castillo/Mirada/Comparar.html) y [los dos portales de Alfonso VI 1](../Arte/Geometria/Portales/Corral/Comparar.html). Arrastrar la línea o activar la vista doble. En móvil se apilan las imágenes.
6. Alternar [la sillería de Plaza de España y los torreones](../Arte/Geometria/Castillo/Materiales/Comparar.html) y [los suelos de la Cárcel y de la Barbacana](../Arte/Geometria/Calzadas/Comparar.html). El segundo comparador permite consultar la cota y las coordenadas del paño bajo el cursor.
7. Consultar [capturas](../Arte/Geometria/Capturas/) y [fotografías y créditos](../Arte/Referencias/LEEME.md) lado a lado. Los identificadores son estables entre los CSV, la maqueta y el [mapa recibido](../BaseOriginal/Mapa_Sepulveda.html).

| Escena del estudio | Qué contiene | Para qué sirve |
|---|---|---|
| 00 · Referencia original | Terreno, imagen, ejes, hitos y volúmenes del adjunto | Inspeccionar geometría de partida |
| 01 · Estudio de masas | Copias en material neutro con UV métricas, eje del visor y Subida | Comparar siluetas y oclusiones. La colección de correcciones verificadas queda vacía |
| 02 · Laboratorio separado | Sección rectangular de 0591, marcador de 1,65 m y recorte MDT05 | Probar escala y colisión de una apertura hipotética |
| 03 · Ensayo arquitectónico · piloto | Relieve de 2025, referencias volumétricas, estudios de fachada, cubiertas y paños de firme | Recorrer los puntos de observación y revisar las hipótesis. Las colecciones 03, 04 y 06 se pueden ocultar por separado |
| 04 · Subida · cinco tabicas de ensayo | Mismos edificios que 03 y una alternativa de rasante en la parte alta de El Salvador | [Comparar la pisada y la vista de cerca](../Arte/Geometria/Portales/Revision/LEEME.md). La prueba conserva la escena 03 para volver al suelo continuo |

La [copia exacta](../Arte/Geometria/Copia.blend) conserva el archivo entregado. En la escena 03 las sustituciones se hicieron por lista explícita. Para contemplar todas las huellas originales a la vez se vuelve a la 00 o la 01.

![Planta y frentes contrastados en la Plaza del Trigo](../Arte/Geometria/Capturas/Atlas_Trigo.png)

## Coordenadas, escala y transferencia

El marco horizontal es ETRS89 / UTM 30N, EPSG 25830. E y N están en metros. Se conservan las cotas suministradas. La relación local es `x = E − 437250`, `y = N − 4572050`, `z = cota − 900`.

| Destino | Coordenada local | Unidad |
|---|---|---|
| Blender | (x, y, z) | m, este, norte, arriba |
| glTF y Three.js | (x, z, −y) | m, eje vertical Y |
| Unreal | (100y, 100x, 100z) | cm, norte, este, arriba |

Para un GLB que ya usa Y arriba, la transformación manual a Unreal es `(−100Z, 100X, 100Y)`. Se aplica una sola conversión, contando la importación automática si existe. Hay que respetar las traslaciones de nodo. El cambio de lateralidad exige revisar la orientación de índices y normales. Como prueba, el primer vértice de Trigo E 437258,72 y N 4572005,92 se convierte a XY Unreal (−4408, 872) cm. El extremo alto de la Subida está más al norte y al oeste que el pie. Comparar además las letras de la inscripción de la cárcel y los vanos de la plaza antes de dar un importador por válido.

Se abrió la copia en Blender y se confrontaron las matrices de mundo con los datos del visor, el JSON de base y la imagen empaquetada. El [control de transferencia](../Arte/Geometria/control_blender.json) fija 0,001 m de tolerancia numérica. La máxima diferencia XY de los 7.809 vértices de huella fue 0,000088 m. Las 1.123 partes conservan tapas y aristas apareadas en esa prueba. Son partes catastrales sobre rasante, con extrusión inicial de 3 m por planta y ajuste de terreno. Una casa puede ocupar varias partes.

| Fuente | Comparación con el visor |
|---|---|
| MDT05 | Coinciden los 90.000 vértices. La ortofoto empaquetada coincide por contenido con los dos ficheros de referencia. Error UV máximo equivalente de 0,000063 m |
| OpenStreetMap | 192 vías en el mapa y 186 curvas representadas en Blender, con 14.271 puntos y 0,000043 m de diferencia máxima |
| Excepciones | Cuatro puentes y dos túneles sin curva de rasante, enumerados en el control. Pendientes las alturas y conexiones entre niveles |
| Hitos | Coinciden los doce marcadores. Un marcador de área puede situarse fuera del portal real |
| Visor en Chromium | Las selecciones de 0539, 0591 y 0535 devolvieron los identificadores previstos y el botón de Subida mostró 93 m y 986–1007 m. Véanse [resultados](../Arte/Geometria/control_visor.json) y capturas `Visor_*.png` |

Los datos de origen se repiten en varios formatos. Las diferencias de micras miden traslado interno. Sigue pendiente el contraste de posición con puntos topográficos independientes. Los objetivos de producción son 0,50 m en puntos urbanos medidos y 0,15 m en huecos principales.

## Ejes, desniveles y cuestas

Los [perfiles](../Arte/Geometria/Perfiles.csv) incluyen una muestra cada 0,25 m de abscisa, los vértices OSM originales y los extremos. Hay columnas para el vecino más próximo del MDT05, interpolación bilineal, suelo de ensayo de 2025 y coordenadas Unreal. Las abscisas son distancias horizontales. Las longitudes sobre la superficie de 2025 se suman muestra a muestra. Los recorridos se solapan parcialmente. No se deben sumar como si fueran segmentos consecutivos.

| Itinerario | Planta | Sobre rasante 2025 | Cota inicial y final de 2025 | Desnivel 2025 | Desnivel MDT05 bilineal |
|---|---:|---:|---:|---:|---:|
| Ruta blanca | 187,02 m | 187,43 m | 977,51 a 979,72 m | +2,21 m | +2,80 m |
| Barbacana | 94,82 m | 94,94 m | 979,02 a 975,90 m | −3,12 m | −3,16 m |
| Borde de la plaza | 28,55 m | 28,55 m | 978,96 a 979,42 m | +0,46 m | 0,00 m |
| Extensión del Museo | 23,04 m | 23,08 m | 979,72 a 980,83 m | +1,11 m | +0,84 m |
| Enlace por Los Fueros y Conde | 69,76 m | 71,12 m | 977,51 a 986,63 m | +9,13 m | +9,18 m |
| Subida El Salvador | 92,83 m | 95,55 m | 986,63 a 1007,52 m | +20,89 m | +20,29 m |

La ruta blanca concatena OSM 292739224, 32451203, 32451172 y los seis primeros vértices de 31729919. Los nodos de enlace coinciden. El ramal hacia la iglesia prosigue por 31729919. El hito del Museo figura en la 0590. El frente de la iglesia de los Santos Justo y Pastor se estudia en 0586. El tramo 32451122 junto a la plaza es un contraste complementario.

La mayor separación en altura entre el MDT05 bilineal y la superficie de 2025 alcanza 2,27 m en la ruta y 1,03 m en la Subida. En Barbacana el eje roza la esquina 0817 a 0,702 m en planta. Esta distancia no expresa la anchura de la calle. [Intersecciones.csv](../Arte/Geometria/Intersecciones.csv) recoge 28 cruces de longitud positiva entre un eje OSM y una huella en todo el recorte. Cada uno exige distinguir las cotas reales, los posibles vuelos y el tránsito cubierto.

### Subida El Salvador

Se invirtió el orden de los seis vértices de 292662915 para observar la subida desde (21,29, 2,07) a (−60,07, 39,87). La pendiente neta de la muestra de 2025 es 22,498 %. Es el cociente de desnivel y planta. El perfil conserva la variación del terreno en el recorrido. El eje de acceso parte de Los Fueros 35913295 y encadena 1080409813, la escalera 292662910 y 292662908 por extremos comunes. Se mantiene la aproximación sin alargar ni recortar la ruta.

Los [controles de geometría en Blender](../Arte/Geometria/control_montaje.json) encontraron en el pie un mínimo de **0,2134 m** hasta la huella 0535 y **0,1544 m** hasta el detalle modelado del teatro. Ocho muestras de la Subida y dos del enlace quedan por debajo de un radio de 0,32 m. El centro teórico por sí solo resulta insuficiente para una cápsula de ese radio. Se debe conservar el paramento y resolver el contacto desde el controlador. Faltan sección transversal, anchuras libres, tabicas, huellas, descansillos, barandillas y peldaños contados desde ambos sentidos. La nube aérea no permite certificar el paso con una montura. El [cuaderno de campo](../Arte/Subida/Campo.html) localiza las comprobaciones necesarias.

![Perfil y vuelo de la Subida](../Arte/Geometria/Capturas/Atlas_Subida.png)

## Terreno de ensayo y apoyos

Se empleó el vuelo LiDAR del 13 de septiembre de 2025. El recorte de las dos teselas contiene 1.005.641 retornos en un cuadrado de 324 m. La matriz [suelo2025.json](../Arte/Nube/suelo2025.json) expresa alturas locales en metros. Sus 611 × 611 puntos cubren 305 m de lado a intervalos de 0,50 m, de oeste a este y de norte a sur. La diagonal de cada celda va de SO a NE. La periferia empalma con el MDT05 de paso 5 m. Fuera del piloto se conserva la precisión de ese documento. La malla ocupa 1.495 m entre centros de muestras del ámbito de 1.500 m.

- **Barbacana.** Se retiraron 420 celdas y se unió la superficie de [Borde.json](../Arte/Nube/Borde.json) por sus 140 vértices comunes. La pieza mide 105 m² en planta y contiene 598 triángulos. La holgura XY con 0585 es de 0,271257 m. Los 598 triángulos tienen componente positiva de normal Z en Blender. Los materiales distinguen arranque y frente de una rotura de pendiente sin asignarles revestimiento, parapeto ni cronología.
- **Cárcel.** La sombra de la edificación dejaba un abultamiento junto a la fachada. Se interpola solo en la zona sin ecos directos de suelo mediante planos locales robustos del lado de la plaza, con 48 vecinos y transición progresiva. Se ajustaron 324 nodos, con el apoyo más próximo a 0,925 m y una corrección máxima de 2,06 m. La comprobación de las cuatro esquinas de las celdas que contienen 215.961 ecos de suelo da cero cambios. Véase [control específico](../Arte/Nube/control_carcel.json). El ensayo conserva la incertidumbre de los umbrales.
- **Azogue.** La interpolación nominal bajo la bóveda ocupa 6,57 m. En la banda de 2,10 m hay siete retornos de suelo cerca de los extremos de ese intervalo. El [mayor tramo sin retornos de suelo](../Arte/Geometria/Planeamiento/Apoyos_vuelo.json) mide 6,034 m en la proyección longitudinal. La última aproximación a las bocas extendió la interpolación a 30 nodos, con 1,26 m como máximo y sin modificar celdas que contengan ecos de clase 2. Véase [control de la rasante](../Arte/Nube/control_azogue.json). No hay un plano horizontal de paso impuesto.
- **Bases.** Se inspeccionaron 417 contornos en [Apoyos.csv](../Arte/Geometria/Apoyos.csv). En 43 piezas neutras la base quedaba al aire al sustituir el terreno. [apoyos_2025.json](../Arte/Geometria/apoyos_2025.json) baja solo el arranque hasta al menos 0,15 m bajo el punto menor del perímetro, sin cambiar XY ni el techo. Se reserva una comprobación separada a los modelos singulares.

El [control topológico](../Arte/Geometria/control_terreno.json) usa la superficie cuyo SHA-256 comienza por `6e27eab72dc4c8`. Cuenta 461.614 vértices y 922.030 triángulos, 2.235.025 m² proyectados y 1.196 aristas libres, todas en el perímetro externo. El área y la orientación se verifican tras la conversión a precisión simple.

### Rasante, costuras y conflictos de superficie

Las intervenciones se aplican por [recortes](../Arte/Geometria/recortes.py) sobre la matriz, conservada por separado. Los extremos de cada arista exterior del recorte coinciden con la cuadrícula. Se verifica la orientación de todas las caras con coordenadas de precisión simple, la coincidencia en altura y la ausencia de huecos. La comprobación de áreas y caras corresponde a la superficie completa. En la escena 03 de Blender se muestran 921.193 triángulos de suelo. La capa de presentación oculta los demás en puntos con conflicto documentado.

| Recorte | Celdas retiradas | Vértices reutilizados | Triángulos | Superficie horizontal |
|---|---:|---:|---:|---:|
| [Frente de Barbacana](../Arte/Nube/Borde.json) | 420 | 140 | 598 | 105 m² |
| [Paso ante el 9](../Arte/Nube/Pie0584.json) | 9 | 24 | 74 | 2,25 m² |
| [Terraza junto a 0817](../Arte/Precision/Terraza/Pie0817.json) | 47 | 34 | 128 | 11,75 m² |
| [Codo de la Subida](../Arte/Subida/Pie0530B.json) | 104 | 70 | 350 | 26 m² |
| [Desembarco del Salvador](../Arte/Subida/Desembarco.json) | 71 | 93 | 526 | 17,75 m² |
| [Pie del pretil del Salvador](../Arte/Subida/PiePretil.json) | 518 | 536 | 1.322 | 129,50 m² |
| [Explanada ante el Ayuntamiento](../Arte/Trigo/Firme/Pie0551.json) | 195 | 243 | 1.466 | 48,75 m² |
| [Banda alta de la Subida](../Arte/Subida/Planeamiento/Perfil_2.json) | 121 | 157 | 898 | 30,25 m² |
| [Encuentro con 0583 en Azogue](../Arte/Precision/PieAzogue/Pie0583.json) | 24 | 37 | 48 | 6 m² |
| [Pie oriental del Azogue](../Arte/Precision/Paso591/Pie0591.json) | 20 | 33 | 40 | 5 m² |
| [Pretil de Los Fueros](../Arte/Precision/Fueros/PieFueros.json) | 403 | 238 | 1.092 | 100,75 m² |
| [Rasante oriental del Salvador](../Arte/Subida/Frentes/Bordes/Pavimento/AccesoEste/Rasante_estudio.json) | 138 | 168 | 276 | 34,50 m² |
| [Apoyo en Levante](../Arte/Subida/Frentes/Bordes/Pavimento/AccesoEste/Encaje_estudio.json) | 3 | 8 | 34 | 0,75 m² |
| [Encuentro en Fernán González 12](../Arte/Referencias/Fernan/Pie0571.json) | 382 | 361 | 1.908 | 95,50 m² |
| [Puerta de Alfonso VI 1](../Arte/Geometria/Portales/Corral/Pie0556.json) | 16 | 25 | 52 | 4 m² |
| [Soportal de España 18](../Arte/Referencias/Sur18/Pie0762.json) | 62 | 84 | 528 | 15,50 m² |

En el soportal del 18 cambia la cota de 32 vértices interiores hasta 0,519 m y se añaden 202 puntos. En [el control de apoyo](../Arte/Geometria/Portales/Soportales/Umbral18.json) se recorren los 528 triángulos de la pieza con cuatro muestras por cara. La cámara [C114](../Arte/Geometria/Capturas/Piloto_C114.png) se coloca a 1,65 m sobre ese suelo de ensayo. El rayo central llega a la carpintería metálica a 3,858 m. Junto al fondo no hay ecos de terreno suficientes para confirmar la posición del umbral.

Se conserva el estudio A del codo como antecedente. El [estudio B](../Arte/Subida/Pie0530.md) interviene en la malla de ensayo. En el [desembarco](../Arte/Subida/Desembarco.md) se actualizan las cotas de 50 nodos interiores de la rejilla, entre −2,68 y +5,52 cm, y se añaden 192 puntos. La banda junto al pórtico meridional usa el [pretil observado en el vuelo](../Arte/Subida/Pretil_ensayo.json) y la diferencia entre el camino inferior y el acceso a la galería. En esta banda se ajustan 346 cotas interiores entre −0,405 y +1,131 m y se añaden 218 vértices. Se comprueba que las cuatro celdas que comparten cada nodo desplazado pertenecen al recorte. El paño ES01 se recorta sobre los nuevos triángulos. En el encuentro de 0583 y 0584, trece vértices interiores interpolados bajan entre 19,4 cm y 1,32 m. El [control de ecos](../Arte/Precision/PieAzogue/Control.json) identifica la zona sin retornos de suelo. Se conservan el perímetro y las demás cotas. En la escena 03 se combina el registro previo con [Apoyo0583.json](../Arte/Precision/PieAzogue/Apoyo0583.json), que prolonga el apoyo visual de 0583 desde 76,52 m hasta 76,16 m locales. Las muestras a 5 mm en su arista 005 alcanzan un mínimo de 76,314 m. La interpolación requiere contraste a pie de calle.

En el [pie del Azogue](../Arte/Precision/Paso591/LEEME.md) se redujo la cuña visible junto al arco. Nueve nodos interiores bajaron de 3,51 a 153,64 cm. La [propuesta de Los Fueros](../Arte/Precision/Fueros_ensayo.json) introduce 428 vértices interiores sin mover los 238 comunes. Las dos piezas de Levante modifican 110 alturas interiores, entre −80,34 y −0,19 cm, y añaden 14 vértices para la transición a la primera tabica. Los seis frentes de escalón pertenecen al [modelo de Levante](../Arte/Subida/Levante_ensayo.json) y se reconocen en fotografías. La anchura, la piedra y las profundidades siguen en estudio. Las superficies y las piezas de escalera están separadas.

En [Trigo 1](../Arte/Trigo/Firme/LEEME.md), el cambio de pendiente se representa mediante una superficie continua. Se ajustan 145 vértices interiores entre −6,86 y +9,56 cm y se añaden 538. La [banda alta de la Subida](../Arte/Subida/Planeamiento/LEEME.md) sugiere cinco cambios de pendiente en el tramo observado. Se conserva el ensayo Perfil 2, con 57 cotas interiores modificadas entre −3,95 y +3,51 cm y 328 nuevos vértices. Se recalculan tanto el suelo como la apariencia de T01 y ES01 sobre esas superficies.

En el cruce del museo, la [parte 0566](../Arte/Geometria/Techos/control_566.json) tiene retornos clasificados como suelo a altura de tejado. A 1,20 m de los bordes quedan 371 de clase 2 y 608 de clase 6, con medianas locales de 90,917 y 91,473 m. La calle frente al edificio se observa alrededor de 81 m. En 23 pares cercanos de clases 2 y 6, la mediana de la diferencia absoluta de altura es 0,179 m. La vista del Atlas permite inspeccionar esta discrepancia. No se asigna a la calle la altura de ese conjunto de ecos.

- La presentación de [0566](../Arte/Nube/bajo0566.json) oculta 809 caras completas y recorta 47. Repone en el exterior 72 triángulos con 2,226 m² en planta.
- En [0585](../Arte/Nube/bajo0585.json) se ocultan 65 caras completas y se recortan 21. Se reponen 33 triángulos exteriores con 1,141 m².
- La superficie realmente ocultada es 114,382 m². La malla de terreno visible conserva 919.625 triángulos. Los 942 triángulos originales afectados se conservan en un objeto oculto del estudio para verificar la superficie. La desviación máxima respecto al plano de partida en el exterior es inferior a 0,024 mm. El recorte de presentación no interviene en la trayectoria ni en la colisión.

## Registro por frente

[Tramos_DGC.csv](../Arte/Geometria/Tramos_DGC.csv) conserva los 7.809 segmentos de las huellas. El identificador `F0541-00-005` designa parte 0541, anillo exterior 00 y arista de índice 005, con numeración desde cero. Para detectar candidatos se comprueba la normal exterior del punto medio y la visión en planta hacia el eje más cercano que pase el filtro angular en un radio de 40 m. Se registran por separado 3.107 posibles medianeras, 1.732 aristas sin visión hacia un eje y 68 de patio. La banda alta de F0537-00-002 se ve desde Barbacana por encima del alero de 0533. Se mantiene anotada la medianera aparente inferior. El [retorno de Alfonso VI 1](../Arte/Geometria/Portales/Corral/LEEME.md) también permite reconocer la banda alta de F0556-00-004 por encima de 0554. La [ficha de cubierta del Teatro](../Arte/Geometria/Planeamiento/Control_537.json) explica su revisión.

| Estado | Cantidad | Lectura |
|---|---:|---|
| Segmentos candidatos | 2.902 | Distribuidos en 971 partes. Un frente puede abarcar varias aristas |
| Verificados | 0 | Sin levantamiento completo en calle |
| Aproximados | 136 | Sobre 86 partes. Lectura de referencias con dudas explícitas |
| Pendientes | 2.766 | Mantener material de estudio |
| Prioritarios para tomas | 269 | Se solapan con los estados anteriores |

[Frentes.csv](../Arte/Geometria/Frentes.csv) registra el inventario con anchos, cotas, dirección exterior, plantas, interpretación, fecha, fuentes, licencias y discrepancias. [Vias_candidatas_OSM.csv](../Arte/Geometria/Vias_candidatas_OSM.csv) registra la asociación de calle propuesta. La visibilidad y proximidad de un eje no acreditan numeración postal. En [Tomas.csv](../Arte/Geometria/Tomas.csv) cada fila conserva ambas esquinas y una posición tentativa de cámara. Todas las tomas de campo quedan pendientes incluso si existe una imagen histórica. Hay que confirmar acceso público, seguridad y visibilidad desde el lugar. El listado propone frontal y oblicuas, vistas en ambos sentidos, arranque, redes y cornisas. No presupone permiso para fotografiar interiores.


Se cruzaron las [direcciones de las cuatro vías](../Arte/Referencias/Direcciones.csv) y los [puntos del enlace](../Arte/Subida/Enlace_direcciones.csv) con las partes del mismo inmueble. El Atlas enseña las direcciones como dato separado. En los tramos de Fernán González, por ejemplo, el eje próximo que figura en la cartografía viaria puede tener otro nombre. Queda pendiente comprobar la posición del umbral.

El [control de 72 direcciones](../Arte/Geometria/Portales/Control.json) tiene 50 con la arista más próxima ensayada, 12 con otra arista del edificio en estudio y 10 sin alzado. Se comparan ocho placas con la dirección cartográfica. Siete se han ensayado a partir de lecturas y una se ha inferido. En Barbacana 9, la placa ensayada está en F0584-00-003 y el punto cartográfico en 0585, a 5,79 m. La numeración del 10 y la forma de las letras y los fondos son provisionales. No se incorporan fachadas de calles contiguas por la sola cercanía de su dirección.

### Qué queda a la vista en el primer tramo

En [Primer_tramo.csv](../Arte/Geometria/Presencia/Primer_tramo.csv) se ordenan las carencias por presencia en pantalla entre el arranque en el Trigo y la entrada a la Barbacana. Hay 31 posiciones en los primeros 57,303 m, dos vistas por posición a 1,65 m de altura, y once [encuadres registrados en el juego](../Pruebas/Web/Lectura/AA/tomas.json) como contraste. Diez de los once corresponden a las plazas y el último al Azogue. Se observaron **44 aristas aproximadas y 13 pendientes** al seguir el eje, más seis aristas fuera del registro de frentes. Estas últimas incluyen costados alzados sobre medianeras.

Se calculó la primera superficie visible de 1.843.347 triángulos por medio de un búfer de profundidad. La [tabla por vista](../Arte/Geometria/Presencia/Lectura.csv) separa las extrusiones de partida, las paredes del conjunto Casco y las piezas de detalle próximas a cada fachada. Se conocen las aristas exactas de los primeros volúmenes. La atribución de cada pieza de detalle es aproximada por su distancia al plano de referencia. Se han escogido como umbrales de revisión el 0,03 % del encuadre para registrar presencia y el 1 % para marcar una arista pendiente como prioritaria. Solo sirven para ordenar la inspección. Se conservan las [poses](../Arte/Geometria/Presencia/Estaciones.csv), el [método y las limitaciones](../Arte/Geometria/Presencia/control.json). Un ángulo puede dejar fuera elementos muy visibles desde otra posición.

| Frente pendiente | Encuadre de mayor presencia | Lectura |
|---|---:|---|
| F0549-00-001 | 13,78 % al empezar, I01 | Testero de la parte 0549 junto al paño de Trigo 2. Faltan vista directa y control del encuentro con 0548 |
| F0372-00-005 | 2,96 % al volver, V02 | Alzado exterior aún pendiente de contraste |
| F0817-00-001 | 2,92 % al avanzar, I28 | Costado hacia la terraza, separado del frente de plaza |
| F0543-00-005 | 2,29 % al volver, V04 | Solar con diferencia entre vuelos en Trigo 5. Falta comprobar el cierre actual |
| F0537-00-003 | 1,95 % al avanzar, I31 | Lateral junto a la banda alta de mampostería. Se conserva neutro |

El paramento de primer término a la izquierda es **F0542-00-030**. Parte de (39,53, −28,32) y llega a (33,98, −32,56). En la [vista anterior de Calle](../Pruebas/Web/Lectura/V/Calle.jpg), el [análisis de partida](../Arte/Geometria/Presencia/Control_previo.json) atribuía a la extrusión lisa 264.346 muestras, el 22,66 % de la imagen. En la [serie AA](../Pruebas/Web/Lectura/AA/Calle.jpg), en el ensayo estático a 1.440 × 810 se asignan 266.959 muestras al alzado, el 22,887 % del encuadre. De ellas, 0 proceden de la extrusión inicial. Las series corresponden a revisiones distintas del juego. En ambas pruebas se omiten los actores, la vegetación y elementos ajenos a la geometría del estudio.

Las vistas de [Encuentro](../Arte/Referencias/Trigo7/LEEME.md) aportan detalle en F0542-00-030, F0747-00-000 y F0748-00-008. Se conserva la incertidumbre sobre aberturas y dimensiones. La revisión de la esquina de la antigua cárcel se amplía con documentación de la restauración del reloj de sol ejecutada en enero de 2026. La [lectura documental](../Arte/Geometria/Planeamiento/LEEME.md) separa las observaciones anteriores de los indicios recientes.

### Visibilidad en los seis itinerarios

La [tabla de sectores](../Arte/Geometria/Presencia/Sectores.csv) extiende el estudio a todos los ejes. Incluye 514 [cámaras virtuales](../Arte/Geometria/Presencia/Sectores_camaras.csv) a intervalos de 2 m y en los extremos, en las dos direcciones y con altura de 1,65 m según la rasante. La mirada se orienta hacia un punto 6 m más adelante siguiendo la pendiente. Alcanza 354 aristas distintas y 6.121 [pares de arista y encuadre](../Arte/Geometria/Presencia/Sectores_muestras.csv). El [resumen](../Arte/Geometria/Presencia/Sectores.json) recoge los filtros y las huellas de los recursos usados. Las muestras a 320 × 180 son geométricas y se toman incluso en los puntos que presentan conflictos para el controlador de movimiento.

En la aproximación desde el oeste se distinguen el [testero de Trigo 2](../Arte/Geometria/Portales/Testero/LEEME.md) y el cuerpo más bajo 0548. Mover la arista 0549 hacia la señal de la nube en el extremo meridional supondría abrir medio metro respecto al nuevo pretil. Se conserva la planta de Catastro, con el estudio de la alternativa en vistas EV098 y EV114. Falta un alzado frontal para identificar los huecos.

## La Puerta del Azogue y las dos líneas de paso

[Abrir la comparación de la fotografía y la cámara C48](../Arte/Geometria/Restitucion.html). Deslizar la separación o escoger uno de los diez puntos. El círculo indica la lectura de la fotografía y el cuadrado la proyección del detalle. Al activar **Sobreponer ensayo anterior** se muestran el primer arco y las posiciones previas de fuente y papelera.

![Control de las dos líneas de paso](../Arte/Geometria/Capturas/Atlas_Azogue.png)

La memoria y el catálogo arqueológico del [Plan Especial de 2016](../Arte/Geometria/Planeamiento/LEEME.md) documentan arranques de arco conservados en el exterior, un arco intermedio retranqueado y una bóveda de cañón en el lado interior. Esta descripción apoya el retranqueo de la hipótesis. No permite fijar su sección. El plano exterior queda abierto entre los arranques.

### Cómo se interpretó el alzado

El cuerpo 0591 aparece macizo en el archivo recibido. La [imagen de 2017 hacia la plaza](../Arte/Referencias/Fotografias/ecce.jpg) y la [vista de 2025 hacia la iglesia](../Arte/Referencias/Fotografias/azogue2025.jpg) enseñan bocas de alturas distintas. Se contrastaron además las vistas de la galería municipal de murallas. El alzado incluye el vuelo con vigas, un hueco menor, una balconera, el esgrafiado de dos tonos, dovelas, cableado, farol y una placa simplificada. La misma banda continúa en el paño de 0590. La bóveda, las impostas, la carpintería y cada piedra son una interpretación. El lado de la iglesia dispone de menos controles.

- En la [restitución](../Arte/Geometria/control_restitucion.json) se estimaron posición y lente a partir de cinco marcas aproximadas, verticales paralelas y desplazamiento vertical de imagen libre. El ajuste a 960 × 1280 píxeles deja una mediana de 2,36 px y un máximo de 16,49 px. Las incógnitas incluyen la proyección de aleros y posibles correcciones de lente. La cámara C48 usa un formato vertical específico. Al hacer el render manualmente se debe elegir 960 × 1280. El script de render aplica este ajuste automáticamente.
- Suponiendo un retranqueo del arco bajo del 18 % del fondo, la lectura da un ápice a Z 81,21 m, arranques a 79,69 m y luz de 3,12 m. En 192 perturbaciones de datos de control, lente y profundidad, los percentiles 5 y 95 abarcan 81,04 a 81,49 m para el ápice y 3,00 a 3,33 m para la luz. Son pruebas de sensibilidad. La maqueta adopta el centro al 40,2 % del paño desde el lado sur, con ápice a 81,22 m y luz teórica de 3,295 m en la cara de plaza. La discrepancia proyectada del ápice pasa de 117,60 a 7,08 px.
- La [prueba del mobiliario](../Arte/Geometria/control_fuente.json) mantuvo el fondo de cada pieza y ensayó incertidumbre de 10 cm en profundidad y 6 píxeles en imagen. Se desplazó el eje de la fuente de 0,791 a 0,375 m desde el extremo sur del paño y el de la papelera de 2,122 a 1,723 m. Las alturas provisionales del extremo del grifo y del borde de la papelera pasan de 0,677 y 1,076 m a 0,899 y 1,312 m, respectivamente. La posición de ensayo de la fuente dista **2,497 m** del nodo OSM 2961982964. Es una discrepancia por resolver in situ.
- En el [control de diez detalles](../Arte/Geometria/control_umbrales.json), el error del grifo pasa de 45,72 a 3,83 px y el de la papelera de 47,83 a 10,33 px. La mediana de los diez rasgos es de 5,58 px. El máximo de 16,13 px corresponde al arranque norte del arco bajo. El modelo y los controles usan la misma imagen. La comprobación no valida precisión en profundidad, altura real de paso ni un error en metros. Se conservan las incertidumbres en ambos lados del arco.

### Sección y colisión de laboratorio

Se ha conservado el eje original con todos sus vértices. La trayectoria alternativa es una maniobra dentro del mismo espacio urbano. En la escena 02 se mantiene un ensayo de envolvente rectangular separado del volumen de referencia y de la visual arquitectónica. Los [resultados geométricos](../Arte/Geometria/control_paso.json) y la [serie de puntos cada 2,5 cm](../Arte/Geometria/Paso.csv) distinguen ambos casos.

| Magnitud | Eje OSM del visor | Marcha experimental |
|---|---:|---:|
| Ruta completa en planta | 187,021 m | 187,648 m |
| Tramo entre los dos enlaces | 15,116 m | 15,743 m |
| Tramo bajo la huella | 5,345 m | 5,428 m |
| Longitud que entra en el apoyo de colisión | 5,345 m | 0 m |
| Mínimo horizontal hasta apoyos visuales | 0,376 m | 1,415 m |

- El tramo de OSM 31729919 entre (5,81, 73,61) y (−3,83, 76,62) sirve de referencia de orientación. El centro de la caja se desplaza 1,13 m a la izquierda según se camina hacia el museo. El eje original llega a entrar 8 cm en la jamba norte de colisión. Es incompatible con el paso por esa línea exacta, aunque el arco visible permita ver a través.
- La marcha sustituye localmente el vértice (−3,83, 76,62) por los dos centros (1,902435, 73,646297) y (−3,278789, 75,264086). Después vuelve al eje. El suelo en esos centros queda a 77,315 y 78,085 m locales. La caja conserva 2,10 m de anchura y un techo horizontal a Z 80,48 m. Se calculó la cota más alta del terreno en todos los triángulos recortados por su proyección. La altura mínima resultante es **2,386 m**.
- La holgura XY continua hasta las jambas es de 0,945 m y la del mobiliario y el muro, 0,980 m. Descontados los radios individuales del controlador, la holgura menor es de 0,670 m para Elvira y 0,375 m para la mula. Estas medidas se refieren a discos por separado. La prueba dinámica de la recua y de la cámara corresponde al prototipo jugable.
- [Gálibo del GLB](../Arte/Geometria/galibo_ensayo.json) tras importarlo en Blender. Ninguno de los 422 rayos horizontales de ensayo tropezó con las bocas. Se lanzaron 8.643 rayos verticales. La cota menor del intradós muestreado fue 80,754 m, 0,274 m sobre la caja. En el conjunto de la escena, 633 posiciones de la variante se ensayaron a seis alturas. No se detectaron bloqueos verticales por debajo de 2,10 m.
- La revisión de Unreal detectó un solape de 0,11575 m² al triangular la tapa del apoyo norte en torno a un vértice cóncavo. Se corrigió el origen del abanico superior e inferior. En el [control de tapas](../Arte/Geometria/control_tapas.json) quedan 50 triángulos, 75 aristas pareadas, áreas positivas en el sentido de cada tapa y diferencia de área inferior a 0,000001 m². Los perímetros, las bocas y las posiciones de ensayo no cambiaron al resolver el solape.

## Modelos y referencias por lugar

Todos los modelos de taller conservan la unidad de un metro, normales, color de vértice, UV métricas y referencia de origen. Se exportan solo las piezas estudiadas. La luz y el suelo gris de fondo se excluyen del GLB. Los alzados superpuestos no abren accesos a interiores. Las medidas en este apartado se refieren al modelo o a la fuente indicada. Cada fachada debe comprobarse en calle.

### Plaza del Trigo

La [cárcel](../Arte/Geometria/Carcel_ensayo.json) ocupa paños de 0541, 0542 y 0539. Se conservaron los tres cuerpos y se añadieron los detalles observables de fachada, el quiebro, las rejas, el arco de descarga, una inscripción pública simplificada y los huecos altos. Se omitieron las jardineras exentas de la vista de 2016, cuya posición y permanencia no se han confirmado. El [ajuste de imagen](../Arte/Geometria/control_carcel.json) utiliza 11 puntos a 1280 × 960 px. La mediana de los residuos es 7,87 px y el máximo, 32,67 px. Se registran [28 rasgos](../Arte/Geometria/Carcel.csv) y 96 observaciones de aleros de 2025 en cinco tramos.

La casa consistorial de 0551 y la esquina de España 25 con Trigo 8 se estudian en [Referencias](../Arte/Referencias/LEEME.md). Los paños de Trigo 2 y 9 se incluyen en [Sur](../Arte/Trigo/Sur_ensayo.json). [Oeste](../Arte/Trigo/Oeste_ensayo.json) recoge el 3 y el 4 con los distintos niveles, el toldo, la placa y las acometidas. La meseta de acceso al 3 se estima a 79,169 m locales. La continuidad de la escalera y la barandilla sigue en estudio.

**Casa Consistorial.** El [control de fachada](../Arte/Referencias/Optica551/LEEME.md) usa la toma de Rastrojo del 11/10/2025 y el vuelo del 13/09/2025. En la [vista C76 de Blender](../Arte/Geometria/Capturas/Piloto_C76.png), bancos, macetas, banderas, balcón e iluminación siguen sus posiciones estimadas. Las plantas, el dibujo de las hojas de puerta, contraventanas, juntas, cableado y textura de revoco aún difieren de la [fotografía de control](../Arte/Referencias/Fotografias/casa.jpg). Los elementos heráldicos tienen lectura simplificada.

**Cambio de cubierta en Trigo 5.** La parte 0543 figura con tres plantas en la base. Se distingue una cubierta continua en julio de 2023. El vuelo de septiembre de 2025 contradice esa lectura. En 44,15 m² de huella hay 171 retornos, entre ellos 33 de suelo y 57 de edificio. A un metro hacia dentro quedan 19,20 m² y 58 retornos, de los que 16 son de suelo y ninguno de edificio. Ninguno supera en 3 m la rasante en este interior. Las partes vecinas 0541, 0544 y 0545 sí conservan retornos de edificio en la misma prueba. El [estudio de cambio](../Arte/Geometria/Techos/control_543.json) justifica ensayar medianeras y superficie irregular manteniendo cierre de colisión. Se dejan pendientes los tres segmentos exteriores 004 a 006. Se desconoce la ocupación actual.

![Contraste entre vuelos en Trigo 5](../Arte/Geometria/Capturas/Atlas_543_doble.png)

### Plaza de España

#### La antigua cárcel desde la plaza

Desde el tramo del reloj de sol hasta la Casa del Regidor se han revisado conjuntamente los cinco paños 029 a 033 de 0542. El [control de variantes](../Arte/Geometria/Planeamiento/LEEME.md) separa las lecturas históricas, los paños de cubierta del vuelo de 2025 y la reposición del gnomon documentada el 13/01/2026. El modelo de calle enlaza los archivos de [Castillo](../Arte/Geometria/Castillo_ensayo.json), [Cárcel](../Arte/Geometria/Carcel_ensayo.json) y [Encuentro](../Arte/Referencias/Encuentro_ensayo.json). Sustituir solo uno de los archivos anteriores puede dejar hileras de teja duplicadas. Las huellas de colisión se mantienen.

En [C84](../Arte/Geometria/Capturas/Piloto_C84.png), una lente muy angular permite encuadrar el alzado en el espacio estrecho de la calle. Las seis ventanas se ajustan con lecturas aparentes de tres años. La diferencia mediana de proyección con la imagen de 2025 baja de 56,32 a 18,05 px en el ajuste conjunto, con una incertidumbre horizontal de más de un metro entre dos estimaciones del primer eje. [C85](../Arte/Geometria/Capturas/Piloto_C85.png) muestra la [continuidad de la bajante](../Arte/Geometria/Planeamiento/Alero31.json) tras reducir el saliente de la moldura. La fijación de los [cuatro extremos de cable](../Arte/Geometria/Planeamiento/Control_cables.json), los cercos, rótulos omitidos, profundidad y acabados siguen pendientes de campo.

**Mampostería clara** usa los [mapas de junta enrasada](../Arte/Luz/Caliza/Enrasada.json) en los tres lotes. La UV continúa la abscisa del paño 030 y la cota Z local menos 80 m en Blender. Los mapas se interpretan en lineal con repetición de 3 m, multiplicador 1,12 y relieve de iluminación de 8 mm. El [control del montaje](../Arte/Geometria/control_montaje.json) registra las huellas SHA-256 de los mapas después de empaquetarlos. Las torres conservan el acabado de mayor relieve.

#### Castillo y Casa del Regidor

El [estudio del Castillo](../Arte/Geometria/Castillo_ensayo.json) sustituye 0540 en la capa de ensayo. Mantiene 0539 y 0542, con detalles de fachada y un cuerpo alto de cubierta. La anchura frontal de 9,938 m procede de la arista de la huella. La [lectura del alzado](../Arte/Referencias/Castillo.csv) y la [prueba de silueta](../Arte/Referencias/Silueta.csv) permitieron estimar huecos y volúmenes del reloj, campanas, cruz, escudo y nido. El [primer modelo de control](../Arte/Geometria/Castillo/Control.blend) y su [GLB](../Arte/Geometria/Castillo/Control.glb) se conservan para comparar los dos estudios con la misma óptica.

![Desde la plaza, modelo activo a la altura de los ojos de un peatón](../Arte/Geometria/Capturas/Piloto_C100.png)

La [comparación de las dos espadañas](../Arte/Geometria/Castillo/Mirada/Comparar.html) permite pasar de la foto de 2025 a la maqueta y comparar el remate de las dos versiones desde tres puntos. La [captura con descentrado de cámara](../Arte/Geometria/Capturas/Castillo_Conjunto_2025.png) pertenece al estudio anterior.

En el [estudio de la puerta de Plaza de España 1](../Arte/Geometria/Castillo/Portal1/LEEME.md) se cotejan dos vistas de 2025 y diez renders aislados de Blender. La **C108** mira hacia el dintel y la placa con el 1. La **C109** mira al nombre de la Plaza del Trigo en la esquina. La separación en planta entre el punto de dirección DGC de Plaza de España 1 y el centro de la placa es de 2,783 m. Se conserva la dirección oficial y se representa por separado la señal observada. En la esfera hay cuatro trazos en la posición de las cuatro. La tipografía y los salientes siguen siendo interpretativos.

La [comparación de la puerta](../Arte/Geometria/Castillo/Carpinteria/Comparar.html) alterna la madera anterior y la actual. Se incorporó el despiece de dos hojas con cuatro columnas y ocho filas por hoja, y cuatro juntas documentadas del zócalo. En la [vista de reserva de 2016](../Arte/Geometria/Castillo/Carpinteria/Reserva.json), la diferencia de paso estimado en la hoja izquierda bajó de 28,19 a 4,70 mm en horizontal. En la franja visible de ambas hojas bajó de 71,50 a 15,96 mm en vertical. Las medidas se refieren a repeticiones del dibujo sobre el hueco supuesto. Los [puntos del zócalo](../Arte/Geometria/Castillo/Carpinteria/LEEME.md) conservan residuos de 8,71 y 6,47 cm a la izquierda tras el ajuste a la jamba. Los [tendidos de prueba](../Arte/Geometria/Castillo/Carpinteria/Tendidos/LEEME.md) quedan fuera del juego por las dudas sobre sus apoyos y alturas.

| [C108 · Portada](../Arte/Geometria/Capturas/Piloto_C108.png) | [C109 · Nombre de calle](../Arte/Geometria/Capturas/Piloto_C109.png) |
|---|---|
| ![Placa del 1 a la izquierda exterior del dintel](../Arte/Geometria/Capturas/Piloto_C108.png) | ![Plaza del Trigo en el retorno](../Arte/Geometria/Capturas/Piloto_C109.png) |

En los tres contornos de torre se ajustaron círculos de referencia y se cotejaron los retornos de 2025. En la banda local de 90 a 99 m, los percentiles 98 de la planta completa son 96,204 m, 97,862 m y 95,744 m. Esta medición incluía tejados y partes altas por detrás de los tambores. La [lectura separada de las coronaciones](../Arte/Geometria/Castillo/control_niveles.json) aísla los arcos exteriores y conserva el conjunto previo y los intervalos de selección.

| Tambor en vista de plaza | Radio sobre la huella | Retornos seleccionados | Mediana Z local observada | Nivel base de cresta ensayado |
|---|---:|---:|---:|---:|
| Izquierdo | 1,647 m | 11 | 94,556 m | 94,54 m |
| Central | 2,792 m | 25 | 96,721 m | 96,84 m |
| Derecho | 2,766 m | 7 | 94,068 m | 94,07 m |

El nivel varía a lo largo de los bordes. Se aproximan las lagunas visibles con pequeños rehundidos ciegos. Su profundidad, la fábrica individual y la irregularidad de cada perfil son interpretativas. Las marcas oscuras no permiten afirmar que existan huecos pasantes. Los 18 ecos altos clasificados como edificio junto a la espadaña dan una mediana de 101,678 m. Pueden incluir elementos ligeros y nidos.

El remate del extremo derecho conserva una diferencia importante de nivel con el tambor. Dos máximos a 95,917 y 95,874 m se proyectan más allá de la vertical de ensayo. Para aproximar esa forma se desplaza solo la zona sobre Z 94,06 m, hasta 0,267 m en dirección paralela al alzado. La base, la arista de referencia y la colisión permanecen en la planta del Catastro. El vuelo real de coronación y su continuidad con las piedras en sombra quedan por medir.

La [comprobación de la medianera con 0538](../Arte/Geometria/Castillo/control_retranqueo.json) encontró una banda a dos niveles. En las nueve secciones de un metro, la separación mínima de puntos de la cubierta alta respecto a la arista catastral oscila entre 0,496 y 0,697 m. En la banda se observaron 61 ecos altos con mediana Z 94,98 m. Ocho retornos junto a la arista, en cinco secciones, dieron una mediana de 90,467 m. Se ensaya un retranqueo de 0,45 m de la cubierta superior y se conservan 4,291 m² de la banda inferior. El área total de ambas cubiertas coincide con los 460,122 m² del control y conserva el patio. Siguen sin resolverse todos los encuentros y hay saltos de hasta 2,87 m en la triangulación de partida.

**Tres vistas para una misma maqueta.** El [ajuste de cámaras](../Arte/Geometria/Castillo/control_camaras.json) utiliza las fotografías de 2016, 2018 y 2025 con ancho de 960 px. Se estiman la postura, la focal y los dos descentrados de imagen. Los diez puntos de las galerías se sitúan en próximos planos de cubierta. La mediana de la distancia de proyección al punto observado pasa de 38,5 a 2,7 px en 2016, de 40,5 a 3,8 px en 2018 y de 80,1 a 10,3 px en 2025. Las hipótesis de cámara con centro fijo se incluyen para examinar la fuerte sensibilidad de la profundidad.

| Diferencia vertical del perfil proyectado | Mediana | Percentil 95 | Máximo |
|---|---:|---:|---:|
| Control inicial, 91 muestras de mampostería | 13,974 px | 56,314 px | 63,872 px |
| Revisión, mismas 91 muestras | 4,114 px | 20,034 px | 31,433 px |
| Control inicial, 97 muestras con solapes de espadaña y nido | 14,915 px | 88,485 px | 209,423 px |
| Revisión, mismas 97 muestras | 4,193 px | 26,565 px | 176,482 px |

El [control completo del perfil](../Arte/Geometria/Castillo/control_perfil.json) conserva las 97 lecturas y la diferencia de cada proyección. Seis columnas intersectan la proyección de la espadaña o el nido de una u otra malla. Se muestran por separado porque en esas columnas el primer impacto vertical puede corresponder a un remate distinto. En la vista de 2025 **aumenta el error mediano** de la cresta izquierda de 10,75 a 12,10 px y el del resalte derecho de 17,77 a 22,86 px. Se conserva la geometría acorde con el vuelo y las dos vistas oblicuas de 2016 y 2018. La esquina en sombra, la corrección óptica de la fotografía y los cambios de silueta por recorte influyen en el resultado. Una medición terrestre independiente permitiría resolver la discrepancia. Estas imágenes intervinieron en el ajuste y no sirven como validación externa.

En la [prueba del aparejo](../Arte/Geometria/Castillo/Materiales/Comparar.html) hay seis parejas de vistas con la misma luz y cámara. El [control de juntas y color](../Arte/Geometria/Castillo/Materiales/LEEME.md) reúne 22 franjas observadas en los tres pisos de la casa y 26 ventanas de medición en dos fotografías de 2025. En la sillería, la diferencia media del contraste a 8 cm respecto de los recortes baja de 0,05781 a 0,00437. En los torreones baja de 0,18872 a 0,15578. Las hiladas cortas que giran con la torre siguen siendo una aproximación. La textura periódica simplifica la variación de las juntas y rellenos en altura.

El material **Mampostería · Castillo** conserva el [desarrollo de los seis cuerpos irregulares](../Arte/Geometria/Castillo/control_uv.json). Se mide U a lo largo del contorno con una única costura hacia el fondo y se divide por cuatro. V en glTF es igual a (80 menos la cota local) dividido por cuatro. El percentil 95 de diferencia de longitud en 40.314 aristas dirigidas es 5 mm. La [fábrica de los torreones](../Arte/Geometria/Castillo/Materiales/Torreones/Mapas.json) se repite cada 4 m. La [sillería del Regidor](../Arte/Geometria/Castillo/Materiales/Regidor/Mapas.json) se coloca en un mapa propio de 9,9381 × 10,53 m, sin repetición. Se conservaron los 62.368 triángulos orientados de la revisión del portal. Los dos acabados afectan al sombreado. No se proyectaron fotografías sobre los modelos.

En la variante E, la punta de la cruz entra en el encuadre de 2025 a 8,83 px bajo el borde superior. El [contraste de seis marcas](../Arte/Geometria/Castillo/Mirada/LEEME.md) arroja medianas de 4,36, 4,46 y 5,69 px de distancia en 2016, 2018 y 2025. En la variante G eran de 9,56, 10,26 y 11,46 px. Con la altura fija del caminante empeora la lectura de 2016. La [vista C18](../Arte/Geometria/Capturas/Piloto_C18.png) y [tres contrastes a pie de plaza](../Arte/Geometria/Castillo/Mirada/Corona/Escena.json) mantienen los encuadres de recorrido. En la unión de 0540 con 0542 se ensayan dos cajas y una placa vertical recogidas en el [contraste de la bajante izquierda](../Arte/Referencias/Contraste_F01.json). Su posición en profundidad requiere otra toma. El reloj, las ménsulas, el escudo, la espadaña y la textura de las piedras continúan como aproximaciones de taller.

En los [cortes de la primera revisión](../Arte/Geometria/Castillo/control_previo_secciones.json) aparecieron 64 secciones anómalas de 853 en los cierres de coronación. Se corrigieron los abanicos de los bordes cóncavos, se amplió la unión del resalte y se redujo la rugosidad de las zonas estrechas. En la [segunda prueba](../Arte/Geometria/Castillo/control_secciones.json), las 852 secciones cada 5 cm tienen contornos simples y cerrados. El número de secciones depende de la altura efectiva de cada sólido. La prueba comprueba cada sólido por separado. Quedan encuentros entre cuerpos distintos que revisar.

Se utilizaron como referencia [Benjamín Núñez González, 02/07/2016](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonzalez,_Sep%C3%BAlveda,_2016_02.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), [Jose Luis Cernadas Iglesias, 01/04/2018](https://commons.wikimedia.org/wiki/File:5810-Sepulveda_(Segovia).jpg), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), y las vistas [del Castillo](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg) y [de la Casa del Regidor](https://commons.wikimedia.org/wiki/File:Fachada_de_la_Casa_del_Regidor,_Sep%C3%BAlveda.jpg), de Jl FilpoC, 18/02/2025, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Las capturas interpretativas de estas cámaras se ofrecen bajo esta última licencia. Se han aproximado encuadres y geometría sin incorporar personas ni matrículas. Las inscripciones de la Casa del Regidor se detallan en [el estudio del portal](../Arte/Geometria/Castillo/Portal1/LEEME.md).

#### Frente norte y otros paños de la plaza

El [paño norte](../Arte/Geometria/Norte_ensayo.json) sustituye 0817 y 0819 y abarca 11,55 m de frente. Tres huecos de planta baja y tres plantas con tres balconeras cada una se leen en la toma de 2012. La [segunda lectura de 2016](../Arte/Geometria/control_norte_2016.json) compara nueve centros sobre el mismo plano supuesto. La mediana es 14,83 px o 0,470 m sobre el plano, con máximo de 0,947 m. **Los nueve puntos exceden 0,15 m.** Esta discrepancia impide dar por válida la posición de los huecos. La concordancia de cubierta de 2025 carece de valor probatorio para las ventanas.

En el retorno de la torre derecha, dos caras coincidían en el plano de F0539-00-009 y daban un moteado. El primer control separó 18 mm la cara auxiliar. En la revisión se rehízo el cambio de plano entre 0539 y 0540 sobre el soporte conservado. Un relieve superficial describe la fábrica visible en 2025. Enfrente, el [farol de 0817](../Arte/Geometria/control_aplique.json) queda a 0,48 m de la esquina de fachada en dirección al este y a 1 m del plano, con centro a Z local 85,12 m. La primera proyección deja una diferencia de 0,12 px. El [contraste de tres fotografías](../Arte/Referencias/Contraste_mobiliario.json) sitúa la intersección estimada a 0,445 m de esa hipótesis. Es una muestra de la sensibilidad de la profundidad a la óptica y al lugar de toma.

Las restantes aproximaciones de plaza se detallan en el [catálogo de alzados](../Arte/Referencias/LEEME.md). El [registro de los soportales de los números 5 a 7](../Arte/Referencias/Soportales_sin_suelo_observado.json) cubre 64,042 m² y 257 nodos interpolados sin retornos de suelo. El rayado rosa del Atlas señala estas zonas. En los primeros números se ha ensayado un vuelo de 2,38 m. Faltan posición de los soportes, cota de los fondos y continuidad peatonal. En la vista P26p publicada el 13 de febrero de 2026 antes del cierre por obra se ven cuatro contrahuellas junto a una rampa. La [investigación de obras](../Arte/Geometria/Planeamiento/LEEME.md) no acredita la rasante final de este tramo y se evita reconstruirlo a partir de una imagen anterior.

Bajo los [soportales de España](../Arte/Geometria/Portales/Soportales/LEEME.md) se estudiaron los dieciséis apoyos de doce bocas. Diez dejan cruce en la prueba. Los dos arcos de 0829 conservan la colisión de Catastro mientras falte el suelo observado bajo su proyección. En el 19 se añadieron diez volúmenes al fondo para limitar rejería y madera. Los 88 desplazamientos ensayados dieron 80 cruces completos, sin penetración de los cuerpos ni de la cámara. El [control de reapertura](../Arte/Geometria/Portales/Soportales/Extremos_8.json) se complementa con los casos de la mula suelta o al límite de contacto. Se probaron 13.458 parejas y se preservó el estado de misión en la migración del plano 6 al 8.

### Calle de la Barbacana

El [estudio de diez direcciones](../Arte/Geometria/Barbacana/Tramos.csv) abarca trece aristas. La [malla](../Arte/Geometria/Barbacana_ensayo.json) reemplaza nueve partes en el ensayo y mantiene el soporte 0810 del conjunto de cubiertas y parte del retorno de 0585. Son 106 interpretaciones de huecos y arcos distribuidas según el ritmo de cada paño. Se incorporan los tipos de balcón, barandilla, persiana, bajante, farol y tendido que se pudieron reconocer. La [vista frontal del Regidor](../Arte/Referencias/Fotografias/regidor.jpg) de 2025 y el contraste lateral de 2015 permiten ensayar un portal bajo dos balcones en el retorno de 0538 hacia 0539. Falta medir el encuentro de las cubiertas y el quiebro del paso.

En la [prueba inicial](../Arte/Geometria/Planeamiento/Capturas/B1_A.png) y la [actualización C54](../Arte/Geometria/Planeamiento/Capturas/B1_B.png) se mantiene el arco de F0538-00-000. La vista de Barbacana 1 de 13/04/2015 permite completar la sillería, la hilada de resalto, el alféizar y dos registros. El ancho de estudio es 2,27 m en una arista de 3,986 m. El extremo de 1,72 m se conserva neutro junto al paño F0537-00-003, sin inferir otros huecos. Las medidas y la vigencia de los elementos son provisionales. No se colocaron mesas ni rótulos comerciales.

Se ensayaron uno o dos faldones por frente con ajuste robusto y comprobación en cinco bandas sucesivas. De 5.187 observaciones, 4.628 quedaron a menos de 0,25 m del ensayo, frente a 163 del techo de partida. En los primeros 1,25 m de fondo, 594 de 631 quedaron dentro de ese margen. Hay retornos extremos hasta 9,85 m en el conjunto. Los [resultados de los diez paños](../Arte/Geometria/Techos/control_barbacana.json) incluyen la prueba para el 10, cuya geometría conserva el ajuste de Casco. Los errores grandes de los fondos, coronaciones y cuerpos solapados deben permanecer en el control. El [borde de Barbacana](../Arte/Precision/Barbacana/LEEME.md) se evalúa por separado.

#### Contacto con el Teatro y revisión de Barbacana 6

En el borde oriental del Teatro el [lote Ala537](../Arte/Geometria/Ala537_ensayo.json) sustituye la extrusión de 0537 conservando su huella de 111,88 m². Los ecos de cubierta señalan una mediana de 92,797 m locales, 8,781 m por encima del techo de partida. Dos faldones enlazan con 0535 en 14,336 m de medianera. Se revisó la continuidad en 22 vértices y se comprobaron 421 posiciones de apoyo en la base. El [contraste de pulsos](../Arte/Geometria/Planeamiento/Pulsos_537.json) identifica los retornos secundarios bajos. Queda una franja alta incierta en el linde con 0539. En [C77](../Arte/Geometria/Capturas/Piloto_C77.png) se estudia la mampostería superior de F0537-00-002. F0537-00-003 queda neutro. No se asignan nuevos accesos ni se trasladan los huecos del teatro al costado.

La [comparación de Barbacana 6](../Arte/Geometria/Planeamiento/Comparar.html) enfrenta el alzado de ensayo y una lectura alternativa de la ficha 554 del catálogo. La puerta adicional sigue fuera del montaje. Las referencias públicas examinadas no acreditan todavía el estado actual. No cambian el paso ni la colisión.

#### Lectura del arranque y el extremo de 0585

En la primera triangulación aparecía una sucesión de aristas agudas en la base de la rotura. El [ajuste](../Arte/Geometria/Barbacana/control_arranque.json) conserva las 274 caras de terreno, los bordes y los perfiles extremos. Se ajustaron seis posiciones intermedias por sección, con continuidad en la dirección del paño. Se usaron 61 retornos principales y 75 auxiliares seleccionados. Sobre los primeros, la mediana de distancia a la superficie bajó de 0,090 a 0,063 m y el percentil 95 bajó de 0,239 a 0,181 m. En dos puntos la distancia aumentó más de 10 cm. Al reservar siete bandas sucesivas, la mediana fue 0,093 m y el percentil 95 fue 0,248 m. El [control independiente de geometría](../Arte/Geometria/Barbacana/validacion_arranque.json) conserva las pruebas de orientación y margen.

**El paño principal es parte de la muralla.** El [cruce con OpenStreetMap](https://www.openstreetmap.org/way/636250181) y la posición de la coronación respaldan esta identificación. El [cruce parcelario](../Arte/Geometria/Barbacana/control_parcelas.json) evaluó 17.570 parcelas del municipio. Ninguna toca el arranque. Las dos más próximas están a 1,065 y 1,672 m. En [22 perfiles transversales](../Arte/Geometria/Barbacana/Muro/LEEME.md) la distancia de fachada a pie varía de 6,68 a 8,65 m, el desnivel de 9,68 a 10,12 m y el retroceso hasta la coronación de 0,74 a 1,90 m. Se conserva la inclinación medida.

Se alternan 75 ecos altos y 56 bajos en el [estudio de doce remates](../Arte/Precision/Paso591/Merlones/Grupos.json). El duodécimo se limita al final del tramo de apoyo. Un mismo mapa en metros sigue la alineación del muro, los remates y las caras acreditadas del [encuentro con el número 9](../Arte/Geometria/Barbacana/Nueve/LEEME.md). El relieve visual máximo de 58 mm carece de colisión. No se deducen el aparejo de cada hilada, el estado de limpieza, los mechinales ni el drenaje. El [registro de una papelera](../Arte/Geometria/Barbacana/Muro/Papelera.json) cae dentro de la pendiente y requiere posición de campo.

Se mantienen las vistas C86 a C89 para contrastar estos paños. La dirección real de cada placa se distingue de la identificación del edificio en el [censo](../Arte/Geometria/Portales/Censo.csv).

El [remate de 0585](../Arte/Geometria/Techos/control_remate.json) ensaya tres recintos dentro de la planta original de 18,484 m². En 2025 hay quince ecos de edificio en la huella y se concentran en los primeros 2,524 m desde el norte. El cambio entre volumen alto y banda baja se ensaya a 3,575 m. Los datos no fijan su posición entre 2,968 y 4,182 m. Solo el comienzo visible de la fábrica y las tejas tiene detalle de superficie. La parte posterior queda neutra.

En las cámaras C08 y C23, una arista de terreno tapaba parte de la puerta vecina del 9. El [control previo](../Arte/Geometria/rayos_antes.json) detectó el problema en seis rayos de prueba. Se cortaron 14 aristas de gran salto junto al paramento, conservando los 24 vértices de partida y sin alterar cotas a más de 75 cm de esa fachada. En el [segundo control](../Arte/Geometria/rayos_tras_pie0584.json) los rayos alcanzan la fachada o la puerta. El [último control](../Arte/Geometria/rayos_final.json) incluye el remate de 0585 y la revisión del arranque.

#### Dos niveles en la esquina de plaza

En C06 sí hay dos niveles observados. La [lectura de la terraza](../Arte/Geometria/Techos/control_terraza.json) encuentra en el lado de 0817 una mediana de 78,892 m en 19 retornos superiores y de 77,971 m en 13 inferiores. La fotografía exterior de abril de 2015 muestra una terraza con muro, pilares y baranda cruzada. Se ensayan los primeros 10,124 m², con diez observaciones altas dentro y ninguna de la cota baja. La superficie de circulación junto a ese frente se trata en [Pie0817](../Arte/Precision/Terraza/Control.json). Las tres alturas relativas de cierre son 2,4535, 1,94625 y 0,90730 m sobre sus respectivas anclas. Los contornos y las cotas superiores de cierre se conservan al ajustar la superficie.

Se aprecian 42 ecos de 2025 en la zona de la lona. La proyección ensayada pasa de 1,11 a 2,11 m. El percentil 95 del residuo vertical en cinco bandas reservadas es 8,84 cm. La holgura conservadora respecto al tablero cerrado es 2,002 m. El borde inferior de la banda queda a 0,906 m del eje y deja 0,336 m al descontar un radio horizontal de 0,57 m. No hay constancia de acceso público a la plataforma ni de la ubicación actual de las mesas.

![Encuentro entre plataforma y calzada](../Arte/Geometria/Capturas/Piloto_C65.png)

### Santos Justo y Pastor y llegada al museo

La [continuación del Azogue](../Arte/Geometria/Santos_ensayo.json) sustituye 0590 y completa paños observados sobre 0582, 0583 y 0587. En 0583 solo se ensaya una banda alta de 2,65 m desde el testero. En 0590 el vano alto, los balcones en dos planos, los cables, las bajantes y los bancos se han orientado por las distintas vistas. La escalinata se representa con seis frentes aparentes. Falta medirlos. En el techo de 0590 se retienen 1.123 de 1.168 ecos por intervalo de altura. El percentil 95 de los residuos sobre cinco reservas es 0,186 m y el máximo 1,130 m. Sin filtrar hay discrepancias de hasta 7,637 m. Véase el [control de cubiertas](../Arte/Geometria/Techos/control_santos.json).

La franja del muro y jardín tiene 20,180 m² en planta. No aparecen ecos de suelo en su interior. Se acota únicamente el arranque con dos paneles de reja y se mantiene el resto en estudio. El [control de las nueve plantas de mobiliario y zócalo](../Arte/Geometria/control_santos_mobiliario.json) comprueba que no se solapan y que el límite del muro dista 0,846 m del eje. Su fondo, remate, prolongación y la vegetación necesitan verificación. Para el exterior del museo, la torre y los ábsides, consultar [Museo](../Arte/Referencias/Museo_ensayo.json) y su [contraste de imagen](../Arte/Referencias/Museo.csv).


El estudio del [cruce](../Arte/Referencias/Cruce_ensayo.json) añade las fachadas de 0566 y 0570. La parte alta y los retiros laterales requieren otra lectura. En [Alfonso VI 1](../Arte/Geometria/Alfonso_ensayo.json), frente a la llegada de la Barbacana, dos vistas de 2015 permiten reconocer nueve huecos, balcones individuales en la primera planta y un balcón común más alto, persianas, farol y bajantes. La poligonal de dos aristas mide 11,267 m. En el extremo oeste hay retornos de suelo a dos niveles y la puerta queda parcialmente ocultada por vehículos en la fotografía. Se conserva el desnivel. Se desconoce la forma exacta del umbral. El [control de la rasante y la reja](../Arte/Geometria/Portales/Corral/LEEME.md) explica las dos decisiones y conserva las alternativas que se descartaron. Desde [C99](../Arte/Geometria/Capturas/Piloto_C99.png) se distinguen los seis huecos de ensayo del hastial sobre la cubierta vecina, con medidas aún provisionales. La [prueba de unión](../Arte/Referencias/Alfonso/Integracion.json) confirma que el añadido conserva los 39.808 triángulos del modelo de los dos portales.

### Bajada de San Esteban y enlace con la Subida

[Bajada](../Arte/Geometria/Bajada_ensayo.json) reúne 0491 y los alzados de 0492 y 0493. En los dos últimos se conserva la cubierta del conjunto Casco. El paño principal describe siete segmentos con 19,217 m de recorrido. Dos imágenes exteriores del 13 de abril de 2015 permiten estimar los vanos, canes de madera, tendidos, una papelera y una señal circular. El acceso alto se representa con una envolvente inclinada sin contar peldaños. Hay seis retornos entre 79,39 y 79,68 m junto al testero, insuficientes para establecer la sección de la obra.

El [antepecho](../Arte/Geometria/Techos/control_antepecho.json) se estudia con 16 retornos altos. La mediana del residuo de cota frente a la recta estimada es 2,82 cm y el máximo 20,24 cm. Se ensayan solo 13,62 m de recorrido en la dirección de ajuste, con seis apoyos en esa franja y grandes intervalos sin observación. El acabado de piedra y el espesor siguen siendo hipótesis. Se dejan fuera los últimos metros de pretil próximos al paso inferior. Las ocho bases de mobiliario y acceso no intersectan las huellas DGC. La distancia mínima en planta a la vía 1080409811 es 0,612 m y a la escalera 292662910, 0,909 m.

**La rasante bajo la carretera es desconocida.** La senda 1080409811 llega al túnel 1080409812. Se conserva la referencia de OSM sin abrir el túnel. A la altura del número 4 no hay observaciones suficientes bajo el borde del viario. El brazo y el farol que se veían en 2015 se probaron en Blender sobre esa superficie interpolada. Resultaron 12 interferencias en 580 muestras. El [control previo](../Arte/Geometria/Techos/control_farol_previo.json) conserva las coordenadas del primer encuentro. La instalación queda en la colección oculta 03 de [Bajada_ensayo.blend](../Arte/Geometria/Bajada_ensayo.blend), con solo el anclaje en la exportación. La prueba se repitió sin impactos verticales hasta 2,13 m, con una distancia espacial mínima de 0,484 m al alero del rellano. Esta prueba no avala la rasante, el tránsito de una mula ni la existencia de paso libre al otro lado. La ficha de campo F0491-00-002 recoge la medición pendiente.

Se volvió a los dos ficheros LAZ y a los ejes OSM para comprobar qué nivel capta el vuelo. Se ajustó un plano a 87 ecos de suelo de Los Fueros alejados de la proyección del túnel. En el cruce hay 28 retornos válidos, 27 de clase suelo. Todos se sitúan a menos de 10,2 cm de ese plano. Incluso los diez ecos que llegaron después del primero pertenecen a la franja de la carretera. En los últimos 0,89 m del eje del túnel aparecen diez muestras que quedan más de 1 m por debajo del plano prolongado. Solo dos son de clase suelo, con Z local 71,163 y 70,981 m. Este indicio de desnivel al sur, junto a 0457, deja sin resolver el interior. El [control directo de los retornos](../Arte/Geometria/Bajada/control_ecos.json) y el [corte en bandas](../Arte/Geometria/Bajada/Bandas.csv) no dependen de la superficie interpolada.

En el [enlace de la Subida](../Arte/Subida/LEEME.md) se estudian los paños de Fernán González 1 y 3 en 0509 y 0508, y la fachada del Teatro Bretón en 0535. El cuerpo 0534 se aprecia elevado. El vano se mantiene sin conexión navegable. En el codo se conserva el frente partido de 0530, la torre 0531, el pretil y el árbol. Los niveles se contrastan con los controles de superficie. Los pasos bajo vuelo y los tramos laterales exigen prueba de gálibo y conexión independiente.

El [estudio de Eulogio](../Arte/Subida/Eulogio_ensayo.json) reemplaza 0506 y 0507. Se han contrastado diez huecos de dos frentes y el quiebro con cajas. Para evitar una doble cubierta se retira 0507 del lote Casco, lo que elimina 344 triángulos y conserva las restantes filas del control. El retranqueo de la terraza superior se trata en la envolvente visual sin alterar la colisión. Los costados hacia el norte siguen pendientes. C78 muestra el conjunto y C79 el acceso retranqueado.

En el [hastial sur de Fernán González 5](../Arte/Subida/Fernan5_ensayo.json), las aristas F0527-00-002 y F0527-00-003 forman un paño casi continuo. Seis vanos incluyen la puerta del quiebro y un respiradero parcialmente visible. Las partes 0527, 0528 y 0529 conservan su individualidad y se estudian juntas. La cubierta se ajusta al vuelo de 2025 y la dirección secundaria recae sobre la Subida. La cara opuesta no tiene huecos asignados en el ensayo. La vista C80 permite comprobar la interpretación.

La [cámara C83](../Arte/Geometria/Capturas/Piloto_C83.png) retoma el instante PI18 de marcha ascendente de la Subida, PK 36,003 m, sobre el mismo eje y a 1,65 m del suelo. Su campo vertical de 56° da 21,158 mm de focal en el formato de estas capturas. El centro de imagen cae a 7,264 m sobre el empedrado. El [cerramiento](../Arte/Subida/Cierre_ensayo.json) se interpreta a partir del lindero de la parcela, entre el vértice 12 de 0506 y el 4 de 0507. Se ocultan al caminante las aristas 000–002 de 0506 y 002–003 de 0507. La malla de [recinto](../Arte/Subida/Frentes/Bordes/Recinto.json) permite estudiar esa separación. El material inferior sigue pendiente de identificación. El cierre se trata como objeto exterior independiente en el cómputo de paños y se excluye la propuesta de patio.

Los [doce cuerpos de fondo](../Arte/Referencias/Fondo_ensayo.json) resuelven faldones y paredes con el vuelo de 2025, sin abrir vanos. Las [tres partes de Ladera](../Arte/Referencias/Ladera_ensayo.json) sí cuentan con información sobre los alzados de Los Fueros, a partir de [Michael Jean, «Sepúlveda, Segovia»](https://commons.wikimedia.org/wiki/File:Sep%C3%BAlveda,_Segovia.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), foto publicada en 2013 sin fecha de captura, contraste de planeamiento y LiDAR de 2025. La [lectura de 101 secciones](../Arte/Geometria/Portales/Ladera/Perfil.html) muestra la discontinuidad visible en el pie occidental de 0490. El vuelo deja allí una zona sin observación de calle. Se conservan dos [hipótesis independientes](../Arte/Geometria/Portales/Ladera/LEEME.md) para el seguimiento, sin aplicarlas a la escena.

El [control de la Bajada](../Arte/Geometria/Bajada/Anclajes/LEEME.md) ensaya tres barras apoyadas en el pasamanos y un aplique entre balconeras de 0491. Se mantienen 22.044 triángulos en común con el estado previo. No se abre el paso cubierto inferior ni se coloca el farol suspendido cuya cota se desconoce.

## Cubiertas y criterio de selección

Para el [conjunto de cubiertas](../Arte/Geometria/Techos/Casco_2025.glb) se evaluaron las 284 partes con centroide en el círculo de 130 m. Se usaron las huellas exteriores e interiores sin fusionarlas y retornos de edificio de 2025. La triangulación respeta el contorno e inserta vértices comunes al subdividir lados. La elevación de cada vértice se estima por plano robusto local. Se retuvo una quinta parte de las muestras del mismo vuelo para comprobar la cubierta interpolada. Los motivos de exclusión se conservan en el [control por pieza](../Arte/Geometria/Techos/control.csv). Los planos simples con apoyo suficiente, las piezas singulares y la ausencia de ecos se tratan por separado.

| Resultado sobre 5.400 retornos retenidos | Mediana absoluta | Percentil 95 | Máximo |
|---|---:|---:|---:|
| Techo de partida de las partes seleccionadas | 1,852 m | 5,439 m | 8,363 m |
| Cubiertas aceptadas en ensayo | 0,023 m | 0,208 m | 2,455 m |

El [informe de selección](../Arte/Geometria/Techos/revision.json) acepta 98 partes, agrupadas en 30 sectores de 40 m, con 28.516 triángulos. La lista [partes.json](../Arte/Geometria/Techos/partes.json) identifica los cuerpos ocultos en la capa de ensayo. Quedan fuera las interpretaciones específicas de 0507, 0534 y 0829. La reserva se utilizó para seleccionar piezas con apoyo suficiente. Las cifras se refieren a ese subconjunto y a un único vuelo. No constituyen una validación independiente de las cubiertas, mucho menos del estado de las fachadas.

En el [contraste de cubiertas singulares](../Arte/Geometria/Techos/control_conexiones.json) de 0491 y 0556 se ensayaron dos vertientes con bandas de reserva sucesivas. En 0491 el percentil 95 es 0,077 m sobre 227 observaciones filtradas y 3,464 m sobre las 250 sin filtrar. En 0556 es 0,135 m sobre 483 filtradas y 5,108 m sobre las 533 originales. Los extremos pertenecen a distintas alturas y cuerpos contiguos que exigen revisión. El ensayo numérico de 0373 se conserva sin incorporar al escenario por falta de contraste suficiente del paño principal.

## Firmes y objetos aparentes

Las 25 zonas visuales suman **2.357,930 m²** en planta y 28.789 triángulos. Son los [19 polígonos centrales](../Arte/Geometria/firmes.json), la banda ES01, la mancha de jardín J01, los paños LF01 y LF02 y las dos zonas BA01 y BA02. La [malla recortada](../Arte/Geometria/control_pavimento.json) sigue la rasante con una separación visual de 4 mm para evitar parpadeos gráficos. No cambia el apoyo del personaje. El tamaño de piezas y juntas y el acabado son provisionales. El Atlas contiene las huellas de las superficies y los controles de sección.

En la [boca del Azogue](../Arte/Precision/Paso591/Contraste.json), A01 avanza 6,898 m² hasta los pies visibles de la puerta, respetando las huellas de colisión. La [mancha J01](../Arte/Precision/Paso591/J01.json) queda en 211,707 m², sin incorporar la hipótesis de zócalo porque modificaba el giro de cámara. LF01 cubre 54,351 m² de acera y utiliza el desarrollo longitudinal en planta. El [tono LF02](../Arte/Precision/Fueros/LF02.json) se aplica a 29,597 m², [BA01](../Arte/Calzada/BA01.json) a 368,500 m² y [BA02](../Arte/Calzada/BA02.json) a 23,272 m². En estos tres paños se funde el tono hacia el borde en una franja de 55 cm. No se dibujan juntas sin observar.

En [los cuatro pares de Blender](../Arte/Geometria/Calzadas/Comparar.html), la cámara C110 mira las losas de T02 ante la Cárcel. C111, C112 y C113 miran BA01 junto a los números 1, 4 y 12 de la Barbacana. [El control de la proyección](../Arte/Geometria/Calzadas/LEEME.md) comprueba el desarrollo de T02 en planta y el de BA01 siguiendo la curva, con un error máximo inferior a 0,002 píxeles. En 3.880 de los 9.216 rayos de cuadrícula se alcanza la pieza que se compara. La superficie visible, ponderada por la transición al borde, ocupa entre el 29,9 y el 41,7 % del encuadre. Se mantienen los recortes y pendientes.

| Zona | Evidencia y límites |
|---|---|
| Plaza de España | Los seis [paños de plaza](../Arte/Geometria/control_plaza.json) se unen en 904,977 m² sin huecos interiores ni solapamiento. Las bandas P01 y P02 y el cambio de apariencia en P04 a P06 se comparan con [6.259 retornos](../Arte/Referencias/Ajuste_P04.json) de la misma pasada de 2025 y vistas de 2012, 2016 y 2025. El material del borde sur sigue por verificar |
| Plaza del Trigo | El [ajuste](../Arte/Referencias/Ajuste_Trigo.json) de T01 a T03 y P03 usa 4.317 observaciones de intensidad y contraste fotográfico. T01, T02 y T03 conservan un margen mínimo hasta el eje de 1,772, 1,095 y 1,677 m. P03 cruza el eje en la transición a plaza, entre 44,99 y 47,26 m. La banda central oscura queda sin proponer un despiece en el Trigo |
| Barbacana | B01, B03, B04 y B08 solo representan tramos laterales visibles en las fotos de 2015. El margen mínimo al eje varía de 1,775 a 3,567 m. La continuidad del encintado, los vados y sumideros no están comprobados |
| Puerta del Azogue | A01, A02, A03 y A05 se estiman con la [proyección de ocho puntos](../Arte/Geometria/control_umbrales.json) sobre el terreno a partir de la vista de febrero de 2025. Se conservan el paso y las incertidumbres de la bóveda. A04 cubre parte del frente contiguo a 0590 |
| Frente del museo | M01 ocupa 13,83 m², con 0,27 m de separación al conjunto de murete y anexos. No se prolonga la apariencia hasta el interior del pórtico |
| Subida El Salvador | [ES01](../Arte/Subida/firme.json) ocupa 341,077 m² y sigue la rasante del quiebro y el desembarco. El canal de losas, los bordes y la banda de canto se transfieren por [proyección en planta](../Arte/Subida/Frentes/Bordes/Pavimento/Texturas.json). El relieve visual de 18 mm solo interviene en el sombreado. El acabado visual se distingue de los ensayos de sección y de los peldaños por medir |

El [control de las losas de T01](../Arte/Geometria/control_T01.json) reabre la escena y comprueba las tres imágenes empaquetadas de 2.048 × 1.024. Usa color sRGB, rugosidad y altura lineales, con relieve aparente de hasta 6 mm. En la esquina este (40,77, −41,27), las coordenadas UV esperadas son (0,0625, 0,9375). El error máximo de transferencia sobre los 1.969 triángulos es menor de 0,0001 píxeles. De las 326 piezas del [patrón con márgenes](../Arte/Trigo/Firme/Losas.json), 33 tienen ambas juntas observadas. En la hilera a 2,125 m de fachada la diferencia mediana de las siete marcas es 1,129 píxeles y la máxima 4,065. Es una revisión interna del mismo encuadre empleado para el cálculo.

El [control de P01 y P05](../Arte/Geometria/control_P01_P05.json) verifica el encaje de los [módulos de plaza](../Arte/Plaza/Modulos.json). Las tres imágenes de color, rugosidad y altura se guardan una sola vez en la escena. El patrón se repite cada 3,84 × 3,84 m en P01 y cada 3,60 × 3,52 m en P05. El relieve de 7,5 mm solo modifica el sombreado. En los 11.448 vértices de las caras con UV, el mayor error de posición respecto a los ejes especificados es inferior a 0,0005 píxeles de textura. Se ha revisado el [pavimento ante los bancos](../Arte/Geometria/Capturas/Piloto_C81.png), el [encuadre del Castillo](../Arte/Geometria/Capturas/Piloto_C18.png) y la [banda sur](../Arte/Geometria/Capturas/Piloto_C82.png). Quedan por medir las juntas individuales y la continuidad en las zonas cubiertas.

La intensidad del LiDAR depende de la superficie, el ángulo y la adquisición. Permite distinguir cambios de apariencia en un mismo barrido. **No identifica el tipo de piedra ni el estado de conservación.** En el Trigo, la Plaza de España y la Barbacana, OpenStreetMap registra asfalto desde el 27 de enero de 2021. En Santos Justo y Pastor registra pavimento de piezas desde el 8 de diciembre de 2023. Se conserva esa lectura junto a la fotográfica, con fecha. Los paños laterales antiguos y el tipo de calzada de cada vía requieren cotejo de campo.

En la [lectura de la ortofoto](../Arte/Geometria/Lectura_PNOA.csv) se individualizaron **tres vehículos aparentes y doce manchas o copas** en julio de 2023. El [registro](../Arte/Geometria/objetos_pnoa.json) contiene centro local, orientación, dimensiones aparentes, color aproximado, fuente y contraste con huellas y actores. Las manchas contiguas pueden corresponder a más de un árbol, a otro tipo de vegetación o a una sombra parcial. El recuento no determina especie ni número de ejemplares. La ortofoto expedita de 2025 muestra cambios de estacionamiento. La capa de 2023 se desactiva al cambiar de vuelo en el Atlas. Los vehículos y copas de este registro no se convierten en obstáculos permanentes ni se insertan en la escena de arquitectura.

## Comprobaciones del montaje

Se reabrió el archivo de trabajo y se consultaron los triángulos reales de la escena 03 mediante intersecciones de rayos y búsquedas de superficie próxima. Los resultados son autocomprobaciones de los recursos estáticos. No incluyen personajes en movimiento, animación ni los filtros de colisión del juego.

| Prueba | Resultado | Límite |
|---|---|---|
| [Transferencia de alzados](../Arte/Geometria/control_glb.json) | 49 GLB singulares, 231 primitivas, 1.068.102 triángulos. Se compararon 2.078.634 vértices reimportados con las fuentes de Blender | El control de posición no certifica el estado físico de la calle |
| Distribución de las 1.123 partes | 83 cuerpos con estudio específico, 98 con cubiertas de Casco y 942 neutros, varios con detalle superficial añadido | Se ocultan las partes sustituidas solo en la escena de ensayo |
| Apoyos de Casco | 25.189 muestras, ninguna separación superior a 3 cm ni ausencia de intersección | La prueba sigue los lados a 5 mm hacia el interior |
| Arranques neutros ajustados | 9.431 muestras sobre 36 partes, sin incidencias | Las otras siete propuestas de ajuste se omiten porque disponen de modelo específico |
| [Apoyo de los cuerpos de detalle](../Arte/Geometria/control_montaje.json) | 26.304 muestras en los perímetros. Se conservaron los cuatro casos singulares indicados debajo | Separación entre muestras de hasta 11,5 cm. El vuelo o hueco real puede ser intencionado |
| Firmes | En los 18.459 vértices de las capas de apariencia se comprobó una separación de 3,8 a 4,2 mm respecto al suelo | Solo presentación |
| Recorridos | 2.077 estaciones en seis ejes. Error máximo de cota frente al CSV de 0,07 mm. Ningún obstáculo sobre el centro entre 3 cm y 1,99 m de altura | La distancia al costado del Teatro es insuficiente en el extremo de la Subida. En el Azogue, el eje OSM intercepta la colisión del laboratorio |

En 0506 faltan 53 de 566 impactos. Son las 6, 36 y 11 muestras de las aristas 010, 011 y 012, que bordean la terraza de 3,773 m². Se conserva la huella de colisión completa. En 0534 hay 45 de 141 muestras con separación de más de 3 cm, hasta 2,916 m. En 0829 son 88 de 178, hasta 6,379 m. Corresponden al vuelo del Teatro y a los soportales. En 0543 faltan impactos en 109 de 288 rayos sobre el solar sin cubierta continua observada en septiembre de 2025. En estos recintos faltan mediciones de apoyo, posibles accesos y gálibos. Se mantienen los cuatro avisos.

En [el control de los límites de paso](../Arte/Geometria/Portales/Revision/Prismas.json) se recorta cada triángulo contra los planos verticales de cada una de las 58 envolventes convexas. Esto permite comprobar también las caras que cruzan el límite entre tramos. La malla de [Margen](../Arte/Subida/Margen_ensayo.json) queda de 0,994 a 1,656 mm por debajo de los techos de sus 43 prismas. El desfase de las coronaciones de [Curva](../Arte/Referencias/Curva_ensayo.json) y [Peana](../Arte/Referencias/Peana_ensayo.json) se mantiene dentro de 0,001 mm en los 14 prismas del primero y el prisma único del segundo. Son diferencias entre recursos del proyecto, independientes de la incertidumbre de la observación.

El [ramaje del nuevo tramo de la Subida](../Arte/Geometria/control_ramaje_margen.json) se incorpora aparte del murete a la escena 03. Está formado por 60.724 vértices y 59.764 triángulos de madera, follaje y relleno, con máscara de 256 × 256 empaquetada. El traslado de coordenadas desde el lote de origen da una desviación máxima de 0,004 mm. Las copas son una hipótesis de masa vegetal y quedan fuera de las colisiones.

### Vistas de control

La [revisión óptica](../Arte/Geometria/Portales/Revision/Control.json) confirma los 111 ojos a 1,65 m con un error de transferencia inferior a 0,045 mm. C18 a C25 se ajustaron desde las alturas fijas anteriores conservando su XY, punto de mira y focal. Se desplazó C49 en 1,27 m hacia la calle para evitar que el pretil ocultase el encuadre. C68 cambió 1,5 cm en altura. Los [cuatro encuadres C90 a C93](../Arte/Geometria/Portales/LEEME.md) se reservaron para Los Fueros y la escalinata de Levante. En un muestreo de 221 rayos por cámara en 38 posiciones no se encontraron superficies a menos de 25 cm.

Las cámaras C01 a C16 forman ocho pares de ida y vuelta sobre el eje, cinco de camino al museo y tres en la Subida. Tienen el objetivo de 26 mm, sensor de 36 mm y altura contrastada de 1,65 m respecto al suelo de ensayo. [Camaras.csv](../Arte/Geometria/Camaras.csv) conserva el centro de observación y el punto de mira. C17 ofrece una planta oblicua ortográfica. C18 a C114 se colocan a 1,65 m con focal según el encuadre, salvo C48 y C76, dedicadas a las fotografías de 2025 del Azogue y el Ayuntamiento. C73 y C74 muestran la esquina del Trigo y C75 la rasante en T01. La [proyección C76](../Arte/Geometria/control_C76.json) conserva el encuadre de 1.280 × 721 y el giro de la cámara estimada en [Optica.json](../Arte/Trigo/Firme/Optica.json). El error de transferencia máximo en los diez puntos de prueba es menor de 0,007 px. La altura de la cámara de esta toma, 1,780 m, se calcula sobre la malla de ensayo. C77 mira desde la Barbacana hacia el Teatro.

Las [113 cámaras de perspectiva](../Arte/Geometria/Opticas.json) guardan posición, orientación, focal, centro de imagen y matriz de proyección. Para comprobar la transferencia se proyectaron 565 puntos con dos cálculos. La diferencia máxima fue 0,01014 px. Se estimó la [visibilidad por arista](../Arte/Geometria/Visibilidad.csv) probando cinco posiciones y hasta cinco alturas. La C109 se mide con nueve puntos sobre el soporte de la señal en F0542-00-029. Se exigieron al menos dos puntos visibles y se admitió el espesor de los detalles de primer plano. El [control de visibilidad](../Arte/Geometria/control_visibilidad.json) dio **204 de 269 tramos prioritarios con vista**, incluidos los 136 aproximados. Los 65 restantes requieren otro encuadre o acceso de campo. La aparición de una esquina no garantiza que se vea el frente completo.

El [control del Atlas](../Arte/Geometria/control_atlas.json) en Chromium 156 abarcó los seis perfiles, los dos vuelos, los accesos de detalle, los quince recortes de superficie, la rotura de Barbacana, los enlaces de cámara y la lectura a 390 px de ancho. El [control de Restitución](../Arte/Geometria/control_comparacion.json) comprobó diez marcas, la cortinilla y la lectura en móvil. Ambos terminaron sin errores de ejecución. Las imágenes conservan el estado de cada prueba. Para contrastar de forma homogénea un cambio de material o un lote posterior conviene regenerar las vistas afectadas.

## Reproducir la geometría

Los archivos de referencia permanecen en BaseOriginal. Los programas escriben sus resultados junto al código. Para repetir el proceso sin alterar el conjunto recibido, trabajar sobre una copia completa de Sepulveda y ejecutar desde `Arte/Geometria`. Se usaron Blender 4.3.2 con importador y exportador glTF, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Shapely 2.2.0 y Playwright 1.62.0 con Chromium 156.0.8078.79. Para leer las teselas completas se utilizaron laspy 2.7.0 y lazrs 0.9.0. El cálculo de presencia usa además un compilador C++17 en Linux.

### Comprobar la copia y rehacer el montaje con los recursos entregados

El visor original y el Atlas se abren también directamente en navegador. Las órdenes siguientes incluyen las pruebas de navegación. La elaboración de la maqueta reinicia el archivo de estudio desde la copia y las llamadas posteriores vuelven a incorporar y comprobar el conjunto.

```bash
blender -b Copia.blend --python-exit-code 1 -P medir.py
blender -b Copia.blend --python-exit-code 1 -P contraste.py
python visor.py
python azogue.py
python apoyos.py
python ortofoto.py
python paso.py
python firme.py
python umbrales.py
python inventario.py
python terreno.py
node Jardin/texturas.mjs
node Barbacana/Muro/mapas.mjs
python pavimento.py
python Portales/Revision/recorte_tabicas.py
python Portales/Revision/prismas.py
blender -b Copia.blend --python-exit-code 1 -P maqueta.py
blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P integrar.py
blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P Portales/Revision/tabicas_blender.py
blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P Portales/Revision/tabicas_blender.py -- --solo-verificar
blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P verificar_montaje.py
blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P visibilidad.py
blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P rayos_barbacana.py -- rayos_final
python Presencia/ensayo.py
python Presencia/sectores.py
python Portales/cotejo.py
python atlas.py
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 1 -P Portales/Revision/optica.py
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 1 -P Portales/Revision/frondas.py
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 1 -P Portales/Revision/poniente.py -P Castillo/Mirada/ojos.py -P Castillo/Mirada/escena.py
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 1 -P Portales/Revision/tabicas_vistas.py
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 1 -P miradas_calzada.py -P Calzadas/reapertura.py
python Calzadas/medidas.py
python Calzadas/comparar.py
python Calzadas/prueba_lector.py
python Portales/Soportales/umbral18.py
python Portales/Revision/cotejos.py
python Portales/Revision/comprobar_lectores.py
python Bajada/Anclajes/verificar.py
python Barbacana/Muro/papelera.py
node Barbacana/Muro/Continuidad/lectura.mjs
python prueba_atlas.py
python comparar.py
python prueba_comparacion.py
python vigencia.py
```

### Regenerar capturas

Se pueden indicar varios identificadores después de `--` en la prueba del piloto. Para las ópticas del Azogue y del Ayuntamiento, conservar las dimensiones nativas del encuadre. La escena usa Cycles en CPU y un filtro bilateral en el compositor de Blender. La variable `SUAVIZAR=0` permite evaluar ruido y aristas sin filtro. Para repetir la comparación del Azogue después de cambiar su captura, ejecutar de nuevo `comparar.py` y `prueba_comparacion.py`.

```bash
HILOS=2 PORCENTAJE=65 MUESTRAS=9 blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P render_piloto.py -- C01 C02 C18 C71 C72 C99 C100 C101 C102 C103 C104 C105 C106 C107 C108 C109 C110 C111 C112 C113 C114
HILOS=2 PORCENTAJE=100 MUESTRAS=9 blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P render_piloto.py -- C76
PORCENTAJE=100 MUESTRAS=26 blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P render_piloto.py -- C48
VISTAS=2 MUESTRAS=12 PORCENTAJE=100 blender -b Estudio_Sepulveda.blend --python-exit-code 1 -P Castillo/contrastar.py
```

Para reproducir la comparación de la plaza, consultar [las tres vistas de la espadaña](../Arte/Geometria/Castillo/Mirada/LEEME.md). En [el control del cruce](../Arte/Geometria/Portales/Corral/LEEME.md) se explican la rasante bajo la puerta, el pie de la reja, el lateral y la prueba de movimiento de Alfonso VI 1.

### Repetir los cálculos de nube y fachada

Esta parte se puede omitir si se parte de las tablas, envolventes y mallas incluidas. Para volver a los retornos completos hacen falta las dos teselas originales del LiDAR 2025 y mantener el orden 437-4572, 437-4573. Las variables de la primera línea son ejemplos de ubicaciones locales. El [registro de fuentes](Fuentes.md) identifica la procedencia. Los cálculos de geometría consumen la superficie de 2025, las máscaras de presentación, los seis recortes y las hojas de medidas y posiciones de los restantes equipos. El contraste privado de fotografías de la Sede se registró como observación exterior. Ninguna de esas fotografías se necesita para ejecutar los programas.

```bash
TILE_SUR=/datos/PNOA_2025_437_4572.laz
TILE_NORTE=/datos/PNOA_2025_437_4573.laz
NUBE=/datos/nube.npz
export OPENBLAS_NUM_THREADS=1
python ../Nube/recortar.py "$TILE_SUR" "$TILE_NORTE" "$NUBE"
python Bajada/ecos.py "$TILE_SUR" "$TILE_NORTE"
python Planeamiento/ala537.py "$NUBE"
python Planeamiento/pulsos537.py "$TILE_NORTE"
for prueba in ajustar singulares barbacana santos revisar543 revisar566 terraza remate conexiones antepecho
do
  python "Techos/$prueba.py" "$NUBE" || exit 1
done
python Barbacana/lectura.py
python Barbacana/arranque.py
python Barbacana/validar_arranque.py
python carcel.py "$NUBE"
python contrastar_norte.py
python aplique.py
python restituir.py
python fuente.py
python Castillo/calibrar.py
python Castillo/niveles.py "$NUBE"
python Castillo/retranqueo.py "$NUBE"
```

La comprobación opcional del linde de Barbacana requiere la descarga INSPIRE de parcelas CP del municipio catastral 40227. Puede ejecutarse mediante `python Barbacana/parcelas.py /datos/A.ES.SDGC.CP.40227.zip`. Las descargas de distinta fecha pueden dar resultados diferentes.

Para repetir el modelado por piezas se usa el taller local de Blender. Los programas de Castillo y Cárcel desarrollan las versiones vigentes a partir de los programas históricos en Planeamiento/Control. El programa del Castillo verifica los estudios de la espadaña, las placas, la piedra y la [carpintería](../Arte/Geometria/Castillo/Carpinteria/LEEME.md) antes de instalar el GLB con las superficies del modelo. La llamada de iluminación añade el contexto solo en la fuente de Blender. La prueba de sección compara la geometría recién exportada. Después de sustituir un lote, rehacer el montaje y las capturas afectadas.

```bash
blender -b --factory-startup --python-exit-code 1 -P Planeamiento/modelo_ala.py
for pieza in azogue norte castillo carcel barbacana santos terraza remate alfonso bajada
do
  blender -b --factory-startup --python-exit-code 1 -P "modelo_$pieza.py" || exit 1
done
MUESTRAS=18 blender -b Castillo_ensayo.blend --python-exit-code 1 -P luz_castillo.py
blender -b --factory-startup --python-exit-code 1 -P galibo.py
python Castillo/perfil.py
python Castillo/control_uv.py
python Castillo/secciones.py
python Planeamiento/control_lateral.py
python Planeamiento/control_enrasada.py
python Planeamiento/control_cables.py
python control_santos.py "$NUBE"
```

### Procedencia y alcance de uso

La [tabla de planeamiento](../Arte/Geometria/Planeamiento/Fuentes.csv) indica autoría, fechas y alcance de consulta de los documentos públicos usados para contraste. Los planos y fotografías sujetos a restricciones se consultan únicamente para identificar hechos exteriores, sin reproducir sus imágenes en los modelos ni en la entrega.

Para repetir los cruces de la misión, las mediciones bajo vuelo y la migración de partidas anteriores se necesita el procedimiento de [España 19](../Arte/Geometria/Portales/Soportales/LEEME.md). El panel funciona sin red y consulta exclusivamente geometría y capturas propias.

Conservar los [créditos completos de datos y vistas](Fuentes.md) y el [registro fotográfico](../Arte/Referencias/Fotografias.csv). DGC, Catastro INSPIRE del municipio 40227, transformación sin carácter oficial. Las consultas de imágenes de la Sede se hicieron a partir del campo de enlace de Edificios para conocer hechos exteriores. Se conserva el [aviso de uso](https://www.catastro.hacienda.gob.es/ayuda/avisolegal.htm). Las tablas y modelos no distribuyen fotografías de la Sede, identificadores privados ni reproducciones de sus texturas.

Obra derivada de MDT05 CC BY 4.0 ign.es, PNOA MA 2023, OrtoExpeditaLIDAR2025 y LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Ejes e hitos © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Las fuentes y sus bases se mantienen separadas.
