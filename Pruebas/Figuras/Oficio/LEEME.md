# El paño y la recua

Abre [Comparar.html](Comparar.html) para pasar entre doce encuadres de las figuras de **Sepúlveda · El peso del agua**. Desplaza la línea con el ratón, el dedo o el teclado. Inicio y Fin aíslan cada lado. La [captura de la revisión](Revision.png) muestra la comparación del rostro y cinco instantes del gesto.

El visor muestra lecturas a la misma distancia, con idéntica postura y luz. Las dos fuentes principales son [la versión inicial](A/) y [el acabado actual de Three.js](B/). En siete vistas puedes seleccionar [Color GLB](C/). Es una simulación en Three.js del color lineal, las normales y el material mate que lleva el GLB, sobre la pose de la prueba. Para ver las diferencias con la escena de calle consulta las [capturas del juego](Calle/).

## Lectura a pie de calle

La versión inicial perdía el relieve de la cara, los puños y el arreo en sombra. Se trabajó con tres criterios.

- Que los ojos, las manos y el borde del saco se distinguieran durante el porte.
- Que la ropa permitiera reconocer los oficios y la recua desde la cámara de seguimiento.
- Que el gesto y los pliegues conservaran los mismos contactos de la prueba de movimiento.

Elvira y su hermano Martín comparten una orla de rombos con la manta de la mula. Inés y Domingo llevan dos líneas de hilo claro. La capa de Sancha tiene una espiga. La tela gastada que cubre la albarda conserva costuras de saco. Se eligieron motivos propios para esta ficción. El diseño no acredita una prenda concreta de la Sepúlveda de 1300.

Se descartó una primera trama que exageraba las diagonales del saco y convertía el vellón en celdas demasiado regulares. La versión conservada mezcla tres proyecciones de lana según la orientación de la superficie. La trama de la saya usa sus coordenadas antes de la flexión para seguir los bajos durante la marcha.

Las manos todavía tienen los dedos agrupados. El relieve de los nudillos, las hebras, las puntadas y los párpados son detalles de superficie. Los rostros conservan el perfil angular del modelo. Faltan anatomía facial detallada, articulación de los dedos, expresiones de conversación y documentación histórica de la indumentaria.

## Qué llega a cada motor

| Acabado | Three.js | GLB para Unreal |
|---|---|---|
| Oclusión de proximidad, luz local y tinte del paño | Color por vértice | Incluidos en COLOR_0 |
| Normales continuas en las formas ovaladas | Sí | Incluidas en NORMAL |
| Sarga, pelo, rizo de la lana y textura de cuero | Mapa generado de 256 × 256 con cuatro canales y filtros de reducción | Solo la variación de color por vértice |
| Rombos, espiga, orillos y costuras | Dibujo del material en coordenadas locales | Vivo y modulación del borde por vértice |
| Brillo del ojo | Reflejo fino y rugosidad de superficie | Aproximación por vértice |
| Parpadeo | Elvira y siete personajes de diálogo, con el reloj de simulación | Pendiente |

La columna GLB describe el contenido directo de cada malla. El [ensayo de Unreal](../../../Docs/Unreal.md) añade al color un material opcional, `M_Tejido`, con un [mapa de cuatro canales](../../UE/Tramas.tga) y un [programa propio](../../../Content/Python/Tejidos.ush). La proyección de la trama se ha simplificado para ese motor. El aspecto final requiere validación dentro de Unreal.

El horneado se ejecutó en Blender 4.3.2 con [hornear.py](hornear.py) y el árbol de triángulos de cada pieza articulada. Se agruparon los polos y las costuras de posiciones coincidentes. Se trazaron 64 rayos por posición única, con más muestras hacia la normal. La contribución se atenúa con la distancia hasta 3,6 a 16,4 cm, según la pieza. Los rayos se calcularon dentro de la cabeza, el antebrazo, el torso o el objeto correspondiente. Esta separación evita congelar sobre una mano la sombra de un saco que puede quedar en el carro.

El [registro del horneado](horneado.json) recoge 1 313 152 rayos para 51 geometrías distintas, reutilizadas entre personajes. [oclusionFiguras.json](../../../PrototipoWeb/oclusionFiguras.json) ocupa 61 631 bytes. La muestra procedural se comparte entre cinco variantes de material. El atributo de coordenadas y tipo de superficie supone 737 152 bytes en los 16 modelos de referencia. Los extras en escena pueden repetir geometría.

Se comprobaron los 16 GLB actualizados contra los índices, las posiciones, las normales y los colores al exportar. Los colores lineales se acotan al intervalo 0–1 del GLB. En 1 693 de los 46 072 vértices se limitó algún componente. El [control de conservación](conservacion.json) registra la huella de cada fichero, el cambio reversible de material en 21 grupos y 421 repeticiones del mismo instante por personaje. El gesto dura 0,243 segundos y queda quieto al detener el reloj. Los cinco ciclos de marcha mantienen sus [rangos originales](../comparacion_ciclos.json). Queda por comprobar el aspecto dentro de Unreal Engine.

