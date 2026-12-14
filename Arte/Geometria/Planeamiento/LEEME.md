# Lectura del Plan Especial y control de cambios

Consulta del 14 de diciembre de 2026. **[Comparar las dos lecturas de Barbacana 6](Comparar.html)**. La variante B6 de esta carpeta queda separada de la escena, del juego y del cómputo de paños aproximados. No activa un acceso. Las dos imágenes se han creado en Blender.

[Fuentes.csv](Fuentes.csv) identifica 51 fuentes y vías de consulta, con páginas, autoría, fechas, condiciones y sumas SHA-256 cuando se examinó el PDF. [Contraste.csv](Contraste.csv) relaciona 35 paños o zonas con esas claves, registra las discrepancias y propone comprobaciones en calle. Se conserva la numeración del [registro de frentes](../Frentes.csv) y la de los PDF, que puede diferir de la paginación impresa. Coordenadas locales en metros respecto a E 437250, N 4572050 en ETRS89 / UTM 30N y cota 900 m. Una cifra con muchos decimales permite repetir un cálculo. La precisión del levantamiento es menor.

## Comprobaciones prioritarias

### Puerta del Azogue

La memoria ME, pp. 50 y 51, y la ficha arqueológica 4 de AR, pp. 78 y 83, distinguen dos cubos cuadrangulares, dos arranques conservados del arco exterior, **un arco intermedio retranqueado** y una bóveda de cañón en el lado interior. El plano de fachada exterior debe seguir abierto entre los arranques. La identificación del resalte sobre el farol con uno de ellos sigue pendiente. En [Indicios.json](Indicios.json) se estima su posición a partir de la fotografía libre AA25 para facilitar su localización en campo. La relación del lienzo antiguo con San Justo y la calle del Vado admite varias lecturas históricas en ME. Se descarta levantar una muralla siguiendo una de ellas sin constatación material.

CA, ficha 397, p. 264, sitúa la vista junto a Fernán González 8, hoy relacionado con 0583. En el cruce de Direcciones y Edificios de 2026, 0591 comparte inmueble con 0590 en Santos Justo y Pastor 2. Se mantiene la identidad de cada parte del modelo, incluido el apoyo del lado sur en 0583. El documento histórico no aporta escala de sección, anchura, pendiente, retranqueo ni altura libre directamente utilizables.

En el ensayo de 2,10 m de anchura, el centro se desplaza 1,13 m hacia el sur respecto al segmento de referencia. El [Atlas](../Atlas.html) conserva las dos trazas. La línea cartográfica penetra unos 8 cm en la jamba norte de ensayo. La prueba jugable utiliza una línea de marcha independiente por los centros de las bocas.

El tramo de **interpolación nominal mide 6,57 m**. En la banda de 2,10 m, entre las abscisas 1,48 y 8,05 m desde el extremo oriental, sí hay siete retornos de suelo cerca de los extremos, cinco al este y dos al oeste. El mayor intervalo interior sin retornos de clase 2 mide **6,034 m**, entre 1,91765 y 7,95166 m en el recorte original del vuelo. Hay 21 retornos de suelo proyectados dentro de toda la huella 0591, concentrados en la boca occidental. Catorce caen en la caja provisional. El redondeo del visor a centímetros cambia el intervalo a 6,035 m. Faltan nivelación terrestre bajo la bóveda y secciones de ambos arranques.

### Trigo 5, Ayuntamiento y testero occidental de Trigo 2

CA, ficha 377, pp. 235 y 236, documenta en Trigo 5 una casa con tres alturas y 44 m². En julio de 2023 se aprecia cubierta. El 13/09/2025 la ortofoto expedita y el LiDAR indican pérdida de cubierta sobre el interior de 0543. La huella completa de 44,146 m² incluye 171 retornos, de ellos 33 de suelo y 57 de edificio. Al retirar un metro todo el perímetro quedan 19,202 m² y 58 retornos, 16 de suelo y **ninguno de edificio**. El recorte redondeado a centímetros clasifica 15 como suelo en ese núcleo por el cambio de posición respecto al contorno. Aplicando la misma retirada a 0541, 0544 y 0545 resultan 185, 281 y 11 retornos, todos de edificio.

