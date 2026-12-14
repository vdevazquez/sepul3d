# Subida El Salvador y acceso por el Conde

**Estado de comprobación del 14 de diciembre de 2026.** La Subida se completa en ambos sentidos sobre el terreno de 2025, con correcciones en el primer giro, el desembarco y el borde de la iglesia. En la vía lateral posterior hay dos detenciones al bajar. Falta levantar la posición de cada peldaño. Los seis cuerpos del acceso, el Teatro y el codo tienen huella catastral y ensayo de cubierta sobre la nube. El alzado actual, los límites del pavimento y los apoyos del mobiliario necesitan nuevas medidas a pie de calle.

## El último tramo hacia la iglesia

[Comparar el murete y las copas en dos vistas](Ladera/Comparar.html) · [Plano de control](Ladera/Plano_camara.pdf) · [Mediciones y limitaciones](Ladera/LEEME.md)

El plano 10 incorpora el tramo de 14,53 m del margen derecho de la rampa y ensaya la cámara bajo siete sectores de copa. Las dos caras de corte, la sección del muro y los apoyos vegetales son provisionales. La investigación de los [cinco fragmentos de tabica](Tabicas/LEEME.md) se mantiene separada de la escalera recta de acceso a la terraza.

[Escalera alta y terraza del jardín](Recta/LEEME.md) · [Informe de las tres lecturas](Recta/Tres_lecturas.pdf) · [Ensayo de movimiento](Recta/Movimiento.md) · [Estudio en Blender](Recta/Recta.blend) · [Cómo probar la subida](../../Docs/Subida.md) · [Elvira sobre dos suelos](Recta/Cuerpo.md) · [Carrera lateral](Recta/Frenada.md)

La parte recta se eleva unos 2,00 m en 2,92 m horizontales según los dos cambios de pendiente de 2025. Nueve cantos oscuros y una banda clara admiten varias interpretaciones. Se comparan nueve, diez y once divisiones en una escena separada. Faltan una vista lateral contemporánea y la posición inequívoca del borde de arriba.

## Por dónde empezar

* [Cuaderno móvil en un ZIP](Cuaderno_Subida.zip) con [instrucciones](Uso_del_cuaderno.txt), [aplicación autónoma](Campo.html), [dos hojas A4](Campo.pdf), [21 referencias geográficas](Tomas.csv) y [perfil con coordenadas](Estaciones.json). Funciona sin enviar información al proyecto.
* [Plano del giro en móvil](Capturas/Campo_codo.png) y [vista en escritorio](Capturas/Campo_escritorio.png). Las imágenes de los modelos en esta carpeta proceden de Blender. El suelo gris de comprobación usa la malla de terreno. En el juego se aplica el material de prueba.
* [Teatro Bretón](Capturas/Teatro_ensayo.png), [casa del primer giro](Capturas/Codo_Casa.png), [pretil al subir](Capturas/Codo_Codo.png), [vista hacia abajo](Capturas/Codo_Bajada.png), [arco al doblar Victoriano de la Serna](Capturas/Fernan_Esquina.png) y [balcón antes del Teatro](Capturas/Fernan_Balcon.png).
* [Plantas y perfiles de los dos ajustes de suelo](Control_Subida.pdf), [dos niveles junto a 0530](Pie0530.md), [cambio de pendiente junto a la iglesia](Desembarco.md) y [control de las bases de los cuatro portales](prueba_umbrales.json).
* [El pretil al llegar a la iglesia](Capturas/Pretil_abside.png), [dos niveles bajo el pórtico](Pretil.md), [planos y cortes](Control_Pretil.pdf), [diagnóstico de la calle inferior](Escalera_lateral.md) y [ficha de campo del giro lateral](Lateral_campo.pdf).
* [Dos hipótesis para el mismo fragmento de Trigo 3](Comparar_escalera.pdf). El archivo [de control](control_escalera.json) permite comprobar por qué ambos se mantienen fuera del tránsito.
* [Ficha de campo de Trigo 3](Trigo3_campo.pdf) con mapa 1:150 y formularios para la escalera previa. Mantén su recuento separado del de El Salvador.
* [Consulta local opcional de cartografía histórica y prioridad de fotografía](MapaCyL1/LEEME.md). Se incluye la herramienta sin cartografía de esa serie ni resultados privados.
* [Resultados de simulación y control sobre las mallas](prueba_mallas.json) y [prueba del cuaderno](prueba_campo.json).

## Tres escaleras diferentes

