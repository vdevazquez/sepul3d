# Una vuelta por Sepúlveda · Hito 07

El archivo [Visitar.zip](../Jugar/Visitar.zip) permite recorrer el casco en primera persona y desde el aire. La [ampliación](../Jugar/Sepulveda.zip) genera la edición de mayor resolución. El mismo modelo se puede [abrir y revisar en Blender](../Blender/LEEME.md). Los datos se han preparado con el propósito de reconstruir la Sepúlveda actual. La calidad de la evidencia cambia de una fachada a otra.

## Paseo de comprobación

| Desde la vista 3D | Qué mirar |
|---|---|
| **1**, **C**, **0** | Localiza el meandro del Duratón, el casco y el acceso a La Peña. El botón del sol permite quitar el fondo, el arbolado o los coches modelados |
| **2**, **V** | Mira la unión entre el pavimento de la [Plaza del Trigo](Capturas/Villa/Trigo.jpg), la línea de fachada y la calzada. **V** vuelve a elevar la cámara |
| **3** a **6** | Revisa la Plaza de España, la curva de la Barbacana, el vano del Azogue y el Museo de los Fueros |
| **7**, **V** | Comienza al pie de la Subida El Salvador. El perfil de 92,83 m asciende de 986,631 a 1.007,516 m. **8** y **V** sitúan la cámara cerca de la llegada |
| **L**, **Figón** | Desde la entrada de La Picota se ven los dos niveles de San Bartolomé. Pulsa **V** y mira por encima del pretil |
| **L**, **La Peña** | Camina hasta la galería. Gira a la derecha para ver el acceso al patio del ábside. Con **L** puedes situarte en la escalera o en la rampa |
| **L**, **castron**, **Intro**, **V** | Entra entre las dos hileras de casas. Los portales 1 y 3 quedan a la izquierda. Los números 2 y 4 quedan a la derecha |
| **L**, **Paso inferior**, **Intro**, **V** | Mira el paso de Ortigales por debajo de las once entradas. Busca **Acceso 23**, **Acceso 7** o **Acceso 3** para cambiar de nivel. **W** avanza y **S** retrocede |
| **L**, **Acceso 4**, **Intro**, **V** | Cruza al número 4. Prueba **Arcos** para el 2 y **Portón 6** para la nave. Después de acercarte con **W** puedes regresar al vuelo con **V** |

[Todos los controles](../PrototipoWeb/VISITAR.txt) · [Plano con las dos hileras del Castrón](Capturas/Villa/PlanoCastron.jpg) · [Controles en pantalla](Capturas/Villa/Controles.jpg)

El mapa **M** mantiene el norte arriba. El radar de la esquina inferior izquierda gira con la vista a pie. La bandera rosa señala un destino temporal y su distancia en línea recta. La búsqueda **L** utiliza el inventario de lugares y las vías con nombre. Los anchos dibujados en el mapa son simbólicos. La entrada a pie se comprueba sobre vías próximas, con exclusión de túneles, puentes y obstáculos. No se han validado todos los itinerarios ni el derecho de paso en el terreno.

## Cómo interpretar las capas

![Cobertura de los estudios vista con la capa de avance](Capturas/Villa/Avance.jpg)

- **Modelo 3D** combina superficies de vuelo, materiales generados y piezas modeladas. Conserva elementos contemporáneos. Los interiores siguen fuera del alcance del paseo.
- **Ortofoto** muestra las imágenes oficiales sobre las alturas del terreno. Las sombras, árboles y vehículos captados en el vuelo permanecen en la foto aunque se oculten los objetos añadidos.
- **Avance** permite consultar cada parte. La marca de fachada indica que al menos un tramo cuenta con un estudio. El estado corresponde a la parte seleccionada. No equivale al acabado de la manzana ni de la vivienda completa.

El [inventario del navegador](../Pruebas/Visita/H07/Visita.json) registra 2.902 tramos, de los que 173 tienen una aproximación y 2.729 siguen pendientes. **Cero tramos cuentan con comprobación completa en calle.** La clasificación por parte cuenta 398 con volumen, 623 con estudio de cubierta sin estudio de frente, 102 con alguna fachada aproximada y ninguna validada en campo. Una cubierta y una fachada pueden referirse a la misma parte. En total el navegador identifica 657 partes con tratamiento de cubierta.