Se conserva el volumen abierto con medianeras provisionales y sin acceso. La referencia arqueológica a la antigua puerta de la Villa concierne al lugar histórico. Ningún expediente consultado precisa la causa o la fecha de la pérdida de cubierta. El bando F24 de 17/10/2024 anuncia un corte por hormigonado sin vincularlo a este inmueble.

En Trigo 1, CA, ficha 381, p. 244, permite identificar los bancos y la franja clara. La vista AY25 del 11/10/2025 permite añadir las dos macetas y contrastar el umbral. El cambio de rasante a 3,6–4,5 m de fachada queda parcialmente fuera de campo. La vista de Trigo 2 de abril de 2015 permite apreciar una banda inclinada y PI-07 carece de indicación suficiente para contar escalones. Los [perfiles de prueba](../../Trigo/Firme/Resultados.json) dan errores de validación muy parecidos con una transición continua y con cuatro saltos. El ensayo conserva la primera. Medir pendientes, juntas y contacto con el umbral antes de definir peldaños.

El testero **F0549-00-001** es visible desde el acceso a la plaza. CA, ficha 380, pp. 241 y 242, indica dos fachadas de mampostería y revoco para Trigo 2. Su vista frontal no permite trasladar huecos al testero. En los primeros 4,90 m de la arista, a menos de 1 m del plano y Z local entre 77,85 y 83,84 m, se obtienen 26 ecos de edificio. El ajuste lineal de distancia a la huella tiene residuo absoluto mediano de 4,2 cm y P90 de 9,7 cm. A Z 80 m, el desfase ajustado en el extremo sur ronda medio metro hacia el interior. El muestreo se concentra al sur y el ajuste cambia al quitar la franja más alta. Se mantiene la huella original y queda pendiente comprobar el contacto con 0548 y la distribución de aberturas.

En el otro extremo de la plaza, consultar [Encuentro y las lecturas alternativas de Trigo 7 y 8](../../Referencias/Trigo7/LEEME.md). En 0542, el reloj de sol de la antigua cárcel podría corresponder al bloque claro junto a la esquina derecha de la vista CT16. La posición de trabajo, X 33,80, Y −32,63 y Z 85,85 m, varía con la perspectiva y el vuelo del bloque. El ancho aparente oscila entre 0,35 y 0,69 m en las pruebas. [Indicios.json](Indicios.json) conserva los supuestos. R25 acredita una autorización de restauración del 21/11/2025 que afecta al reloj, al gnomon y al canalón. Las fichas RS2, RS5 y RS6 de la Asociación de Amigos de los Relojes de Sol ayudan a distinguir el estado de 2018, sin aguja completa, del estado del 23/02/2026, con el gnomon repuesto. La memoria RS26 de 23/02/2026, PDF pp. 6 y 7, confirma que la intervención se ejecutó el 13/01/2026. Indica 12 cm de anclaje, 40 cm de parte saliente y 131° de apertura entre ambas piezas. Con la parte interior horizontal, el ángulo suplementario de 49° es compatible con la lectura fotográfica de RS6. La reposición del canalón se debe comprobar por separado. La vista elevada RSD revela un hueco pequeño y una bajante en el costado de la cárcel. La fecha de captura no está acreditada.

Las fichas de la asociación estiman 78 × 60 × 20 cm para la piedra, situada a unos 8 m en la esquina. La vista RS6 propone una inclinación del gnomon de 48,7° respecto a la horizontal, distinta de los 41,3° teóricos. Se conserva como observación pendiente de medida directa. El borde inferior muestra cifras arábigas en las fotografías de 2018 y 2026, aunque la descripción alude a números romanos. No se proyectaron ni incluyeron las imágenes de la asociación ni las de la memoria de restauración.

### Castillo, Casa del Regidor y Barbacana

CA, fichas 373 y 374, pp. 223–231, documenta tres cuerpos semicilíndricos unidos. El central, de mayor tamaño, lleva espadaña y dos campanas. Las fábricas inferiores se describen con sección algo mayor y piezas más regulares, y constan restos de revestimiento. El frente de la Casa del Regidor presenta sillería y cornisa pétrea. La posición de las lagunas y el cambio de sección requieren medir los laterales. El aviso N13 de 2013 sobre retirada del nido precede a las fotografías de febrero de 2025 que permiten reconocerlo. Se conserva la silueta provisional de 2025.