La calle Subida El Salvador corresponde a la [vía OSM 292662915](https://www.openstreetmap.org/way/292662915). Su arranque se reconoce junto al Teatro Bretón. El enlace previo de Los Fueros con el Conde, junto a Trigo 3, corresponde a la [vía 292662910](https://www.openstreetmap.org/way/292662910). La [vía peatonal 1080409813](https://www.openstreetmap.org/way/1080409813) enlaza esta segunda escalera con Los Fueros. Al pie del pórtico de la iglesia se encuentra la [vía lateral 292739246](Escalera_lateral.md). El recuento de cada escalera debe registrarse por separado.

Los modelos conservan metros en ETRS89 / UTM 30N, EPSG:25830. Para recuperar las coordenadas del territorio se suman 437250 m al eje X, 4572050 m al eje Y y 900 m a la cota Z. La conversión a glTF usa los ejes X, Z y −Y de Blender. La numeración de partes y frentes se corresponde con la [base recibida](../../BaseOriginal/Base_Sepulveda/LEEME.md).

### El Salvador

Los seis nodos del eje se recorren de abajo hacia arriba, en sentido inverso al almacenado por OSM. El desajuste máximo de 4,92 mm al volver a proyectarlos corresponde al redondeo de la base recibida. La posición física de los giros tiene una incertidumbre mayor. El itinerario de referencia mide **92,830 m en planta**. La [malla de 2025](../Nube/Subida.csv) da 986,631 y 1007,516 m en sus extremos, con 20,885 m de desnivel. En el MDT05 inicial son 986,463 y 1006,758 m, con 20,295 m de desnivel. El nuevo perfil conserva las pendientes y tiene 373 muestras. Los 120 retornos de suelo reservados en una franja de 1,4 m dan un percentil 95 del error vertical absoluto de 5,67 cm en el [control interno del vuelo](../Nube/estadistica.json). Esta cifra no mide la precisión de las tabicas.

| Corte de reconocimiento | Distancia horizontal | Desnivel del perfil | Rumbo verdadero al subir | Qué comprobar |
|---|---:|---:|---:|---|
| A–B · Teatro y primer giro | 22,753 m | 4,324 m | 293,11° | Arranque y cambios de firme. Solo observación exterior del hueco lateral. |
| B–C · Primer giro a plaza Eulogio Horcajo | 11,599 m | 2,727 m | 310,84° | Cambio de sección junto a la casa de los dos balcones y canal lateral. |
| C–D · Plaza al codo | 15,416 m | 3,349 m | 315,29° | Pretil, banda lisa, poste, cables y contactos con la arista de la plaza. |
| D–E · Giro hacia el oeste | 21,036 m | 4,593 m | 271,74° | Árbol ante el pequeño cuerpo a cuatro aguas, juntas y posibles mesetas. |
| E–F · Encuentro superior | 22,025 m | 5,892 m | 294,08° | Dos márgenes, últimos cambios de nivel y cruce peatonal. |

Los cortes propuestos sirven para repetir el conteo en ambos sentidos. Corresponden a giros o encuentros del eje, sin asignar a cada uno un descansillo. El eje cae muy cerca del Teatro en A. El personaje arranca en X 21,21 e Y 1,8867. La marcha guiada se aparta 20 cm hacia el espacio libre en los primeros tres metros y regresa al eje a los seis. La ruta original permanece disponible para contraste. Los puntos de cámara y los hitos del cuaderno tampoco obligan a situarse físicamente en la línea.

**Recuento histórico.** El [historial de la vía](Evolucion_OSM.json) permite separar la fecha de los seis nodos, editados en 2013, del registro como escalera en 2014 y de la visita del 21 de agosto de 2021. La [versión 3](https://www.openstreetmap.org/way/292662915/history/3) añadió la etiqueta de 46 peldaños mediante la [encuesta de StreetComplete 33.2](https://www.openstreetmap.org/changeset/110029323). Las versiones 4 a 6 incorporaron empedrado irregular, presencia de rampa, etiqueta de silla de ruedas e iluminación. Se publicaron en 24 segundos con la misma fuente de observación. Deben tratarse como una serie de anotaciones de una visita. Falta confirmar el número actual, la disposición, la continuidad de la rampa y el estado de la iluminación. La etiqueta de movilidad no garantiza accesibilidad.

Las vistas del 13 de abril de 2015 permiten reconocer un empedrado irregular, una franja más lisa, bordes de piedra, un pretil y un poste en el codo. No permiten trazar con seguridad todos los cantos, localizar mesetas, confirmar pasamanos de extremo a extremo ni medir pendientes transversales. Cerca de la iglesia hay un [cambio de pendiente](Desembarco.md) centrado a unos 91,12 m del inicio. El juego conserva el desnivel. Más allá de la franja ajustada, los apoyos laterales incluyen vegetación y aparecen cotas de suelo diferentes. Cerca de la fachada 0530, en X −4,16 e Y 19,84, se mezclan cotas de dentro y de fuera de la huella. El [primer diagnóstico](../Precision/Interferencias/) y el [estudio de los dos niveles](Pie0530.md) explican la corrección del borde en el juego. La forma física del cierre y los umbrales permanecen sin verificar.

### El pórtico y la calle inferior

La [pieza del pretil](Pretil.md) sigue una recta de 32,23 m y gira 2,49 m hacia el ábside. Se basa en 108 primeros impactos de la nube y en el contraste con las vistas exteriores. Quedan provisionales el ancho, los extremos y el detalle de las piezas de piedra. El [suelo de la zona](PiePretil.json) separa dos niveles en 129,50 m². En las [pruebas específicas](prueba_pretil.json) terminan las cuatro marchas completas de la Subida, las cuatro del paso junto al pórtico y las 64 manuales. Las dos pruebas descendentes de la calle lateral se detienen antes del giro M. La [malla de estudio inferior](Calle_inferior_estudio.json), elaborada con 164 apoyos de suelo, queda fuera del juego. En su interior se completan [32 recorridos](prueba_lateral.json) sobre el terreno vigente. La [lámina lateral](Capturas/Escalera_lateral.png) muestra la distancia al punto de detención. Se necesita comprobar el enlace a pie.

### Trigo 3 y acceso al Conde

La longitud del segmento cartográfico de la escalera 292662910 es **6,559 m**. En una franja de 1,90 m a cada lado se localizaron 38 retornos de suelo en 2025. El último está a 3,963 m del arranque. Los 2,595 m finales carecen de apoyo directo de clase 2 en esa franja. Un vehículo oculta parte de la zona baja en la ortofoto simultánea. El modelo continuo del suelo arroja 978,265 y 979,921 m en los dos extremos. La mediana de nueve ecos junto a la meseta de la puerta es 979,182 m. El plano local ajustado allí da 979,161 m a 2,10 m de la esquina de la fachada.

Dos observadores leyeron una misma foto exterior de Trigo 3. Se ven al menos tres tabicas antes de la meseta, cinco después y un tubo oscuro con retorno curvo. La base está cortada y hay oclusiones arriba. El umbral del inmueble se trata por separado. Estas dos lecturas no equivalen a dos campañas de campo. Se desconoce el total de peldaños de esta escalera.

[Comparar las dos soluciones](Capturas/Comparar_escalera.png). La prueba usa 20 ecos dentro de la ventana inferior, con la posición de la fachada como referencia. Se ajustó una dirección por regresión robusta y se probaron las particiones ascendentes de cuatro grupos con un mínimo de dos ecos por grupo para estudiar las tres discontinuidades visibles. Cada separación se dibuja a mitad del vacío entre observaciones. Las dos soluciones con menor error local tienen raíces del error cuadrático medio de 3,47 y 3,82 cm. Al quitar un solo eco, una arista llega a cambiar **36 cm**. En las 900 muestras de cada alternativa, el percentil 95 de la diferencia absoluta con la malla de juego es 12,22 y 11,77 cm. Estas discrepancias impiden elegir la localización de los peldaños para el tránsito. Los lados del modelo son cortes de exhibición. Las dimensiones, el eje y el anclaje del tubo son ilustrativos.

Los archivos Escalera_A_estudio y Escalera_B_estudio en Blender y GLB representan el mismo recorte. Para compararlos se abre uno cada vez. Están excluidos del catálogo automático y de colisión. La [lámina vectorial](Comparar_escalera.svg) usa las capturas relativas de la carpeta Capturas.

El [control de los dos estudios en Blender](prueba_escalera.json) comprobó cada exportación con 900 rayos verticales sobre la piedra, el contacto de las dos pletinas y la exclusión del catálogo web por nombre y suma de comprobación. El error máximo contra la hipótesis digital fue inferior a 0,01 mm. La [prueba de sensibilidad](control_escalera.json) muestra la incertidumbre de la restitución real.

## Edificios y mobiliario

Los modelos de ensayo reemplazan únicamente la representación de las masas indicadas. Mantienen los contornos de la base para la colisión del edificio. Cada manifiesto indica los elementos adicionales. Los motivos de la piedra, el estuco, los colores, los salientes y los huecos son obra de interpretación propia. Los bordes de cubierta y los frentes ocultos quedan sujetos a replanteo.

| Lote | Partes | Control y alcance | Estado pendiente |
|---|---|---|---|
| [Codo](Codo_ensayo.json) | 0530 y 0531 | Dos balcones, puerta, reja, bajantes, lámpara, poste, tendido, árbol, cuerpo con cubierta a cuatro aguas y pretil. [Análisis](control.json). | Ancho del pretil, pie del árbol, altura y sección del poste, vuelos de balcones, número de cables y acabados. |
| [Teatro](Teatro_ensayo.json) | 0534 y 0535 | Portal cívico, vano superior, placa dibujada, relieve indicativo, farol, bajantes, papelera y vuelo lateral. [Análisis](control_teatro.json). | Encuentro de cubiertas, gálibo, continuidad del suelo y carácter público del posible paso bajo 0534. Mantener el bloqueo. |
| [Fernán González](Fernan_ensayo.json) | 0508 y 0509 | Calle que llega al Teatro desde Victoriano de la Serna. Arco, carpintería, rejas, dos balcones, persianas, relieve indicativo y jardineras. [Análisis](control_fernan.json). | Parte alta, traseras, paño sin observación a la derecha del arco, peldaños del acceso particular y unión de las cubiertas. No se atribuye el relieve a una familia. |

Los puntos de dirección se proyectan sobre los frentes compatibles. En [el cruce de direcciones](Enlace_direcciones.csv) el nombre catastral del tramo junto al teatro es Fernán González. El eje recibido se denomina calle del Conde de Sepúlveda. El punto de puerta se separa de la fachada 2,002 m en 0508 y 0,494 m en 0509. Los centros proyectados son aproximaciones para el ensayo de alzado. La foto del portal 2 de Fernán González muestra la fachada opuesta del conjunto del castillo y se descarta para restituir su trasera.

La [máscara de empedrado](firme.json) tiene 281,18 m² y comprende 1325 retornos de suelo clasificado. Contiene el eje y carece de solape de área con las partes catastrales. **Todos sus bordes son límites de presentación del material.** Falta delimitar la banda de paso, los peldaños, la franja lisa y los cambios de pavimento.

El pretil del primer codo mide 11,951 m en planta y se apoya en una banda de 35 ecos de clase 3 interpretada en sección. La posición de la coronación procede de una regresión cuadrática robusta. Los errores absolutos del percentil 95, 24,69 cm en planta y 10,40 cm en altura, se han calculado sobre esos mismos ecos. El ancho supuesto de 48 cm necesita comprobación. Dos ecos altos respaldan la posición propuesta del poste. Los 102 retornos de vegetación próximos al árbol documentan una copa sin fijar con precisión el tronco.

En el Teatro, el eje de estudio bajo 0534 mide 5,255 m. Se encontraron nueve retornos de clase 2 en su huella, con 4,595 m de eje inicial sin apoyo. La malla pasa a cota local 88,03 m, mientras que los grupos de ambos extremos tienen medianas de 86,762 y 86,524 m. El vano visible conserva un intradós provisional y no se ha abierto una ruta jugable.

### Dónde se encuentran el suelo y las puertas

Las vistas de comprobación de Blender y los recorridos revelan un cruce de la rasante con parte de dos hojas. La [inspección de los GLB](prueba_umbrales.json) compara 101 columnas de cada vano con la función de altura de la web. Desde la calle se lanzan rayos horizontales cada 2 mm en vertical y se selecciona la primera superficie de madera visible. Los [cortes numéricos](Umbrales.csv) registran por separado la rasante a 9 cm del plano de fachada y en el punto de contacto con la madera. El cuadro muestra los extremos del segundo control.

| Puerta aproximada | Primer eco de clase 2 hacia la calle | Columnas con madera | Rango de suelo menos madera |
|---|---:|---:|---:|
| Fernán González 1 · 0509 | 1,840 m | 101 | −15,2 a +26,2 cm |
| Fernán González 3 · 0508 | 1,176 m | 101 | −73,8 a −34,4 cm |
| Teatro Bretón · 0535 | 1,033 m | 99 | −3,7 a −0,1 cm |
| Subida El Salvador 4 y 6 · 0530 | 1,230 m | 95 | −9,3 a +26,3 cm |

Un valor positivo indica que el suelo del juego cubre parte de la hoja. Los valores negativos pueden corresponder a una grada o zócalo. El acceso alto de 0508 lleva escalones propios provisionales. En ninguna banda proyectada según el ancho de las hojas hay apoyo directo de clase 2 en el primer metro. La puerta de 0530 está en otra cara de la casa, alejada de la esquina de los dos niveles. Se mantiene la rasante en los cuatro portales hasta medir los umbrales. El perfil recoge cortes en las piezas digitales, con independencia de la existencia de una puerta practicable en el juego.

### Cubiertas

Los ensayos reservan una muestra aleatoria del 20 % después de identificar zonas de cubierta en las secciones. El reparto usa como semilla el número de parte. Se ajusta la solución definitiva con todos los puntos admitidos. Los residuos internos del vuelo evalúan la forma propuesta. La geometría exterior fotografiada requiere otro tipo de control.

| Parte | Ecos para el ajuste | Reserva | Mediana absoluta | Percentil 95 absoluto | Máximo absoluto de reserva |
|---|---:|---:|---:|---:|---:|
| 0508 | 326 | 58 | 2,40 cm | 18,39 cm | 31,62 cm |
| 0509 | 284 | 61 | 4,28 cm | 133,02 cm | 183,09 cm |
| 0530 | 467 | 100 | 2,10 cm | 8,96 cm | 18,33 cm |
| 0531 | 63 | 16 | 3,64 cm | 9,79 cm | 24,74 cm |
| 0534 | 72 | 15 | 1,38 cm | 3,38 cm | 3,68 cm |
| 0535 | 799 | 146 | 1,89 cm | 14,54 cm | 107,41 cm |

En 0531 el clasificador marcó como vegetación los ecos de la banda que coincide con la cubierta. Su forma a cuatro aguas se reconoce en la vista oblicua y la sección, con riesgo de contaminación por copa. En 0509 los salientes y las zonas junto a la cubierta vecina dejan 35 ecos con residuos de más de 30 cm sobre el ajuste completo. En 0535 el máximo de la muestra completa llega a 1,44 m. Se conservan estos valores en los informes.

## Prueba de marcha y cámara

[Recorrido reproducible](recorrido.mjs), [verificador en Blender](prueba_mallas.py) y [registro de los ocho recorridos](prueba_mallas.json). Se ha ejecutado la simulación del prototipo con su motor, contornos y catálogo vigentes en la prueba. Se activaron arquitectura de ensayo y arbolado. Los coches se dejaron desactivados. En la Subida se emplean los arranques del menú de ensayos. En el enlace se activa la marcha asistida a 40 cm del inicio del eje o desde la posición de ensayo frente al Teatro. Node ejecuta la marcha asistida a 60 Hz en ambos sentidos. El registro conserva las sumas SHA-256 de los 29 archivos importados por el motor, la versión de la interfaz y la correspondencia de los tres GLB con el catálogo web. Se ha reabierto cada BLEND y reimportado cada GLB en Blender 4.3.2. Se han contrastado los vértices por material en ambas direcciones, las capas UV y de color, los triángulos y la posición de las cámaras. Las vistas de inspección de las escaleras quedan fuera del ensayo.

| Trayecto | Pasos por modo | Duración simulada | Cambio máximo de cámara normal | Cambio máximo de cámara suave |
|---|---:|---:|---:|---:|
| Subida El Salvador | 4841 | 80,68 s | 6,18 cm | 5,71 cm |
| Bajada al Teatro | 4083 | 68,05 s | 8,47 cm | 8,59 cm |
| Los Fueros hacia el Teatro | 2667 | 44,45 s | 9,86 cm | 7,89 cm |
| Teatro hacia Los Fueros | 2613 | 43,55 s | 13,47 cm | 13,48 cm |

Se recorrieron **28 408 pasos de simulación** entre los cuatro trayectos y los dos modos. Los tres lotes importados reúnen **69 384 triángulos**. Los rayos desde cámara al torso y a los ojos quedaron libres de esas mallas. La distancia mínima muestreada a dichos lotes fue de 30,1 cm para el eje del cuerpo y 21,4 cm para la cámara. Se comprobaron seis alturas del avatar entre 28 y 147 cm y los umbrales de 27,5 cm para el cuerpo y 12 cm para ojos y cámara. Es una prueba de estos tres lotes a lo largo de la marcha guiada. No cubre todos los desvíos manuales, el volumen completo de la figura en cada pose ni los demás lotes. La prueba de cámara oculta el cuerpo en 55 pasos al partir del Teatro hacia Los Fueros para permitir la transición de la vista cercana.

No se registraron diferencias de posición de vértices entre BLEND y GLB a la resolución de la prueba. Se trazaron cortes verticales a 5 mm dentro de cada borde y con intervalos de hasta 10 cm en planta. Las 1741 muestras de las cinco envolventes cerradas cortaron la geometría por encima y por debajo del suelo. La 0534 presenta 52 excepciones en 161 muestras en el estudio del vano. Estos cortes comprueban continuidad del volumen y no fijan la altura de una puerta.

El bucle de movimiento, registro y cámara de Node registró entre 0,272 y 0,538 ms medios por paso en esta ejecución. Las fluctuaciones dependen de la máquina y de la carga. Para medir el dibujo de la escena, consultar [las pruebas de rendimiento del proyecto](../../Pruebas/Rendimiento/). No se ha ejecutado Unreal Engine en esta verificación.

[La evolución de contactos](Evolucion_contactos.json) conserva las lecturas previas al ajuste de los contornos de la bajante del Teatro y a la anticipación en el árbol del codo. [Barrido del Teatro](Barrido_teatro.csv) registra el desplazamiento del objetivo de guía ensayado de 0 a 35 cm en los primeros metros. [Barrido del codo](Barrido_codo.csv) conserva la prueba de 56 combinaciones de margen y retracción de cámara. El [cambio de cámara del enlace](Camara_enlace.diff) sirve de historial. **La versión comprobada ya lo incorpora.** El verificador llama directamente al motor. El [barrido junto a Trigo 3](Barrido_trigo.csv) contrasta 13 ajustes de cámara en modo normal y suave. La retracción empieza 40 cm antes de la aproximación a la esquina, con la misma salida. El pico de 13,67 y 16,48 cm junto al contorno Bajada se reduce a los máximos de 9,86 y 7,89 cm de la tabla.

## Trabajo de campo y privacidad

El cuaderno conserva el perfil de referencia del terreno de 2025 anterior al ajuste local de [los últimos metros](Desembarco.md). Las dos versiones conservan el arranque y el extremo. Se pueden abrir las dos hojas A4 en cualquier visor de PDF. En el cuaderno interactivo se recomienda seguir de A hasta F, volver de F a A y comparar las dos pasadas al terminar. Mantiene oculto el total histórico hasta completar los diez recuentos. Un cero es una observación, un hueco es una tarea pendiente. Cada borde situado justo en un corte se adjudica al tramo inferior. Los lados se designan siempre mirando hacia arriba. Hay espacio para registrar longitudes de meseta, alturas, huellas, anchos, cambios de firme, barandillas, mobiliario y fotos.

Las notas se conservan en el almacenamiento local si está permitido y se exportan como JSON. Las fotos quedan en memoria hasta cerrar o recargar. El ZIP se habilita mediante consentimiento explícito y contiene los originales con los datos EXIF que puedan conservar. Los nombres de sesión se asignan por tramo y sentido. La geolocalización es voluntaria, de una sola lectura y sin registro persistente. El navegador o el sistema del teléfono pueden exigir conexión y permiso para obtenerla. La guía conserva los puntos de reconocimiento si el usuario la rechaza. Antes de compartir imágenes conviene retirar información personal, rostros y matrículas.

La [prueba en Chromium](prueba_campo.json) utilizó Playwright con pantalla móvil simulada, siete anchos entre 320 y 1366 px, GPS simulado disponible y denegado, doble recuento sintético, detección de discrepancia por tramo, recuperación de anotaciones, rechazo de recuentos negativos, comparación de los bytes de una foto de prueba y comprobación CRC del ZIP. No hubo solicitudes remotas. La prueba sirvió el HTML en una URL de bucle local interceptada por Playwright, dado que Chromium bloquea file:// en este entorno. Queda probar el archivo directo en un teléfono físico y confirmar almacenamiento, permisos y descargas en cada navegador.

### Medición complementaria de Trigo 3

[La ficha A4 para Trigo 3](Trigo3_campo.pdf) sitúa el enlace con [tres referencias de mapa](Trigo3_referencias.json) y rumbos hacia los dos extremos y la fachada. El punto intermedio M es el corte del eje con la perpendicular al punto medio del frente F0547-00-000. Es un encuadre sugerido. El GPS del teléfono no permite fijar un borde en este espacio. Usa el croquis para reconocer el lugar y señala en una foto el cero real de las medidas. No hay que situarse en un punto si obliga a obstaculizar el paso.

Rellena una copia por recorrido, escribe **subida** o **bajada** en el sentido y guarda las mediciones en centímetros. Conserva las fotos de forma privada. El [lector opcional de copias PDF](lectura_trigo.py) compara los dos recuentos, mantiene los originales, reconoce el cero y avisa de datos incompletos o contradictorios. El JSON que genera puede contener nombres de archivos y notas personales. Guárdalo fuera del proyecto público.

La [prueba de formularios](prueba_trigo.json) registró 112 campos en dos páginas, sin solapes entre ellos. Se escribieron y releyeron datos sintéticos, incluidas tildes y cifras con coma decimal. Los lectores de PDF del teléfono pueden no conservar las anotaciones. Conviene volver a abrir la copia antes de salir.

### Comprobación del giro lateral

La [ficha de la vía 292739246](Lateral_campo.pdf) incluye cuatro referencias de mapa y 26 campos para recoger la continuidad, el perfil y las fotos de cada tramo. Es independiente del cuaderno principal y del lector de Trigo 3. La [nota del giro lateral](Escalera_lateral.md) detalla rumbos, alcance y pruebas.

## Fuentes, derechos y fechas

Consultas del 13 y 14 de diciembre de 2026. Conservar también los [créditos generales](../../Docs/Fuentes.md).

* Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. [Ficha CNIG 12911462](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462). Teselas 437-4572 y 437-4573, vuelo de 13 de septiembre de 2025 según los tiempos de la nube. [Procedimiento y licencias del recorte](../Precision/LEEME.md).
* Obra derivada de PNOA MA 2023 y ortoimágenes expeditas PNOA LiDAR 2025, tercera cobertura, IGN · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) scne.es. [Consulta y hash de la imagen de 2025](PNOA_expedita_2025.json). El [servicio histórico](https://www.ign.es/wms/pnoa-historico?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetCapabilities) identifica la capa OrtoExpeditaLIDAR2025 y su georreferenciación por orientación directa. GetFeatureInfo en el codo indica 2025 y 0,25 m por píxel. Las [imágenes de 2023](../Referencias/IGN/) y de [2025](PNOA_expedita_2025.jpg) cubren 450 × 450 m desde E 437025 hasta 437475 y N 4571825 hasta 4572275. Se usan recortes de igual tamaño para comparar cubiertas, vegetación y zonas ocultas. La expedita puede presentar desplazamientos aparentes en elementos elevados.
* Ejes y nodos © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), disponibles bajo [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Atributos de la red](../Calles/Atributos_OSM.json) e [historial de cambios](Evolucion_OSM.json). Proyección, selección e inversión del sentido de marcha. Las bases derivadas de OpenStreetMap se facilitan bajo ODbL 1.0 y deben conservar sus avisos cuando corresponda.
* La [consulta de cobertura de KartaView](https://api.kartaview.org/2.0/photo/?lat=41.29774&lng=-3.74974&radius=110) cerca del giro de la Subida se realizó el 14 de diciembre de 2026. La respuesta devolvió cero registros de fotografía. No se incorporaron imágenes de ese servicio.
* Dirección General del Catastro, 40227, edición INSPIRE del 21 de agosto de 2026. Producto derivado sin carácter oficial. [Edificios](https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/40/40227-SEPULVEDA/A.ES.SDGC.BU.40227.zip), [direcciones](https://www.catastro.hacienda.gob.es/INSPIRE/Addresses/40/40227-SEPULVEDA/A.ES.SDGC.AD.40227.zip), [parcelas](https://www.catastro.hacienda.gob.es/INSPIRE/CadastralParcels/40/40227-SEPULVEDA/A.ES.SDGC.CP.40227.zip) y [licencia INSPIRE](https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf). Las correspondencias se comprobaron por contorno con la base del encargo.
* Observación privada de exteriores mediante el catálogo de la Dirección General del Catastro y su [aviso legal](https://www.catastro.hacienda.gob.es/ayuda/avisolegal.htm). Las fotos, los enlaces individuales y los identificadores de parcela quedan fuera del paquete. Se recogieron hechos visibles. No se proyectaron estas imágenes como textura ni se trasladaron puntos de sus píxeles a los modelos. El [Ayuntamiento de Sepúlveda](https://www.sepulveda.es/teatro-breton) aporta una segunda vista pública del Teatro sin fecha de cámara contrastada. Se ha utilizado para comprobar la composición de su frente.

| Control exterior | Fecha y hora de cámara de la vista institucional | Qué permite reconocer |
|---|---|---|
| Subida Salvador 4 y 6 | 13/04/2015 18:28:03 | Frente de dos balcones, puerta, reja, piedra y cables. Una foto común al inmueble. |
| Subida Salvador 8 | 13/04/2015 18:28:36 | Giro, pretil, poste, árbol, franja lisa y volumen de cuatro aguas. |
| Subida Salvador 13 | 13/04/2015 18:38:04 | Límite lateral en la parte alta. Falta una vista completa del remate. |
| Fernán González 4 | 13/04/2015 16:41:57 | Portal del Teatro, vano superior y boca lateral. |
| Fernán González 1 y 3 | 13/04/2015 17:57:15 y 18:26:04 | Arco, balcón, persianas, rejas y escalones de acceso particular. |
| Trigo 3, 4 y 5 | 13/04/2015 16:40:29, 16:39:43 y 16:38:43 | Peldaños visibles de enlace, portal de meseta, retorno tubular y cambios de firme. |
| Conde 1 y 2 | 13/04/2015 16:53:57 y 17:56:08 | Paños vecinos. La vista del primer inmueble es común con Bajada San Esteban 2. |
| Victoriano de la Serna 1 | 13/04/2015 17:58:43 | Vuelo lateral visto desde otra calle. Evitar confundir esa escalera con la de Trigo. |

## Reproducción

Los tres ajustes del terreno y las verificaciones de la parte alta tienen su propio procedimiento en [Pie0530.md](Pie0530.md), [Desembarco.md](Desembarco.md), [Pretil.md](Pretil.md) y [Escalera_lateral.md](Escalera_lateral.md). La variante A de 0530 y el recorte de la calle inferior se conservan únicamente como estudios.

Los scripts funcionan desde esta carpeta. Los ficheros de formas conservan la geometría necesaria para volver a abrir o generar los modelos sin descargar las teselas de nuevo. Para repetir el cálculo completo se necesitan las dos teselas originales de la misma edición, el recorte de [recortar.py](../Nube/recortar.py), los ZIP municipales de direcciones y edificios, Python con NumPy, SciPy y Shapely 2.1 o superior. Las llamadas a Blender utilizan las utilidades de [taller.py](../Geometria/taller.py).

```sh
python enlace_dgc.py dir.zip bu.zip
python medir.py nube.npz
python medir_teatro.py nube.npz
python medir_fernan.py nube.npz
python medir_enlace.py nube.npz
RENDER=1 MUESTRAS=9 PORCENTAJE=75 blender -b --factory-startup --python-exit-code 1 --python modelo_codo.py
RENDER=1 MUESTRAS=6 PORCENTAJE=65 blender -b --factory-startup --python-exit-code 1 --python modelo_teatro.py
RENDER=1 MUESTRAS=6 PORCENTAJE=65 blender -b --factory-startup --python-exit-code 1 --python modelo_fernan.py
RENDER=1 MUESTRAS=9 PORCENTAJE=65 blender -b --factory-startup --python-exit-code 1 --python modelo_escalera.py
python lamina_escalera.py
node ../../PrototipoWeb/catalogo.mjs
node prueba_camara_trigo.mjs --guardar
blender -b --factory-startup --python-exit-code 1 --python prueba_mallas.py
blender -b --factory-startup --python-exit-code 1 --python prueba_escalera.py
blender -b --factory-startup --python-exit-code 1 --python prueba_umbrales.py -- nube.npz
```

La lámina se exporta con Inkscape. Node 24 ejecutó las pruebas de la simulación. Para regenerar el cuaderno, campo.py necesita pyproj y GDAL, y prueba_campo.py utiliza Playwright, Chromium, pdfinfo y pdftotext. La comprobación de la aplicación genera también el PDF antes de empaquetar los cinco archivos.

```sh
python campo.py
python prueba_campo.py
python empaquetar_campo.py
```

La ficha de Trigo 3 necesita pyproj, ReportLab y las familias tipográficas DejaVu Sans y Serif. La comprobación de formularios usa PyMuPDF y pypdf. Para leer copias de campo basta con pypdf.

```sh
python ficha_trigo.py
python prueba_trigo.py
```

Con dos copias cumplimentadas, se pueden comparar las lecturas en un directorio privado.

```sh
python lectura_trigo.py subida.pdf bajada.pdf > mediciones_privadas.json
```

El historial y la ficha de procedencia ya se incluyen. Para rehacerlos, procedencia.py recibe una carpeta con las respuestas públicas de los enlaces indicados en Evolucion_OSM.json. Se esperan history.json, osm.json, 110029323.json, 110029179.json, 110029181.json y la respuesta del conjunto 110029160 bajo el nombre change.json. El script excluye usuarios e identificadores personales.