El [montaje de Blender](../Arte/Villa/Exterior/Puente.json) clasifica por el origen de la geometría. De las **1.123 partes**, 199 están reservadas a estudios, entre ellas 95 del lote de cubiertas del casco. Otras 541 usan el ajuste automático. Se conservan 383 volúmenes pendientes de ese ajuste. Las partes 0539, 0542, 0583 y 0587 se mantienen bajo sus detalles de superficie. El [registro de sustituciones](../Arte/Villa/Exterior/Alzados.json) explica dónde se retira la cubierta anterior al incorporar un edificio.

[Subida desde el aire](Capturas/Villa/SubidaAire.jpg) · [Cámara V07](Capturas/Villa/V07.png) · [El Salvador](Capturas/Villa/Salvador.jpg) · [Museo](Capturas/Villa/Museo.jpg)

## Coordenadas, terreno y fotografías

[Comparación con la maqueta de origen](../Arte/Geometria/control_blender.json) · [Relieve y fuentes del centro](Geometria.md) · [Imágenes del WMS y huellas SHA-256](../Arte/Referencias/IGN/Villa/Procedencia.json)

Las posiciones se expresan en metros con origen E 437250, N 4572050 y cota 900 m. Sistema ETRS89 / UTM 30N, **EPSG 25830**. En Blender los ejes locales son este, norte y altura. En Three.js son este, altura y sur. En Unreal se expresan en centímetros, norte, este y altura. Un punto correcto en los tres programas puede tener incertidumbre común en la observación original.

| Zona | Superficie y textura | Comprobación |
|---|---|---|
| Centro | Retícula de 0,50 m, parches de rasante, ortofoto PNOA de julio de 2023 | Control de encuentro con los cuatro lados del relieve ampliado |
| Villa | Recorte de 1.500 m. Malla transitable de 1.495 m entre extremos, a 1,25 m fuera del centro | Se han unido las cuatro teselas de 3.016 px de la edición HD con 2 m de margen por lado. La edición ligera usa una imagen de 1.500 px fuera del centro |
| Entorno | MDT05 con retícula variable y ortofoto de contexto sobre un cuadrado nominal de 5 km | La geometría continúa hasta los centros extremos a ±2.497,5 m. Su función es visual |

La densidad real de las imágenes puede ser menor que la de la solicitud WMS. **25 cm por píxel** describe el muestreo de la visita HD. El año de la consulta del mosaico no certifica el año de cada ortofoto. Las imágenes se proyectan en planta y pueden desplazarse de los aleros y estirarse sobre paredes verticales.

El vuelo de septiembre de 2025 aporta 19.049.108 retornos dentro del recorte. Para estudiar el suelo se reservó una fracción antes de interpolar. En las [744.723 observaciones de control](../Arte/Villa/Exterior/Control.json), la mediana del error vertical absoluto fue de 2,19 cm y el percentil 95 de 10,20 cm. El máximo llegó a 20,05 m en el entorno de los escarpes. A menos de 1,60 m de vías, con los filtros de la [prueba de proximidad](../Arte/Villa/diferencias.py), quedaron 33.293 muestras. La mediana pasó de 30,46 a 1,76 cm y el percentil 95 de 110,51 a 7,87 cm. Quedaron [29 discrepancias de más de un metro](../Arte/Villa/Exterior/Vias.csv) antes de ajustar los desniveles locales. La versión de producción aprovecha todos los apoyos admitidos. Los puntos reservados proceden del mismo vuelo y pueden compartir errores sistemáticos.

El [cierre de la malla](../Arte/Villa/Exterior/Lienzo.json) añade vértices en las aristas de transición y suelda 66.543 duplicados. La superficie física de Blender tiene 1.862.584 vértices y 3.723.702 triángulos. La unión conserva las cotas y no deja bordes interiores abiertos. En la copia que se dibuja hay dos recortes bajo las cubiertas 0566 y 0585. Se comprobaron las 287 aristas interiores de esos huecos. El [puente de geometría](../Arte/Villa/puente.mjs) lee directamente las funciones de terreno y arbolado de la visita.

## De la nube de puntos a las cubiertas

En el primer ajuste se incorporaron 346 cubiertas de las 538 candidatas. El séptimo hito extiende el estudio a 550. Los [estudios de fachadas](../Arte/Villa/Exterior/Alzados.json) sustituyen nueve de ellas. La tabla siguiente documenta la primera selección. Más abajo se muestran las mediciones del ajuste nuevo.