## Qué se midió

Con [validar.mjs](validar.mjs) se compararon **2 512 poses** de los 16 modelos. Para cada uno se tomaron 157 instantes sobre una superficie sintética inclinada con un desnivel local. La prueba incluye ambas posiciones de carga, los agarres, las matrices mundiales y 31 posturas de Elvira al inclinarse sobre el saco. La comparación binaria de índices, posiciones, jerarquía, visibilidad y transformaciones resultó idéntica. Los atributos de color y normal cambiaron según lo previsto. El [registro](invariantes.json) conserva las huellas SHA-256. En total se mantuvieron 46 072 vértices, 70 560 triángulos y 188 piezas visibles en reposo. La mula se cuenta sin carga y los dos sacos se cuentan una vez cada uno.

La trama y los brillos se funden gradualmente con el color local entre 3,125 y 4,53 m del fragmento a la cámara. Al separarse 6 m en planta del pivote se usa el programa de material simple. Se deja margen para la longitud de la cabeza de la mula. [distancia.py](distancia.py) compara el búfer RGBA antes de comprimirlo. A 5 m, el morro de frente aún mostraba 7 419 píxeles distintos entre las dos variantes, 2 089 con diferencias superiores a 5 niveles. A 6 m se hicieron diez pares de imágenes al sol o con iluminación de cielo. En 7 387 200 píxeles comparados cambió un solo píxel, hasta 3 niveles de 255. Se conserva el [registro completo](umbral.json) y la pareja de la mula con material [simple](umbral_simple.jpg) y [de detalle](umbral_detalle.jpg).

### Coste de renderizado de figuras aisladas

Chromium 156, WebGL 2, 1 080 × 684 píxeles y antialias. Cada programa se dibujó al menos una vez antes de medir. Se alternó el orden de las dos versiones entre vistas. Cada lectura mide un dibujo y la espera hasta leer un píxel. Las dos variantes mantienen el número de llamadas y triángulos en los doce encuadres. Se excluyen el mapa, la lógica de la misión, el arranque y la compresión JPEG.

| Mediana en ms | SwiftShader inicial | SwiftShader actual | Mesa inicial | Mesa actual |
|---|---:|---:|---:|---:|
| Seguimiento a 3,54 m, figura de espaldas | 34,9 | 36,3 | 14,1 | 15,5 |
| Manos y saco | 37,1 | 95,5 | 17,7 | 33,4 |
| Rostro | 33,1 | 97,8 | 15,8 | 20,7 |
| Mula | 27,9 | 96,3 | 9,9 | 18,7 |
| Dos ovejas | 39,8 | 102,5 | 10,7 | 19,1 |
| Elvira y mula en marcha | 88,3 | 118,2 | 20,0 | 33,2 |
| Conjunto de lecturas | 34,95 | 96,50 | 15,35 | 22,00 |

Los datos de [SwiftShader](capturas.json) contienen cinco lecturas por vista y versión. Los de [Mesa llvmpipe](mesa.json) contienen siete. Ambos dibujan por CPU en una máquina compartida. Los primeros planos son más caros, en particular cuando el saco y la ropa ocupan gran parte del encuadre. La [medición anterior](medicionPrevia.json) corresponde al ensayo de un programa común sin especialización. Se hizo bajo otra carga de CPU y se conserva solo como diagnóstico. Sigue pendiente medir las frecuencias y las caídas de tiempo de cuadro en los equipos de juego previstos.

## Las cuatro transferencias en el juego web

Se abrió una copia íntegra del HTML con el reloj de control de calidad detenido entre muestras. La [ficha de la compilación](Calle/capturas.json) conserva la huella SHA-256, el motor gráfico y los tiempos exactos. El ensayo toma las posiciones de las partidas 05 y 06 y varía el reparto de los dos sacos para comprobar cada costado. La prueba elige la acción mediante el menú de interacción y avanza la simulación hasta cinco momentos de cada traslado. Durante el gesto se conserva la distribución anterior. Al completar la acción se comprobó el destino del saco, la posición del otro y el autoguardado.

En el [primer encuadre del puesto](camaraPrevia.jpg), el nivel de detalle aún dependía de la cámara jugable. La orla de Inés y parte del tejido desaparecían durante el contraplano. Se corrigió calculando la distancia después de colocar la cámara temporal. En el [encuadre revisado](Calle/descargarS2_camina.jpg) se distinguen la cenefa de Inés, el rombo de Elvira, la dirección del tejido del saco y la sombra de las manos. También se conserva la [vista del segundo saco sobre la albarda](Calle/cargarS2_deja.jpg). Las últimas tomas corresponden a la revisión del alumbrado de la escena y de las posiciones de partida de la mula.