Se han revisado por separado 13 paños de Barbacana. Las fichas 551–556 permiten comparar los pares 2 a 12. En 8 y 12 consta alero de bocateja y en 2, 4, 6 y 10 cornisa de piedra. Hay diferencias entre los niveles visibles desde esta calle y el recuento catastral de algunas piezas. Las baldosas citadas en la intervención arqueológica de 2007 en el número 2 estaban enterradas. El material superficial actual se debe verificar. La actuación 04 de AR carece de número suficiente para asociarla al 9. Se mantiene pendiente el muro y su enlace con 0585. Las galerías GA, TM, DP y HO no aportaron una nueva vista fechada que resuelva la cara de Barbacana 6. El enlace HV no permitió acceder a la visita.

### De Trigo a la plaza, por la antigua cárcel

[La esquina en vista elevada](../../Referencias/EsquinaCarcel/Vistas/Oblicua_F.png) reúne las partes de tres modelos. El paño 029 está a la izquierda de la Casa del Regidor. El 030 ocupa el retorno hacia los soportales. Los tramos 031 a 033 contienen el portal, el chaflán y el enlace con 0541. Los cinco siguen el perímetro de 0542. En la esquina final se aproxima el pequeño cambio de dirección junto a 0541 con una recta, con 4,5 mm de diferencia en planta. Las huellas de colisión se conservan.

Se preservan los archivos previos a esta revisión en [Control/Castillo.glb](Control/Castillo.glb) y [Control/Carcel.glb](Control/Carcel.glb), con sus fuentes de Blender y los programas de partida. Para comparar, cargar cada par con la pieza de [EsquinaCarcel](../../Referencias/EsquinaCarcel/Contraste.html) correspondiente. **El montaje de ensayo usa los lotes activos de Castillo G, Cárcel F y Encuentro.** La variante G añade cuatro pequeños remates de cable en 029. Para el acabado final se emplea la revisión de [Enrasada](../../Luz/Caliza/Enrasada.json) incluida en la carpeta de luz.

| Estado | Lateral de la Casa del Regidor | Chaflán y bajante | Desde el punto de vista de 2025 |
|---|---|---|---|
| C, cubierta del vuelo y alzado previo | [Paño C](Capturas/Lateral_Pano_C.png) | [Bajante C](Capturas/Lateral_Bajante_C.png) | [Plaza C](Capturas/Lateral_2025_C.png) |
| E, ejes ajustados y juntas profundas | [Paño E](Capturas/Lateral_Pano_E.png) | [Bajante E](Capturas/Lateral_Bajante_E.png) | [Plaza E](Capturas/Lateral_2025_E.png) |
| F, primer ajuste de junta clara | [Paño F](Capturas/Lateral_Pano_F.png) | [Bajante F](Capturas/Lateral_Bajante_F.png) | [Plaza F](Capturas/Lateral_2025_F.png) |
| Montaje vigente con nuevo mapa de color | [C84](../Capturas/Piloto_C84.png) | [C85](../Capturas/Piloto_C85.png) | [Plaza de 2025](../Capturas/Castillo_Conjunto_2025.png) |

Las [poses de los pares de control](Camaras_laterales.json) se conservan para repetir las comparaciones. Las tres primeras filas usan el mismo encuadre por columna y el 75 % de las dimensiones nativas. La última fila usa el formato del Atlas en C84 y C85 y la resolución completa en el contraste con 2025.

#### Contraste de los seis huecos superiores de 029

[Frente29.json](Frente29.json) recoge el ajuste. En la proyección inicial de 2025 se emplean cuatro puntos próximos a las bajantes y un plano vertical. El ajuste posterior utiliza las lecturas compatibles de las tres vistas. Se han probado 144 conjuntos de anclas y cotas. En la alternativa de 2016 y 2018, la abscisa del primer eje cambia más de un metro respecto de la estimación de 2025. En el ensayo se adoptan 3,60, 6,48 y 9,10 m desde la unión con 030, con los centros a Z local 84,04 y 86,59 m. La medida del hueco, sus jambas y la posición del eje izquierdo son prioritarias en la inspección de campo.