| Medida antes de los estudios específicos | Mediana | Percentil 95 | Máximo |
|---|---:|---:|---:|
| [Distancia vertical en 16.237 apoyos compatibles](../Arte/Villa/Exterior/Cobertura.json) | 2,09 cm | 16,25 cm | 0,804 m |
| Todos los 16.699 retornos reservados de clase 6 | 2,15 cm | 20,31 cm | 15,92 m |
| [Distancia en 3D a la envolvente](../Arte/Villa/Exterior/Distancias.json) | 2,02 cm | 19,48 cm | 2,31 m |

La tercera medida admite el encuentro con una pared vertical. Por eso puede ser muy inferior a la diferencia en altura. En una cornisa estrecha, el vuelo puede contener mediciones sobre dos planos. El control de [apoyo de los volúmenes](../Arte/Villa/Exterior/Contacto.json) compara 1.819.116 posiciones y corrige el contacto inferior de 60 elementos en aquella fase. La penetración local de la cubierta en el terreno y la alineación con el solar siguen requiriendo revisión.

### Las cubiertas fuera del centro en el hito 07

El [inventario de superficies](../Arte/Villa/Faldones/Resumen.json) distingue 397 cubiertas exteriores con 911 planos, 29.800,57 m² en planta y 479 encuentros de medianera. En 356 hay indicios de teja. La dirección sigue la pendiente de cada vertiente y la coloración se estima a partir de los vuelos. Se mantienen materiales provisionales cuando falta información. Los planos son un subconjunto de las cubiertas ensayadas. La [lista de sustituciones](../Arte/Villa/Exterior/Alzados.json) determina dónde da paso la envolvente automática a una malla de estudio.

El [contraste con la nube](../Arte/Villa/Faldones/Cotejo.json) incluye puntos de fachadas que caen bajo la proyección de una cubierta. Por eso se publican tanto la diferencia vertical con el tejado como la distancia tridimensional al conjunto de cubierta y paredes. Para los grupos E y F, 28 cubiertas, se utilizó también la cobertura anterior al decidir su incorporación. Los resultados miden el ajuste de la selección y tienen esa dependencia de los datos.

| Cobertura y medida | Puntos | Mediana | p95 | Máximo |
|---|---:|---:|---:|---:|
| Retornos reservados de 2025, diferencia vertical previa | 23.270 | 0,719 m | 4,694 m | 15,920 m |
| Mismos retornos, diferencia vertical actual | 23.270 | 0,023 m | 1,520 m | 15,880 m |
| Mismos retornos, distancia en 3D a la envolvente | 23.270 | 0,022 m | 0,274 m | 8,266 m |
| Segunda cobertura, diferencia vertical actual | 48.434 | 0,094 m | 2,928 m | 15,407 m |
| Segunda cobertura, distancia en 3D | 48.434 | 0,088 m | 0,468 m | 12,434 m |

En 2025 quedan 204 puntos a más de un metro de la envolvente y en la segunda cobertura quedan 827. El mayor desvío espacial de 2025 se da en la parte 0134. La cercanía de un retorno a una pared no acredita la altura del alero.

### Dirección de las tejas en el centro

| Antes del ajuste de la trama | Con la dirección de cada vertiente |
|---|---|
| ![Faldones del Castillo con la trama anterior](Capturas/Villa/TejaAnterior.jpg) | ![Teja orientada en la Barbacana](Capturas/Villa/BarbacanaAire.jpg) |

En el [lote del casco](../Arte/Villa/Casco/Control.json) quedan 95 partes y 27.324 triángulos. Los portales de Alfonso VI sustituyen las piezas 0580, 0581 y 0787. Se conserva [la malla de origen](../Arte/Geometria/Techos/partes.json) para poder contrastarlas. La [orientación de la teja](../Arte/Villa/Casco/Orientaciones.json) se estima en 196 planos de 80 partes con indicios compatibles.

En los modelos del taller se estudiaron [90.946 triángulos](../Arte/Villa/Canales/Estudio.json) del material de cubierta. La teja sigue 248 paños en 35 modelos, con 12.722 triángulos orientados y otros 175 que solo reciben el color. Se corrigieron 56 encuentros entre paños y se descartaron dos caras en conflicto. La [prueba del navegador](../Pruebas/Visita/Casco/Canales.json) comprueba la geometría y los ejes de textura. La escala del dibujo de cada pieza de teja sigue siendo una estimación.

