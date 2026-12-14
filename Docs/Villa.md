# Una vuelta por Sepúlveda · Hito 06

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

[Todos los controles](../PrototipoWeb/VISITAR.txt) · [Plano con las dos hileras del Castrón](Capturas/Villa/PlanoCastron.jpg) · [Controles en pantalla](Capturas/Villa/Controles.jpg)

El mapa **M** mantiene el norte arriba. El radar de la esquina inferior izquierda gira con la vista a pie. La bandera rosa señala un destino temporal y su distancia en línea recta. La búsqueda **L** utiliza el inventario de lugares y las vías con nombre. Los anchos dibujados en el mapa son simbólicos. La entrada a pie se comprueba sobre vías próximas, con exclusión de túneles, puentes y obstáculos. No se han validado todos los itinerarios ni el derecho de paso en el terreno.

## Cómo interpretar las capas

![Cobertura de los estudios vista con la capa de avance](Capturas/Villa/Avance.jpg)

- **Modelo 3D** combina superficies de vuelo, materiales generados y piezas modeladas. Conserva elementos contemporáneos. Los interiores siguen fuera del alcance del paseo.
- **Ortofoto** muestra las imágenes oficiales sobre las alturas del terreno. Las sombras, árboles y vehículos captados en el vuelo permanecen en la foto aunque se oculten los objetos añadidos.
- **Avance** permite consultar cada parte. La marca de fachada indica que al menos un tramo cuenta con un estudio. El estado corresponde a la parte seleccionada. No equivale al acabado de la manzana ni de la vivienda completa.

El [inventario del navegador](../Pruebas/Visita/H06/Visita.json) registra 2.902 tramos, de los que 157 tienen una aproximación y 2.745 siguen pendientes. **Cero tramos cuentan con comprobación completa en calle.** La clasificación por parte cuenta 603 con volumen, 424 con estudio de cubierta sin estudio de frente, 96 con alguna fachada aproximada y ninguna validada en campo. Una cubierta y una fachada pueden referirse a la misma parte. En total el navegador identifica 452 partes con tratamiento de cubierta.

El [montaje de Blender](../Arte/Villa/Exterior/Puente.json) clasifica por el origen de la geometría. De las **1.123 partes**, 195 están reservadas a estudios, entre ellas 98 del lote de cubiertas del casco. Otras 340 usan el ajuste automático. Se conservan 588 volúmenes pendientes de ese ajuste. Las partes 0539, 0542, 0583 y 0587 se mantienen bajo sus detalles de superficie. El [registro de sustituciones](../Arte/Villa/Exterior/Alzados.json) explica dónde se retira la cubierta anterior al incorporar un edificio.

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

El [cierre de la malla](../Arte/Villa/Exterior/Lienzo.json) añade vértices en las aristas de transición y suelda 65.027 duplicados. La superficie física de Blender tiene 1.864.194 vértices y 3.726.922 triángulos. La unión conserva las cotas y no deja bordes interiores abiertos. En la copia que se dibuja hay dos recortes bajo las cubiertas 0566 y 0585. Se comprobaron las 287 aristas interiores de esos huecos. El [puente de geometría](../Arte/Villa/puente.mjs) lee directamente las funciones de terreno y arbolado de la visita.

## De la nube de puntos a las cubiertas

De 538 candidatas se incorporaron 346 cubiertas al primer ajuste. Los [estudios posteriores del Figón, La Peña y el Castrón](../Arte/Villa/Exterior/Alzados.json) reemplazan seis de ellas. Se contrastaron alturas antes y después en puntos reservados, incluyendo los descartes en el cálculo bruto.

| Medida antes de los estudios específicos | Mediana | Percentil 95 | Máximo |
|---|---:|---:|---:|
| [Distancia vertical en 16.237 apoyos compatibles](../Arte/Villa/Exterior/Cobertura.json) | 2,09 cm | 16,25 cm | 0,804 m |
| Todos los 16.699 retornos reservados de clase 6 | 2,15 cm | 20,31 cm | 15,92 m |
| [Distancia en 3D a la envolvente](../Arte/Villa/Exterior/Distancias.json) | 2,02 cm | 19,48 cm | 2,31 m |

La tercera medida admite el encuentro con una pared vertical. Por eso puede ser muy inferior a la diferencia en altura. En una cornisa estrecha, el vuelo puede contener mediciones sobre dos planos. El control de [apoyo de los volúmenes](../Arte/Villa/Exterior/Contacto.json) compara 1.819.116 posiciones y corrige el contacto inferior de 60 elementos en aquella fase. La penetración local de la cubierta en el terreno y la alineación con el solar siguen requiriendo revisión.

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

## Materiales y vegetación

Los [materiales métricos](../Arte/Villa/Texturas/Materiales.json) incluyen color y mapas de relieve aparente y rugosidad de teja, mampostería, sillería, revoco y pavimentos. En la galería y la torre se han usado proporciones y ritmos leídos en fotografías. Una escala de textura correcta no garantiza el aparejo exacto de cada piedra. Los [estudios de Barbacana](../Arte/Calzada/Adoquin/Hiladas.json) también son provisionales. Las capas de taller anteriores se conservan para comparar el cambio.