| Vista escalada a 960 px de ancho | Centros utilizados | Error mediano previo | Error mediano del ajuste | Máximo nuevo |
|---|---:|---:|---:|---:|
| CF16, 02/07/2016 | 3 | 19,35 px | 2,78 px | 3,09 px |
| CF18, 01/04/2018 | 6 | 32,68 px | 5,91 px | 10,06 px |
| CF25, 18/02/2025 | 6 | 56,32 px | 18,05 px | 26,99 px |

Los mismos centros participan en la estimación. Este control interno cuantifica el ajuste de imagen y mantiene pendiente la comprobación topográfica del alzado. Se conservan el número de huecos y las dos toldos plegados que se ven en 2025. Los rótulos, el interior y el contenido de los escaparates quedan fuera del modelo.

La [prueba de 029](Verificacion_29G.json) conserva las 51.660 caras comunes con C y compara el paño en 24.820 puntos de una proyección perpendicular. Todos dan superficie en la banda comprobada. Las 72 caras que se añaden entre [F](Capturas/Lateral_Cable_F.png) y [G](Capturas/Lateral_Cable_G.png) llevan los cuatro extremos hasta la fábrica. El [control de sólido](Control_cables.json) comprueba contacto real en la malla con ambos cuerpos y al menos 19,6 mm de separación conservadora a los tubos. La sujeción física del cable no se conoce.

#### Quiebro de la bajante y alero

En 032 se cambió el saliente de once piezas de piedra y del remate. El [ensayo](Alero31.json) recorre la bajante en pasos de 5 mm entre Z 80,63 y 82,04 m. En C la moldura tapaba 80 de 283 muestras en la vista normal y 78 en la pose de la foto CT16. Las dos vistas de F devuelven 283 impactos de metal. El margen nominal entre cilindro y moldura es 11,38 mm. El ajuste permite representar la continuidad visible. No acredita la profundidad exacta de la talla.

El canalón de 029 sigue el [ajuste de cubierta](../../Referencias/EsquinaCarcel/Ajuste_542.json) de 2025. Su eje sube de Z 87,80 a 87,851 m en la longitud del frente. Se retiraron 49 remates de teja de esa cara y 78 de 031 a 033 para evitar duplicar la cubierta de Encuentro. La franja de 0541 se conserva. El original de colores y la [prueba de UV](Control_enrasada.json) documentan la primera propuesta de junta clara. La base es un desarrollo continuo U en metros, con origen de referencia local en 030. En Blender, V es Z menos 80 m. El archivo glTF emplea 81 menos Z. La comprobación de la coordenada longitudinal sobre los planos exteriores da un desvío de cálculo inferior a 0,004 mm. La precisión de las piezas físicas es desconocida.