[Detalle de tejas](Capturas/Villa/Teja.jpg) · [Plaza de España en el navegador](Capturas/Villa/EspanaAire.jpg) · [Cámara V03 de Blender](Capturas/Villa/V03.png) · [Cámara V04](Capturas/Villa/V04.png)

## Calles y fachadas añadidas

### San Bartolomé y La Picota

![Las dos rasantes y los balcones del Figón](Capturas/Villa/Figon.jpg)

El [estudio de dos rasantes](../Arte/Villa/SanBartolome/Bartolome.json) separa las cotas de los dos lados de un desnivel de hasta 3,12 m. En 164 controles, el percentil 95 vertical pasó de 1,207 a 0,084 m. La mayor discrepancia vertical junto a una vía fue de 2,119 m sobre una cara con 6,52 cm de distancia espacial. [Registro del paso en ambos sentidos](../Pruebas/Visita/Picota/SanBartolome.json).

El [Figón](../Arte/Villa/SanBartolome/Figon.json) abarca cuatro partes catastrales. Se ajustaron dos faldones y las proporciones de los alzados de los números 19, 21 y 23 a partir de tres vistas. El rótulo y los balcones se interpretaron en esas imágenes. Quedan por contrastar la fachada sur y la vigencia del rótulo. El [ensayo de La Picota](../Pruebas/Visita/Picota/Picota.json) cubre el paso de 47,35 m, 4,15 m de desnivel y 138 sondas de colisión.

### Campo de la Virgen y santuario de La Peña

[Fotografías de consulta](../Arte/Villa/LaPena/Referencias.json) · [Ajuste de las cámaras](../Arte/Villa/LaPena/Camaras.json) · [Lectura de las hiladas](../Arte/Villa/LaPena/Tendeles.json) · [Cruz y patio](../Arte/Villa/LaPena/Cruz.json)

El estudio distingue once cubiertas sobre seis partes del Catastro. En la [segunda cobertura, producto de 2017 con pasadas de 2018](../Arte/Villa/LaPena/Cobertura_anterior.json) se compararon 2.344 retornos de edificio. La mediana vertical pasó de 8,097 m a 5,42 cm. Quedan un máximo vertical de 23,47 m en la discontinuidad de la torre y 1,17 m de máximo en la distancia espacial a los planos y sus paredes.

En las 339 observaciones anteriores de la [rampa y su entorno](../Arte/Villa/LaPena/Rampa.json) el percentil 95 pasó de 30,55 a 7,73 cm. En los 55 puntos anteriores de la [escalera](../Arte/Villa/LaPena/Cotejo_escalones.json) la mediana vertical empeoró de 5,30 a 5,99 cm. La interpretación de los seis peldaños está abierta. La [prueba de marcha](../Pruebas/Visita/LaPena/Campo.json) recorre las entradas en ambos sentidos y sondea las colisiones. La reja cierra el paso al interior.

### Plaza del Castrón

[Dos fotografías y puntos de encaje](../Arte/Villa/Castron/Camaras.json) · [Cubiertas](../Arte/Villa/Castron/Cubiertas.json) · [Accesos](../Arte/Villa/Castron/Cotejo.json) · [Pruebas de paso](../Pruebas/Visita/Castron/Castron.json)

Las dos hileras miden unos 32,6 y 32,4 m. El hueco entre ellas varía de 17,52 a 17,54 m en la planta usada. Se han situado 32 huecos de ventana, cuatro portales, la rampa del 2 y las escaleras del 1, el 3 y el 4. Las medianas de ajuste del alzado fueron 4,04 y 2,97 píxeles. En el bloque par la mediana vertical de la cubierta empeoró de 2,33 a 2,75 cm. El nuevo modelo incorpora la cubierta común y sus faldones. La posición de los escalones sigue siendo una hipótesis de trabajo. Se probaron 156 recorridos a 30, 60 y 120 pasos de simulación por segundo.

### Ortigales, El Vado y la calle alta