La estimación de copas cruza alturas, primer retorno, retornos múltiples, rojo e infrarrojo próximo. El índice obtenido sirve de indicio de vegetación y carece de calibración radiométrica. El [ensayo de reserva](../Arte/Villa/Vegetacion/Cotejo.json) deja 436.935 observaciones de vegetación alta fuera del ajuste. La envolvente de los grupos cubre el 90,67 % del subconjunto compatible y el 84,85 % del total reservado. La altura de la envolvente tiene diferencias importantes junto a los cortados. El percentil 95 de la diferencia absoluta frente al primer retorno es de unos 9,46 m. La [tabla de producción](../Arte/Villa/Vegetacion/Lecturas.json) contiene 13.903 grupos. El [ajuste del Castrón](../Arte/Villa/Castron/Copas.json) añade uno en la visita. **Los 13.904 grupos no son un censo de árboles ni una identificación de especies.**

## Pruebas y repetición

[Visita ligera](../Pruebas/Visita/H06/Ligera.json) · [Visita HD](../Pruebas/Visita/H06/Visita.json) · [Mapa en el juego](../Pruebas/Visita/H06/Juego.json) · [Ampliación](../Pruebas/Visita/H06/Ampliacion.json) · [Detalle en movimiento](../Pruebas/Visita/H06/Detalle.json) · [Reapertura de Blender](../Pruebas/Visita/H06/Montaje.json)

- Cada ZIP de visita pasó 92 comprobaciones en Chromium. Se cotejaron 53 GLB, tres capas numéricas, el cambio de vista, la orientación, el mapa, el retorno a pie, las opciones de luz y el ajuste de los mandos a distintos tamaños.
- Se comprobó el mapa de **Jugar.html** con 17 controles. La entrada y la vuelta entre modos mantienen la posición y el estado. Las pruebas de guion de la entrega anterior permanecen [identificadas aparte](Pruebas.md).
- Las dos entradas admitidas por **Ampliar.html** generaron los dos HTML finales con sus huellas esperadas. Se rechazó un ZIP incompatible. Las pruebas de navegador sirven las páginas en memoria sobre un origen local de prueba y deniegan conexiones externas. Queda por probar la apertura por doble clic en Windows.
- En 21 posiciones fijas a 973 × 547, el fotograma recuperado al detenerse coincide con el de partida. En movimiento cambia el detalle de las superficies lejanas y se reutiliza el mapa de sombras hasta que hay que renovarlo.
- El estudio en Blender 4.3.2 se reabrió con cuatro bibliotecas relativas, 75 referencias de imagen y 42 estaciones. Los renders de Blender y las imágenes de Three.js tienen cámaras correspondientes y materiales y motores de iluminación propios.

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

Las dos pasadas de la visita HD usaron Chromium 156.0.8078.79 en Linux con ANGLE, Mesa llvmpipe y dos hilos de CPU compartida. Los tamaños 720p y 1080p corresponden a la ventana. Al mover la cámara el juego redujo el lienzo interno a 973 × 547 y 980 × 551 respectivamente. Se desactivó MSAA. La prueba incluye 36 intervalos de presentación por lugar, sin guardar imágenes, tras descartar los primeros fotogramas de movimiento. Se mantuvo la flecha derecha al girar sobre el casco y W en los demás recorridos. El avance físico puede diferir entre pasadas.

| Vista | 720p fps | Mediana ms | p95 ms | 1080p fps | Mediana ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Casco | 1,96 | 449,95 | 1433,30 | 1,91 | 466,70 | 966,60 |
| Cenital | 2,75 | 333,30 | 749,90 | 2,67 | 333,40 | 683,40 |
| Trigo | 3,59 | 250,05 | 516,70 | 3,26 | 283,40 | 516,60 |
| Subida | 4,03 | 241,65 | 333,40 | 3,25 | 266,70 | 599,90 |
| Paseo | 3,96 | 216,70 | 500,00 | 3,37 | 266,60 | 566,60 |
| Escalera | 3,13 | 283,35 | 550,00 | 2,55 | 358,30 | 616,60 |
| Rampa | 3,01 | 316,60 | 583,30 | 2,82 | 316,70 | 550,00 |
| Castrón | 4,48 | 200,00 | 416,60 | 3,25 | 266,65 | 600,00 |

La carga, desde el lanzamiento del navegador hasta que estuvo lista la escena, duró 34,58 y 32,55 segundos. La memoria JavaScript comunicada entonces fue de 501 y 531 MB. Quedan fuera las asignaciones del controlador gráfico. La frecuencia se calcula como 1.000 dividido por el intervalo medio en milisegundos. Todos los intervalos superaron 33,33 ms. **Esta máquina queda lejos de los 30 fps.** Falta medir con tarjeta gráfica física, con el suavizado habitual y con dispositivos móviles reales. Los tiempos de presentación tampoco aíslan el coste de la GPU.

Los registros de [720p](../Pruebas/Visita/H06/720.json) y [1080p](../Pruebas/Visita/H06/1080.json) incluyen la huella del HTML, las posiciones, los triángulos, las llamadas de dibujo y los tiempos individuales. Para repetir en Linux usa la visita HD generada arriba.

```sh
MESA=1 LP_NUM_THREADS=2 python Pruebas/Visita/rendimiento.py PrototipoWeb/Visitar.html Resultados/720 36 1280 720 --pena --castron
MESA=1 LP_NUM_THREADS=2 python Pruebas/Visita/rendimiento.py PrototipoWeb/Visitar.html Resultados/1080 36 1920 1080 --pena --castron
```

En la [comprobación de la entrega](../Pruebas/Verificacion_06.json) se extrajeron 2.118 archivos en una copia de ensayo y cero adicionales al repetir el montaje. Se verificaron los HTML de ambas modalidades, la edición ligera, Blender, cinco pruebas de geometría y movimiento, los 355 archivos de origen del proyecto de Unreal y las dos baterías de C++ portátil. Quedan pendientes la compilación, ejecución y medición dentro de Unreal Engine 5.