Las vistas [CF16](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonzalez,_Sep%C3%BAlveda,_2016_02.jpg) y [CT16](https://commons.wikimedia.org/wiki/File:Vieja_c%C3%A1rcel_de_Sep%C3%BAlveda,_Segovia,_Espa%C3%B1a,_2016_33.jpg) son de Benjamín Núñez González, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [CF18](https://commons.wikimedia.org/wiki/File:5810-Sepulveda_(Segovia).jpg) es de Jose Luis Cernadas Iglesias, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). [CF25](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg) y [CF25B](https://commons.wikimedia.org/wiki/File:Fachada_de_la_Casa_del_Regidor,_Sep%C3%BAlveda.jpg) son de Jl FilpoC, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Las estimaciones fotográficas derivadas se entregan bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Se contrastaron además rasgos del costado con la vista elevada [RSD](https://elpregonerodesepulveda.es/index.php/reloj-de-sol). Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. Se excluyeron las imágenes de la asociación y cualquier plano o fotografía institucional sin autorización de distribución.

**Contraste complementario con la hemeroteca local.** El artículo R26g publicado el 9 de septiembre de 2026 documenta la presentación del reloj del día 22 de agosto. En el costado de F0542-00-030 se reconocen el chaflán, el farol y el hueco menor. El encuadre deja oculta parte de la planta baja. La imagen de R26i, noticia sobre el encendido del 4 de diciembre, corrobora en F0542-00-029 los tres vanos superiores enrejados, los tres de la planta inferior, la baranda, la pendiente del canalón y las bajantes. La fecha de una noticia no establece la fecha en que se tomó la fotografía. Estas observaciones respaldan la interpretación ya ensayada y no autorizan a abrir otros accesos.

Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. [Fichas R26g y R26i](Fuentes.csv). Se conserva solo la lectura de hechos exteriores.

### El flanco del Teatro sobre Barbacana

La [ficha 371 de CA](Fuentes.csv), p. 220, y el [cruce de direcciones](../../Subida/Enlace_direcciones.csv) sitúan 0534 a 0537 en Fernán González 4. La vista DGC del 13/04/2015 de Barbacana 3 permite observar **solo la franja alta** de F0537-00-002 por encima de 0533. Se mantiene la coincidencia en planta con la medianera inferior. La [propuesta integrada en la escena 03](../Ala537_ensayo.json) expresa una fábrica de mampostería, una esquina más clara y el remate oscuro de cubierta. El despiece y la posición exacta del quiebro son provisionales. F0537-00-003 conserva una cara neutra de 2,046 m a la misma altura de envolvente. Faltan vistas útiles para establecer huecos o revestimiento de esa vuelta.

La base catastral mostraba una extrusión hasta Z local 84,016 m. Los 633 retornos de edificio de 2025 en los 111,88 m² de huella dan una cota mediana de 92,797 m. El [ajuste](Control_537.json) retira 9,5 cm de posibles solapes de borde y 60 cm en el contacto meridional de 0539. Las 565 observaciones restantes se dividen en cinco grupos de bloques de 1 m del mismo vuelo. Al reservar cada grupo por turno, el percentil 95 del error absoluto baja de 36,24 cm con una sola vertiente a 8,19 cm con dos. El [faldón](Faldon_537.json) se une a la cubierta de 0535 en 14,336 m. En la banda de 1,65 m adyacente se aplica una transición suave a los cuatro vértices del vecino. La nueva malla comparte la cota interpolada de ese borde en 22 vértices. Este ajuste controla la continuidad del modelo.

| Comprobación en 0537 | Resultado y límite |
|---|---|
| Cota local del faldón | De 91,583 a 94,195 m. La pieza de remate inferior empieza en 91,413 m |
| Encuentro con el suelo | 421 pruebas de apoyo en Blender, sin separación mayor de 3 cm. Se conserva la base a Z 76,418 m |
| [Retornos del mismo pulso](Pulsos_537.json) | Los 557 primeros del área de ajuste quedan a menos de 25 cm del ensayo. Los tres desvíos de más de medio metro en esa área son segundos retornos bajos |
| Encuentro con el Castillo | En la franja excluida hay 23 retornos altos por encima de 94,57 m, hasta 3,21 m sobre la propuesta. Queda por resolver el vuelo de la coronación de 0539. Se mantiene el límite de las dos huellas |
| [Cámara C77](../Capturas/Piloto_C77.png) | Se ven 11 de 15 puntos de contraste a Z local 87,2, 89,2 y 90,95 m. La cámara está a 1,65 m sobre la rasante del ensayo |

La banda se ha añadido al recuento de aproximaciones. En el conjunto de la huella, incluidos los bordes, 599 de 633 retornos quedan a menos de 25 cm del faldón y el percentil 95 alcanza 49,64 cm. El contraste usa el mismo vuelo de partida y no proporciona exactitud exterior. El cuerpo carece de nuevos accesos y la colisión conserva el contorno previo.

## Barbacana 1 y contacto con el Teatro

La [comparación de inicio](Capturas/B1_A.png) y la [actualización de B1](Capturas/B1_B.png) se hicieron en C54, con la misma exposición, lente y altura de 1,65 m. En la esquina hacia el Teatro se mantiene el arco de medio punto y la reja. La vista DG de 13/04/2015 permite reconocer alféizar, carpintería con paños claros, resalto horizontal, sillería, zócalo y dos registros. El despiece y la posición individual son aproximaciones. En F0538-00-000 se estudian los primeros 2,27 m desde (43,41, 5,76) en dirección al Teatro. Quedan neutros los 1,72 m restantes y la cara F0537-00-003. **No se han observado suficientes detalles para definirlos.**

El [control histórico](../Barbacana/Control.glb) mantiene los 55.816 triángulos del primer lote. La [comprobación de B1](Verificacion_B1.json) acredita que esos triángulos y sus atributos se conservan dentro del [lote B1 archivado](../Barbacana/Nueve/Control/Barbacana.glb), idéntico al GLB de [B1](Barbacana1.glb). Se añadieron 1.628 triángulos en el alzado. La cota máxima de saliente es de 18 cm. El rectángulo que contiene los detalles queda a 3,759 m o más del eje OSM 32451172 en planta. [Siete rayos](Control_camara_B1.json) comprueban los planos de carpintería, reja y registros, así como la continuidad de las dos zonas que no se han tocado. El ensayo B1 conserva la colisión catastral y los 104 huecos del lote. La [versión posterior](../Barbacana/Nueve/LEEME.md) mantiene este retorno de la esquina, actualiza el extremo junto al número 9 y añade dos huecos altos.

### Identificación de las superficies desde la calle

El [fotograma 1.350](../../Precision/PieAzogue/f001350.jpg) corresponde a la vuelta por Barbacana antes de incorporar las últimas revisiones. Al [volver a calcular la vista](Encuadres.json) sobre el modelo estático, el paño claro de primer término se identifica como F0537-00-003. Ocupa un 13,96 % de los píxeles de la proyección sin actores. La forma al fondo corresponde al encuentro de la [banda del muro](../../Nube/Borde.json) y el remate de 0585. La muestra (766, 101) coincide con un punto del plano inclinado a Z local 78,492 m. El retorno más próximo del vuelo de 2025, de clase 1, está a 6,4 cm en planta y 2,4 cm por debajo de esa cota. En esta zona próxima al cambio de nivel aparecen varias clases superpuestas. No se asigna un tipo de material al resto del muro a partir de ese punto.

En [C82](../Capturas/Piloto_C82.png), la pequeña elevación entre la acera y la esquina del pórtico pertenece a la rasante. Al fondo aparecen dos puntos de clase 2 en un radio de 1,3 m, a 78,601 y 78,712 m de altura local. La parte anterior, a la sombra, carece de evidencia equivalente. Se mantiene la pendiente como aproximación. Se necesitan perfiles transversales bajo los vuelos.

## La variante B6

La ficha 554 de CA, pp. 382 y 383, permite distinguir una segunda puerta de planta baja a la derecha de la reja en **F0813-00-000**. La observación exterior DG del 14/04/2015 muestra solo un canto en ese lado. La existencia histórica tiene respaldo alto. El eje es probable por el vano superior. Ancho, dintel, carpintería y permanencia actual requieren verificación.

- [Control_B6.json](Control_B6.json) preserva la hipótesis de partida y las huellas digitales. [Barbacana6.json](Barbacana6.json) describe el cambio. La puerta opaca se centra en la abscisa 6,04 m y se prueba con 1,19 m de ancho, dintel a Z 78,88 m, saliente máximo 10,1 cm y el apoyo estimado sobre el suelo del ensayo. La geometría toma proporciones de la puerta izquierda ya modelada.
- Entre Z 75,99 y 79 m, a menos de 75 cm de la fachada, el vuelo solo aporta dos ecos de suelo en 7,64 m de frente. Ninguno cae en la anchura de la segunda puerta. Esta escasez afecta también a los huecos documentados.
- [Barbacana6.blend](Barbacana6.blend) y [Barbacana6.glb](Barbacana6.glb) contienen el lote completo de prueba. Verlos por separado del lote normal evita superficies duplicadas. Las colisiones y la circulación se mantienen. El límite inferior de separación entre la envolvente nueva y el eje 32451172 es 2,297 m. El paso junto a la propia fachada exige un control específico antes de integrar.
- [Verificacion_B6.json](Verificacion_B6.json) comprueba los 55.816 triángulos previos con igualdad de posiciones, normales, color, UV e índices dentro de cada grupo. Se suman 156 triángulos, 36 de piedra y 120 de madera. Hay 55.972 en seis grupos. La [cámara de contraste](Control_camara_B6.json), a 1,65 m de altura, mantiene focal y posición entre [A](Capturas/B6_A.png) y [B](Capturas/B6_B.png). De tres rayos de control cambia el último, que encuentra madera donde antes encontraba piedra.

## Obras y vigencia

1. **Plaza de España, zona del quiosco.** P25 del 09/12/2025 informa de la licitación. P26a del 17/02/2026 anuncia el vallado y P26b del 11/03/2026 confirma labores de pavimentación en curso y un corte de tráfico para el día 16. D26 del 04/11/2026 se refiere al plan comarcal. Se trata el entorno del quiosco como estado previo a obras. [Quiosco_2026.json](Quiosco_2026.json) localiza la hipótesis de mobiliario respecto de los polígonos gráficos P02 y P01, con 1,5964 m² de intersección y 2,6903 m de separación respectivamente. El perímetro real de obra, cotas y despiece finales siguen sin determinar.
   La vista P26p del [13/02/2026](https://elpregonerodesepulveda.es/index.php/92-noticias/10751-inicio-de-las-obras-de-pavimentacion-en-la-plaza-de-espana-de-sepulveda) se publicó antes del vallado anunciado para el día 19. Se distinguen cuatro contrahuellas junto a los soportales en el extremo de una rampa con barandilla. La fecha de captura es desconocida. Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. El texto identifica el eje 4, actuación 20 del plan Hoces de Segovia y un presupuesto base sin impuestos de 54.342,08 €, coincidente con P25. El enlace CZ de la licitación y la distribución de datos abiertos de contratación consultada no dieron acceso a los documentos técnicos. A falta de medición actual o certificación de la rasante final, se deja el encuentro sin peldaños modelados. Ver [área sin observación de suelo en 2025](../../Referencias/Soportales_sin_suelo_observado.json).

2. **Junto al Museo.** ME, pp. 76–78, y AL, p. 43, contemplan una intervención de espacio público con numeración antigua en Santos Justo y Pastor 6. La correspondencia con el 2A actual requiere confirmación. El vuelo de 2025 registra 13, 140 y 54 ecos de edificio en 0587, 0588 y 0589 y ninguno de suelo. Se conservan las tres partes.
3. **Otras calles y normativa.** C26 del 06/07/2026 menciona San Gil, Caslilla y Gorrinos. No se asignan sus materiales a otras vías. B18 excluye del cambio de altura al ámbito histórico, B20 se refiere a San Millán 3 y B22 modifica el artículo 129 sobre segregación y agregación. El índice de actas CL se consultó parcialmente. El enlace técnico CZ de contratación no fue accesible. La revisión de archivos es incompleta.

## Procedencia y límites de uso

El [archivo de planeamiento](https://servicios.jcyl.es/PlanPublica/ldoc_files.do?cDocId=292892) reúne el Plan Especial del Conjunto Histórico de la Villa de Sepúlveda, de Yolanda-Gema Rodríguez Muñoz e Isabel Marqués Martín, promovido por el Ayuntamiento y la Junta de Castilla y León. Aprobación de 12/04/2016 y publicación de 29/04/2016, BOCYL-D-29042016-17. La p. 2 del catálogo remite a documentación anterior de 2006. La fecha del acuerdo no permite fechar cada foto.

Se citan hechos exteriores y localizadores documentales. No se han incorporado originales, reproducciones, calcos, coordenadas extraídas de planos ni proyecciones de imágenes del planeamiento o del servicio de fachadas de la DGC. La consulta pública tiene finalidad informativa. Los avisos de PlanPublica y del municipio se registran en L1 y L2 sin dar por concedida licencia gráfica. El programa de la variante trabaja con los ejes de la maqueta y el suelo del vuelo.

Las lecturas fotográficas propias sobre material libre se atribuyen según [Fotografias.csv](../../Referencias/Fotografias.csv) y [Fuentes del proyecto](../../../Docs/Fuentes.md). Jl FilpoC, 18/02/2025, Casa del Regidor y Puerta del Azogue. Benjamín Núñez González, 02/07/2016, antigua cárcel. Rastrojo, 11/10/2025, Casa Consistorial. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Solo se proyectan marcas de las fotografías libres CT16 y AA25 en este estudio de indicios.

Dirección General del Catastro, INSPIRE Edificios y Direcciones 40227, 21/08/2026, información derivada sin carácter oficial. © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL. Obra derivada de PNOA MA 2023, OrtoExpeditaLIDAR2025 y LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. IGN · © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.

## Repetición

Desde esta carpeta con Blender 4.3.2 y Python con NumPy, Shapely 2 y SciPy, conservando el lote original como control.

```bash
blender -b -t 2 --factory-startup --python-exit-code 1 -P barbacana1.py
python3 comprobar_b6.py --b1
blender -b ../Estudio_Sepulveda.blend -t 2 --python-exit-code 1 -P render_barbacana1.py
python3 encuadres.py "$NUBE"
blender -b -t 2 --factory-startup --python-exit-code 1 -P barbacana6.py
python3 comprobar_b6.py
blender -b -t 2 --factory-startup --python-exit-code 1 -P render_barbacana6.py
python3 apoyos.py
python3 indicios.py
```

Para reproducir el flanco del Teatro, utilizar el NPZ de los dos LAZ y el original septentrional 437-4573, con laspy y lazrs. El último comando escribe el lote aprobado en la carpeta superior. Debe ejecutarse en una copia de trabajo.

```bash
python3 ala537.py "$NUBE"
python3 pulsos537.py "$TILE_NORTE"
blender -b -t 2 --factory-startup --python-exit-code 1 -P modelo_ala.py
```

[Apoyos_cm.json](Apoyos_cm.json) se recalcula con los centímetros incluidos en el visor. Para repetir [Apoyos_vuelo.json](Apoyos_vuelo.json) con las coordenadas del vuelo, pasar a `apoyos.py` el NPZ generado por [recortar.py](../../Nube/recortar.py) con ambos LAZ. [Prueba_lector.json](Prueba_lector.json) recoge las pruebas locales del comparador.


### Lateral de la cárcel

Desde Arte/Geometria y con las piezas de EsquinaCarcel presentes, las órdenes siguientes rehacen las variantes de esta carpeta y sus controles. Los programas sin argumento de etiqueta generan el estudio de partida. En los demás casos, el primer argumento tras el separador es la carpeta con los datos originales. La secuencia de regeneración del montaje se describe en [Geometría](../../../Docs/Geometria.md).

```bash
python3 Planeamiento/frente29.py
blender -b --factory-startup -t 2 --python-exit-code 1 -P Planeamiento/castillo29.py
for etapa in --sin-tejas --fachada --enrasada --cable
do
  blender -b --factory-startup -t 2 --python-exit-code 1 -P Planeamiento/castillo29.py -- ../../BaseOriginal "$etapa" || exit 1
done
blender -b --factory-startup -t 2 --python-exit-code 1 -P Planeamiento/carcel31.py
for etapa in --moldura --caliza --enrasada
do
  blender -b --factory-startup -t 2 --python-exit-code 1 -P Planeamiento/carcel31.py -- ../../BaseOriginal "$etapa" || exit 1
done
python3 Planeamiento/control_lateral.py
python3 Planeamiento/control_enrasada.py
python3 Planeamiento/control_cables.py
python3 Castillo/control_uv.py Planeamiento/Castillo29F.glb
HILOS=2 MUESTRAS=9 PORCENTAJE=75 blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 1 -P Planeamiento/render_lateral.py -- Pano_C Pano_E Pano_F Bajante_C Bajante_E Bajante_F 2025_C 2025_E 2025_F Cable_F Cable_G
```

Para registrar solo las poses, anteponer `SOLO_CAMARAS=1` al último comando. El comparador quita las tres piezas activas de la copia en memoria y carga las alternativas, sin guardar cambios en el montaje. El comprobador de desarrollo espera [Control/Enrasada.json](Control/Enrasada.json) y el primer par de mapas. Los materiales vigentes y sus huellas se validan tras abrir de nuevo el montaje.