| Desde la calle de Alfonso VI | Desde el paso inferior |
|---|---|
| ![Las pasarelas](Capturas/Villa/Ortigales22Vuelo.jpg) | ![El nivel inferior](Capturas/Villa/Ortigales23Inferior.jpg) |

La [hilera de tres partes](../Arte/Villa/Ortigales_ensayo.json) tiene 32 huecos en estudio, siete chimeneas y once accesos sobre la calle inferior. Los puntos de [dos vistas del Catastro](../Arte/Villa/Ortigales/Camaras.json) presentan errores cuadráticos medios de reproyección de 4,40 y 4,83 píxeles. Las cámaras aproximan las tomas. La revisión de los anchos, las alturas y el reparto de huecos en calle queda pendiente. El portal del 7 se ve excesivamente reflectante al acercarse. La foto deja en sombra el hueco y se ha conservado cerrado.

El [suelo de Ortigales](../Arte/Villa/Ortigales/Altimetria.json) se ha rehecho sobre 1.083 m². Sobre 1.301 puntos reservados de 2025 la diferencia absoluta de altura tiene un p95 de 3,88 cm y un máximo de 9,29 cm. En los 22 puntos de la rampa el p95 baja de 94,93 a 6,08 cm. En la comparación histórica de 483 puntos el p95 es de 35,44 cm y el máximo de 3,74 m.

Por encima se evalúan [los once tableros](../Arte/Villa/Ortigales/Apoyos.json) frente a 399 retornos. La mediana absoluta es de 2,52 cm, el p95 de 20,19 cm y el máximo de 1,13 m. El movimiento usa un perfil continuo sobre las tabicas visibles. En el navegador se conserva el nivel anterior al cambiar de vista o al abrir el mapa. La [prueba de paso](../Pruebas/Visita/Ortigales/Paso.json) incluye las once pasarelas, 22 bordes de baranda, 13 recorridos, 18 combinaciones de mando y frecuencia y 12 frenadas.

[Plaza](Capturas/Villa/Ortigales21Pie.jpg) · [Rampa](Capturas/Villa/Ortigales24Rampa.jpg) · [Portal 23](Capturas/Villa/Ortigales25Pie.jpg) · [Portal 7](Capturas/Villa/Ortigales26Pie.jpg) · [El Vado](Capturas/Villa/Ortigales28Pie.jpg)

### Los números pares de Alfonso VI

| Dos arcos y garaje | Entrada al 4 |
|---|---|
| ![El número 2](Capturas/Villa/Alfonso29Pie.jpg) | ![La escalera del número 4](Capturas/Villa/Alfonso32Pie.jpg) |

El [modelo de los números 2, 4 y 6](../Arte/Villa/Pares_ensayo.json) sustituye cuatro piezas y abre doce huecos en el exterior. Las [tres cámaras](../Arte/Villa/Pares/Camaras.json) ajustadas con imágenes del Catastro tienen errores de reproyección de 4,54, 5,97 y 8,98 píxeles. El portón retranqueado, las zonas ocultas del alero, las marcas del suelo y las acometidas son propuestas de trabajo. Falta modelar la cara de la Barbacana que se ve detrás del garaje.

En los 952 m² de la [acera y los patios](../Arte/Villa/Pares/Control.json), el p95 de altura frente a 737 puntos de 2025 empeora de 4,67 a 5,08 cm. En 402 puntos históricos mejora de 17,20 a 15,66 cm. Los seis puntos de la escalera del 4 arrojan un p95 de 3,04 cm después de consultar la reserva. Esa cifra describe el ajuste conseguido. Hace falta otra medición para validarlo. La [prueba de movimiento](../Pruebas/Visita/Pares/Paso.json) incluye siete recorridos, seis protecciones laterales, 16 contactos con obstáculos y 24 combinaciones de mando y frecuencia.

[En vuelo](Capturas/Villa/Alfonso29Vuelo.jpg) · [Fachada del 4](Capturas/Villa/Alfonso30Pie.jpg) · [Portón del 6](Capturas/Villa/Alfonso33Pie.jpg) · [Fondo del garaje](Capturas/Villa/Alfonso35Pie.jpg) · [En Blender V29](Capturas/Villa/V29.png) · [En Blender P29](Capturas/Villa/P29.png)

## Materiales y vegetación