En estas 20 muestras de la escena completa, a 1 280 × 720 con llvmpipe y lectura de un píxel, la mediana fue de 911,5 ms y el intervalo de 646,7 a 3 384,6 ms. Ordenando las muestras y tomando el primer valor que cubre cada porcentaje, el percentil 95 fue de 1 348,9 ms y el 99 correspondió al máximo. Las 20 muestras superaron 16,67 ms. El contador al final del dibujo registró entre 79 192 y 199 219 triángulos y de 137 a 355 llamadas. El ensayo salta entre instantes, incluye la primera aparición de cada plano y hace una lectura síncrona tras cada dibujo. Son tiempos de una CPU compartida durante la toma de capturas. La fluidez del recorrido continuo y el rendimiento en GPU requieren medición aparte.

### El saco al sol y a la sombra

Se eligieron dos planos de la marcha, uno al salir del carro y otro entre los clientes del puesto. El [control de luz](contraste.json) conserva las coordenadas de las zonas examinadas, los tiempos y las huellas SHA-256. En cada rectángulo se midió la diferencia entre los percentiles 95 y 5 de luma, en una escala de 0 a 255. La medida describe el intervalo entre tonos oscuros y claros en el JPEG. Un valor mayor también puede deberse a bordes o a compresión.

| Plano | Saco | Mano | Rostro de Elvira | Cenefa de Elvira | Saya |
|---|---:|---:|---:|---:|---:|
| Corral [antes](ControlLuz/cargarS1_camina.jpg) y [después](Calle/cargarS1_camina.jpg) | 42,7 → 47,1 | 41,5 → 44,1 | 97,5 → 98,1 | 92,8 → 95,8 | 23,2 → 24,5 |
| Puesto [antes](ControlLuz/descargarS2_camina.jpg) y [después](Calle/descargarS2_camina.jpg) | 31,8 → 35,8 | 35,3 → 46,0 | 83,5 → 89,0 | 92,6 → 96,0 | 27,1 → 31,7 |

Las zonas del ojo de la mula y la orla de Inés también conservaron relieve. La sombra bajo la bota es más visible. La diferencia de mediana entre el suelo cercano y el de debajo de la punta pasó de 6,6 a 28,0 niveles junto al carro y de 12,4 a 28,0 junto a la mesa. Las imágenes proceden de dos compilaciones y los momentos difieren hasta 5,4 ms. Cambiaron también las fachadas, el pavimento y la posición de la mula. Estas comparaciones describen los dos planos completos.

En la zona central del saco al sol, el canal rojo del JPEG alcanza 255 en 2 707 de 7 040 píxeles. La luma llega a 250 solo en dos. Se aprecia el tejido, aunque queda poco margen para aclararlo más. Para determinar si se está perdiendo información en el dibujo haría falta examinar también el fotograma sin compresión antes de convertirlo a pantalla.

## Repetición

Usa las dependencias de [PrototipoWeb](../../../PrototipoWeb/), Node.js 24, Blender 4.3.2, Python, Playwright y Chromium. Para medir la luma en las fotos guardadas basta ejecutar [contraste.py](contraste.py) con Python y Pillow. Desde esta carpeta, en una terminal compatible con las asignaciones de entorno de POSIX, ejecuta las órdenes siguientes. El primer paso solo hace falta para regenerar el horneado de los modelos actuales. El script compara la huella del código de partida guardado en [figurasInicial.js.txt](figurasInicial.js.txt). Si se modifica la topología habrá que adaptar también esta referencia.

```sh
blender -b --factory-startup --threads 1 --python-exit-code 1 --python hornear.py
node validar.mjs
node ../exportar.mjs
node conservar.mjs
node ../verificar_ciclos.mjs
blender -b --factory-startup --threads 1 --python-exit-code 1 --python ../verificar_blender.py
python capturas.py
VERSIONES=C PASADAS=1 python capturas.py rostro manos espalda vecinos mula albarda lana
VERSIONES=B PASADAS=1 python capturas.py ojo0 ojo1 ojo2 ojo3 ojo4
MESA=1 PASADAS=7 python capturas.py
python distancia.py
python navegador.py
MESA=1 python transferencia.py
python contraste.py
```

La referencia de cierre del acabado, anterior a la segunda revisión de las pisadas, está en [figurasPrevias.js.txt](../Apoyo/figurasPrevias.js.txt). Para el ensayo de la escena de calle se puede indicar con `JUEGO` la ruta de un HTML de juego compilado. La ruta del navegador se puede indicar con `CHROMIUM`. La prueba de Mesa requiere EGL y llvmpipe disponibles en el equipo. Si se omite `MESA=1` se usa SwiftShader. El comparador se comprobó a anchos de 1 380 y 390 píxeles, con selector, teclado y carga de 36 imágenes. El [registro del navegador](navegador.json) contiene las comprobaciones.