Los [materiales métricos](../Arte/Villa/Texturas/Materiales.json) incluyen color y mapas de relieve aparente y rugosidad de teja, mampostería, sillería, revoco y pavimentos. En la galería y la torre se han usado proporciones y ritmos leídos en fotografías. Una escala de textura correcta no garantiza el aparejo exacto de cada piedra. Los [estudios de Barbacana](../Arte/Calzada/Adoquin/Hiladas.json) también son provisionales. Las capas de taller anteriores se conservan para comparar el cambio.

La estimación de copas cruza alturas, primer retorno, retornos múltiples, rojo e infrarrojo próximo. El índice obtenido sirve de indicio de vegetación y carece de calibración radiométrica. El [ensayo de reserva](../Arte/Villa/Vegetacion/Cotejo.json) deja 436.935 observaciones de vegetación alta fuera del ajuste. La envolvente de los grupos cubre el 90,67 % del subconjunto compatible y el 84,85 % del total reservado. La altura de la envolvente tiene diferencias importantes junto a los cortados. El percentil 95 de la diferencia absoluta frente al primer retorno es de unos 9,46 m. La [tabla de producción](../Arte/Villa/Vegetacion/Lecturas.json) contiene 13.903 grupos. El [ajuste del Castrón](../Arte/Villa/Castron/Copas.json) añade uno en la visita. **Los 13.904 grupos no son un censo de árboles ni una identificación de especies.**

## Pruebas y repetición

[Visita ligera](../Pruebas/Visita/H07/Ligera.json) · [Visita HD](../Pruebas/Visita/H07/Visita.json) · [Mapa en el juego](../Pruebas/Visita/H07/Juego.json) · [Ampliación](../Pruebas/Visita/H07/Ampliacion.json) · [Detalle en movimiento](../Pruebas/Visita/H07/Detalle.json) · [Reapertura de Blender](../Pruebas/Visita/H07/Montaje.json)

- Cada ZIP de visita pasó 172 comprobaciones y generó 91 vistas en Chromium. Se cotejaron 55 GLB, tres capas numéricas, el cambio de vista, la orientación, el mapa, el retorno a pie, las opciones de luz y el ajuste de los mandos a distintos tamaños.
- Se comprobó el mapa de **Jugar.html** con 17 controles. La entrada y la vuelta entre modos mantienen la posición y el estado. Las pruebas de guion de la entrega anterior permanecen [identificadas aparte](Pruebas.md).
- Las dos entradas admitidas por **Ampliar.html** generaron los dos HTML finales con sus huellas esperadas. Se rechazó un ZIP incompatible. Las pruebas de navegador sirven las páginas en memoria sobre un origen local de prueba y deniegan conexiones externas. Queda por probar la apertura por doble clic en Windows.
- En 36 posiciones fijas a 973 × 547, el fotograma recuperado al detenerse coincide con el de partida. En movimiento cambia el detalle de las superficies lejanas y se reutiliza el mapa de sombras hasta que hay que renovarlo.
- El estudio en Blender 4.3.2 se reabrió con seis bibliotecas relativas, 119 referencias de imagen y 72 cámaras. Los renders de Blender y las imágenes de Three.js tienen cámaras correspondientes y materiales y motores de iluminación propios.
- En la [actualización de la galería](../Pruebas/Visita/H07/Apertura.json) se reconstruyó el mismo HTML desde cada entrada compatible y se rechazaron tres ficheros de prueba. Para instalar la visita desde GitHub solo hacen falta los dos ZIP del principio.
- El lote nativo incorpora la geometría de los dos lados de la calle. La prueba de C++ se realiza sin motor. Quedan pendientes el apoyo de los tableros, la visita libre y la medición en [Unreal](Unreal.md).

### Repetir desde la raíz

Con Python 3.11 o posterior, Blender 4.3, Node compatible con el proyecto, npm, GCC, Chromium y Playwright para Python, usa una copia nueva. Las comprobaciones de C++ portátil están preparadas para Linux.

```sh
python Herramientas/restaurar.py --todo
python Herramientas/restaurar.py --todo --verificar
python Herramientas/enlaces.py --detalle
cd PrototipoWeb
npm ci --ignore-scripts
node build.mjs --visita
node build.mjs
cd ..
python Pruebas/hito.py --logica --blender --nativo --navegador
```

El control básico `python Pruebas/hito.py` solo necesita el grupo `--web`. La herramienta `python Herramientas/ediciones.py Destino` reproduce los dos ZIP HD a partir de las dos descargas del repositorio. Usa un directorio nuevo. La compresión de los ZIP puede variar entre revisiones de zlib. Se coteja el contenido descomprimido.

La [instalación parcial de Blender en Windows](../Blender/LEEME.md) conserva las copias anteriores. El grupo de PowerShell se ha ejecutado de forma aislada. El [registro de ensamblaje](../Pruebas/Ensamblaje.json) distingue el montaje territorial del central y el archivo de Unreal.

## Rendimiento

En Chromium 156.0.8078.79 sobre Linux se midieron 26 intervalos de presentación por punto, sin guardar fotogramas y tras descartar los primeros de cada movimiento. Se utilizó ANGLE sobre Mesa llvmpipe, dos hilos de CPU compartida y MSAA desactivado. Procesador comunicado por el sistema, AMD EPYC 9V74 80-Core Processor. El recorrido usa flecha derecha en la órbita sobre el casco y W en el resto. La distancia cubierta en este número de cuadros depende de los intervalos de presentación y de los obstáculos. El entorno comparte CPU con conversiones y otras pruebas. Son pasadas cortas y el p99 muestral coincide con el máximo.

**La ejecución sobre CPU queda por debajo de 30 fps.** La frecuencia del control es independiente de la presentación. Los tiempos de GPU real y de Unreal Engine quedan sin medir.

### Ventana de 1280 × 720 píxeles

Carga de 43,18 s desde el lanzamiento del navegador. Resoluciones internas observadas durante el movimiento en estas pruebas de presentación, 973 × 547.

| Lugar | FPS | Mediana ms | p95 ms | p99 ms | Máx. ms | Más de 33,33 ms % | Más de 16,67 ms % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Casco | 1,66 | 541,65 | 983,30 | 1483,30 | 1483,30 | 96,2 | 100,0 |
| Cenital | 2,76 | 350,00 | 483,40 | 516,60 | 516,60 | 100,0 | 100,0 |
| Trigo | 3,31 | 283,30 | 449,90 | 483,30 | 483,30 | 100,0 | 100,0 |
| Subida | 3,52 | 266,60 | 466,70 | 483,40 | 483,40 | 100,0 | 100,0 |
| España | 4,01 | 233,30 | 383,30 | 383,40 | 383,40 | 100,0 | 100,0 |
| Barbacana | 3,14 | 300,00 | 416,60 | 483,40 | 483,40 | 100,0 | 100,0 |
| Azogue | 2,94 | 308,35 | 549,90 | 616,60 | 616,60 | 100,0 | 100,0 |
| Museo | 3,98 | 233,35 | 433,30 | 450,00 | 450,00 | 100,0 | 100,0 |
| Paseo | 3,70 | 250,00 | 400,00 | 466,60 | 466,60 | 100,0 | 100,0 |
| Escalera | 3,11 | 316,60 | 416,60 | 500,00 | 500,00 | 100,0 | 100,0 |
| Rampa | 2,98 | 316,70 | 416,70 | 433,40 | 433,40 | 100,0 | 100,0 |
| Castrón | 4,06 | 233,35 | 366,70 | 450,00 | 450,00 | 100,0 | 100,0 |
| Ortigales | 3,22 | 283,35 | 550,00 | 566,70 | 566,70 | 100,0 | 100,0 |
| Pasarelas | 3,22 | 300,00 | 500,00 | 683,30 | 683,30 | 96,2 | 100,0 |
| Paso inferior | 2,98 | 300,00 | 533,20 | 650,00 | 650,00 | 100,0 | 100,0 |
| Cuesta de Ortigales | 3,55 | 275,05 | 399,90 | 450,00 | 450,00 | 100,0 | 100,0 |
| Acceso 7 | 4,08 | 233,30 | 399,90 | 450,10 | 450,10 | 100,0 | 100,0 |
| Arcos | 3,51 | 283,30 | 316,70 | 383,20 | 383,20 | 100,0 | 100,0 |
| Acceso 4 | 3,49 | 283,30 | 366,70 | 383,30 | 383,30 | 100,0 | 100,0 |
| Taller · portón | 3,41 | 266,70 | 500,00 | 566,60 | 566,60 | 100,0 | 100,0 |
| Garaje | 3,08 | 283,40 | 533,40 | 650,00 | 650,00 | 100,0 | 100,0 |

### Ventana de 1920 × 1080 píxeles

Carga de 37,29 s desde el lanzamiento del navegador. Resoluciones internas observadas durante el movimiento en estas pruebas de presentación, 980 × 551.

| Lugar | FPS | Mediana ms | p95 ms | p99 ms | Máx. ms | Más de 33,33 ms % | Más de 16,67 ms % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Casco | 1,79 | 516,70 | 833,30 | 1199,90 | 1199,90 | 96,2 | 100,0 |
| Cenital | 2,60 | 366,70 | 500,00 | 516,70 | 516,70 | 100,0 | 100,0 |
| Trigo | 3,47 | 283,30 | 366,60 | 400,10 | 400,10 | 100,0 | 100,0 |
| Subida | 3,56 | 266,60 | 383,30 | 500,00 | 500,00 | 100,0 | 100,0 |
| España | 3,40 | 283,30 | 433,20 | 483,30 | 483,30 | 100,0 | 100,0 |
| Barbacana | 2,89 | 341,65 | 433,30 | 449,90 | 449,90 | 100,0 | 100,0 |
| Azogue | 2,83 | 333,35 | 483,30 | 550,00 | 550,00 | 100,0 | 100,0 |
| Museo | 3,54 | 250,00 | 500,00 | 633,40 | 633,40 | 100,0 | 100,0 |
| Paseo | 3,17 | 283,30 | 533,30 | 650,00 | 650,00 | 100,0 | 100,0 |
| Escalera | 2,93 | 316,70 | 499,90 | 533,40 | 533,40 | 100,0 | 100,0 |
| Rampa | 2,89 | 333,30 | 416,60 | 533,20 | 533,20 | 100,0 | 100,0 |
| Castrón | 4,02 | 233,30 | 433,30 | 516,60 | 516,60 | 100,0 | 100,0 |
| Ortigales | 3,50 | 266,70 | 400,00 | 516,60 | 516,60 | 100,0 | 100,0 |
| Pasarelas | 3,31 | 283,35 | 433,40 | 516,60 | 516,60 | 100,0 | 100,0 |
| Paso inferior | 2,54 | 350,00 | 550,00 | 566,70 | 566,70 | 100,0 | 100,0 |
| Cuesta de Ortigales | 3,06 | 316,70 | 483,30 | 516,60 | 516,60 | 96,2 | 96,2 |
| Acceso 7 | 3,58 | 266,65 | 450,00 | 483,30 | 483,30 | 100,0 | 100,0 |
| Arcos | 2,85 | 333,30 | 550,00 | 583,30 | 583,30 | 100,0 | 100,0 |
| Acceso 4 | 3,26 | 300,00 | 366,70 | 433,30 | 433,30 | 100,0 | 100,0 |
| Taller · portón | 3,60 | 266,75 | 383,30 | 400,00 | 400,00 | 100,0 | 100,0 |
| Garaje | 3,42 | 283,30 | 383,30 | 516,70 | 516,70 | 100,0 | 100,0 |

[Mediciones de 720p](../Pruebas/Visita/H07/720.json) · [Mediciones de 1080p](../Pruebas/Visita/H07/1080.json) · [Núcleo portátil](../Pruebas/UE/Coste.txt)

```sh
MESA=1 LP_NUM_THREADS=2 python Pruebas/Visita/rendimiento.py PrototipoWeb/Visitar.html Medida720 26 1280 720 --principal --pena --castron --ortigales
MESA=1 LP_NUM_THREADS=2 python Pruebas/Visita/rendimiento.py PrototipoWeb/Visitar.html Medida1080 26 1920 1080 --principal --pena --castron --ortigales
```

En una copia nueva se comprobaron 2.135 archivos. Se añadieron 2.134 en la primera extracción y cero al repetir la operación. El proyecto pasó de 1,90 GB a 4,10 GB antes de instalar dependencias. El instalador libera el ZIP temporal de cada grupo al terminar de leerlo. La [verificación de la entrega](../Pruebas/Verificacion_07.json) coteja las dos modalidades, los lotes del territorio y el estudio de Blender. Se incluyen diez pruebas de lógica, dos de C++ portátil y las huellas de la distribución del editor. Quedan pendientes la compilación, la ejecución y la medición dentro de Unreal Engine 5.5.
