# Del Trigo a la Barbacana a pie

[Abrir el comparador de las plazas](Plazas.html) · [Perfil de los primeros 65 m](Perfil_plazas.csv) · [Ficha de 28 comprobaciones de campo](Tomas_plazas.csv)

En el paso junto a la esquina del reloj coinciden el cambio de pavimento y la mayor pendiente ascendente del tramo. En la Plaza de España, la alineación de los bancos de piedra ayuda a leer la dirección y el tamaño de la plaza. Desde la Cárcel se reconoce la salida al castillo por la curva del firme junto al portal. Las tres vistas proceden de épocas diferentes.

El ensayo conserva las rasantes de [suelo2025](../Nube/suelo2025.json). El [modelo de mobiliario](Moviles_ensayo.blend) añade siete bancos de piedra, un banco de madera y una papelera. Las nueve piezas conservan su [geometría de prueba](Moviles_ensayo.glb), sus [huellas de colisión](mobiliario_moviles.json) y un [manifiesto](Moviles_ensayo.json) sin sustituciones de edificios. Los nueve paños de acabado de las plazas se aplican por separado en [Geometría](../Geometria/firmes.json). La sección real de los bancos, las juntas, el color y los elementos temporales siguen pendientes de comprobación.

[Comparar la terraza de septiembre](Estacional/Terraza.html). La prueba de cuatro superficies compatibles con sombrillas frente a los números 3 y 4 está en un [estudio aparte](Estacional/LEEME.md). El apoyo supuesto junto al banco E3 dejaría un hueco de 16,75 cm. Ningún pie se ha observado directamente bajo las lonas. Las mallas son opcionales y carecen de colisión.

## Qué se ha visto

[Detalle de F01](F01.md). El asiento tubular del primer plano, las dos cajas y la placa junto al Regidor se estudian en una ficha aparte, sin nuevas colisiones.

| Zona | Evidencia | Aplicación y reservas |
|---|---|---|
| España, E1 a E7 | Foto de 2012, tres bancos en la perspectiva de febrero de 2025 y 35 retornos elevados de septiembre de 2025 | Alineación inferida de siete asientos. E4 solo tiene un retorno. Se mantiene la aproximación regular. |
| Trigo, T1 y T2 | Vista de 2016 y comprobación exterior DGC de 2015 | Banco bajo la reja y papelera en esquina. Su permanencia posterior no está confirmada. Las otras dos papeleras ya figuran en Cárcel. |
| Casa Consistorial | Foto de 11 de octubre de 2025 | Los dos bancos, jardineras y luces murales pertenecen a la pieza Trigo. No se repiten. |
| Luces de España 2, 24 y 25 | Vistas de 2016, 2018 y febrero de 2025 | Tres [contrastes de las luminarias](Contraste_mobiliario.json). La desviación espacial entre los centros del modelo y la intersección estimada es 0,45 m en 0817 y 0,54 m en 0750. En 0751 solo hay dos vistas. Sale 1,25 m y una variación de hasta 1,82 m al cambiar la focal. Queda por medir el brazo. |
| Señales en la acera sur | Consulta exterior DGC de 2015, vistas de 2016 y 2018 | La señal circular de 0751 parece mural en 2015 y 2016. La placa y el soporte se ven distintos en 2018. Sin apoyo suficiente para fijar el poste, otra placa en 0756 ni la papelera adyacente. |
| Bolardos, terraza y banco de madera en el centro de España | Vistas de 2016 y 2018 | Un bolardo sigue sin apoyo en el vuelo de 2025. El segundo tiene un eco y el pie queda cortado en la imagen. El banco central no tiene ecos compatibles a 60 cm. Cerca de los dos postes de la terraza aparecen otros objetos elevados y la variación de cámara supera 1 m. No se bloquea el paso. |
| Jardineras de la Cárcel | Cinco posiciones en la vista de 2016 | El control inicial no encontró ecos compatibles. Al [ajustar la perspectiva con el borde de la calzada](Pavimentos/LEEME.md) se encuentran tres a 60 cm o menos de dos de los cinco apoyos. La altura de los ecos y la fecha impiden confirmar la posición actual. Se dejan fuera de la ruta. |
| Paradas y servicios del Trigo | Siete [nodos OSM](Control_moviles.json) comprobados frente a la nube | Dos paradas, teléfono, información y reciclaje carecen de ecos elevados dentro de 80 cm en el intervalo de 0,18 a 3 m. El nodo de teléfono cae en la huella de la Cárcel. El mirador describe una zona. Los dos ecos del punto de agua pueden corresponder a las jardineras visibles junto al Ayuntamiento. Las paradas y el punto de agua se editaron después del vuelo. No se deduce la existencia o posición de postes, marquesina, cabina o fuente. |
| Peto entre Trigo 8 y 9 | Dos vistas externas DGC, 2015. Grupo de 14 retornos en 2025 | El [contorno de estudio](Control_moviles.json) cruza el paso OSM 292739242 a lo largo de 1,06 m. La envolvente incluye huecos sin observación. Mantener el paso libre y comprobar peto, rampa y arranque de escalones desde ambos lados. |
| Umbral de la Cárcel | Portal en 2015 y 2016. [Control de sección](Control_umbral.json) | Se distinguen hasta tres contrahuellas. En la franja baja no hay retornos hasta 1,61 m de la fachada. La diferencia vertical estimada en el centro varía de 0,27 a 0,31 m con sensibilidad de cámara de 0,20 m. Se conserva el umbral indicativo. Faltan anchura, vuelo y cotas por peldaño. |

Los objetos finos pueden no devolver ecos. Un retorno alto tampoco identifica el objeto. En los datos de las plazas se mantienen las dudas incluso si una foto antigua muestra un elemento reconocible.

## Pendiente, anchura y cambio de material

Las distancias de la [sección longitudinal](Perfil_plazas.csv) parten del extremo inicial de la vía 292739224, continúan por 32451203 y alcanzan 32451172. Son 261 estaciones separadas 0,25 m. La pendiente se estima sobre 2 m y se acorta en los extremos. La sección transversal mide 1,80 m, con signo de izquierda menos derecha al avanzar.

* La cota baja a 977,29 m a los 10,25 m, alcanza 979,03 m a los 56 m y desciende a 978,72 m en el extremo de 65 m.
* La pendiente longitudinal máxima es +8,37 % a los 45,75 m. La mínima estimada es −7,41 % al final, sobre 1 m. El declive lateral alcanza −11,31 % a los 44,50 m. En cada muestra del eje hay un eco de clase 2 a menos de 0,46 m. En las muestras laterales faltan ecos a 50 cm en 42 de la izquierda y 6 de la derecha. Conviene nivelar el encuentro de las dos plazas antes de cerrar las tolerancias del movimiento.
* De los 5 a los 25 m, once secciones sobre las normales de OSM dan de 3,61 a 3,97 m aparentes entre los límites de material. En el sector de la Cárcel con un borde sin respaldo se omite la anchura. Son medidas de la banda cromática. No equivalen a ancho legal, libre peatonal o accesible.

El vuelo de 13 de septiembre de 2025 se utilizó de dos formas. Para el mobiliario se miraron puntos por encima de la rasante, incluidos los clasificados automáticamente como vegetación baja. Para las bandas del firme se tomaron retornos a ±9 cm del terreno triangulado. La intensidad de la misma pasada 7531 distingue algunos cambios de material incluso en las sombras de las fotografías. La intensidad también depende de la incidencia del haz y del estado de la superficie.

| Control | Lectura |
|---|---|
| [Ajuste de España](Ajuste_P04.json) | 6.259 retornos dentro de la ventana estudiada. El umbral local se fija en 0,54 veces el percentil 90 de intensidad. Se ensayan también 0,50 y 0,58 y 32 remuestreos. En ambos extremos cortos del paño central la concordancia de la separación con el umbral ronda el 96–97 %. No es un control externo. |
| Ribete de P04 | Antes medía lateralmente 3,77 y 3,74 m en los dos vértices intermedios. El cambio entre bandas en la mitad oriental aparece cerca de 3 m. Se reduce ese ancho y se proponen P05 de adoquín oscuro y P06 de remate claro. En P05 oeste hay escasez de puntos. El despiece y las juntas son ilustrativos. |
| [Ajuste del Trigo](Ajuste_Trigo.json) | 4.317 retornos de suelo en la ventana. Se usa el corte local de 5950 unidades de intensidad, repetido con 5550 y 6350. Al reservar y rotar cinco grupos de muestras del mismo vuelo la coincidencia es del 93,38 % a la derecha y el 84,91 % a la izquierda donde se puede evaluar. La proyección de la banda ante la Cárcel difiere de siete marcas de la foto de 2016 entre 0,47 y 23,18 píxeles en vertical a 1280 × 960. |
| Transición de las plazas | P03 del segundo ajuste sustituye P03 de la primera propuesta. La banda clara cruza el eje desde 44,99 a 47,26 m. Tras recortar con las huellas resultan [nueve paños](../Geometria/control_firmes.json) entre ambas plazas. No cambian el suelo de colisión. |
| Registro vial | Los historiales de [Trigo](https://api.openstreetmap.org/api/0.6/way/292739224/history.json) y [España](https://api.openstreetmap.org/api/0.6/way/32451203/history.json) incorporan la etiqueta de asfalto el 27 de enero de 2021. No consta anchura. El adoquinado con juntas visible en 2016 no basta para decidir qué hay hoy. La calzada queda con el material base, sin despiece añadido. |

## Mobiliario, cámaras y pruebas

El [registro del ajuste](Lectura_moviles.json) da la posición de cada asiento y el rango vertical de sus retornos. En los bancos de piedra se ensaya 1,39 × 0,50 m de asiento, 0,51 m de altura en el centro y 4,139 m de paso longitudinal. Al omitir un banco y volver a ajustar los restantes, su centro cambia hasta 8,3 cm. La mayor separación de un retorno a la malla exportada es 19,03 cm en E3. Son controles internos sobre el mismo vuelo.

La [comprobación de la malla](Control_moviles.json) registra 7.052 triángulos en tres primitivas con color de vértice. Cada uno de los 21.156 vértices contados por triángulo entra en la planta de una caja y queda bajo su tapa. Los apoyos se prolongan unos centímetros bajo la rasante. Las cajas dejan como mínimo 3,18 m hasta el eje de los 65 m, 4,15 m hasta los puntos de los personajes y 0,136 m hasta las huellas DGC. Se contrastaron otras 39 plantas de mobiliario del entorno. Las pruebas estáticas no certifican el recorrido dinámico de un personaje.

El [comparador](Plazas.html) abre desde disco cuatro pares de cámara y tres originales de referencia. Los errores se expresan en las dimensiones de la fotografía de trabajo.

* **Firme y bancos en 2012**. La [cámara con edificios](Camaras_moviles.json) separa los centros de siete asientos 19,67 píxeles de mediana y 27,58 de máximo. La cámara auxiliar del firme añade esos centros y la esquina del paño central, de modo que ya no es independiente de los bancos. En la solución nominal su altura es 1,63 m y el error de los controles es 5,75 píxeles de mediana. En el exterior del ribete, ajeno a este ajuste, la intersección cambia apreciablemente al variar la focal un 5 %.
* **Reloj en 2025**. Dos bancos intervienen en el ajuste. El tercero, al fondo, queda a 17,65 píxeles del centro observado. Al alternar los apoyos las desviaciones alcanzan 43,32 píxeles. La distorsión óptica no se conoce.
* **Trigo en 2016**. Control de cámara de [Cárcel](../Geometria/control_carcel.json). Al variar la focal un 5 %, las proyecciones de los muebles T1 y T2 se desplazan hasta 8,53 y 8,39 píxeles. Se conserva solo la miniatura de 330 × 247 en el cuaderno.

La [prueba de visibilidad](Rayos_moviles.json) proyecta un rayo por centro de píxel en cámaras de Blender de 1440 × 900. Cuentan solo las muestras de los nueve objetos visibles tras probar las oclusiones de la escena. El ensayo no incluye coches ni otras piezas dinámicas, ni simula transparencias.

| Cámara | Píxeles visibles | Piezas |
|---|---:|---|
| C01 | 1.377 | E1, E2 y T2 |
| C03 | 3.165 | E1 y E2 |
| C04 | 488 | T2 |
| C21 | 2.891 | E1, T1 y T2 |
| C06 y C20 | 0 | Con proyección pero tapados |
| C02, C05, C19 y C22 | 0 | Fuera del encuadre |
| C17, vista alta | 105 | Las nueve piezas |

El [control de navegador](prueba_plazas.json) comprueba las cuatro comparaciones, teclas y mandos, 261 estaciones y los datos de altura en dos tamaños. Los tiempos de Blender y el conteo de píxeles son pruebas del taller. Para los tiempos de juego deben consultarse las mediciones del laboratorio.

## Trabajo de campo y uso de fuentes

Las coordenadas de la [ficha de campo](Tomas_plazas.csv) localizan las zonas de interés. Tomar vistas desde espacios peatonales autorizados y anotar fecha, hora, permiso y licencia. Evitar rostros, matrículas, interiores y datos de comercio. No ocupar la calzada para repetir un punto de cámara deducido. Para las pendientes hace falta una sección nivelada o un levantamiento de precisión conocida. Registrar si una pieza es fija, estacional o está ausente. Conservar los archivos originales autorizados separados de las entregas públicas.

En Blender se usa X = E − 437250, Y = N − 4572050, Z = H − 900 en metros. Las coordenadas de planta están referidas a ETRS89 / UTM 30N, EPSG:25830. Las cifras decimales permiten reproducir los cálculos y no expresan precisión de campo.

* [Fotos y licencias](Fotografias.csv). Rowanwindwhistler, 18/08/2012, CC BY-SA 3.0. Benjamín Núñez González, 02/07/2016, Jl FilpoC, 18/02/2025 y Rastrojo, 11/10/2025, CC BY-SA 4.0. Las [vistas de 2016 y 2018 del castillo](LEEME.md) se citan sin redistribución. Las miniaturas permanecen sin retoque. Interpretación visual y capturas derivadas bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
* Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. [Procedencia de las teselas](../Precision/Teselas_2025.json). [Límites de uso y verificaciones](../Precision/LEEME.md).
* © Dirección General del Catastro. Municipio 40227, huellas derivadas sin valor oficial. La consulta exterior de 2015 solo corrobora hechos visibles. Quedan fuera del paquete las imágenes DGC, sus enlaces directos y sus coordenadas fotográficas.
* © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. [Atributos de las calles](../Calles/Atributos_OSM.json). Condiciones de uso y otras fuentes en [Fuentes](../../Docs/Fuentes.md).

## Reproducir el ensayo

Desde esta carpeta con Python 3.11 o posterior, NumPy, SciPy, Shapely 2.1, laspy con lazrs, Blender 4.3.2 y Playwright con Chromium local. En el ejemplo se han acortado los nombres de las teselas. Comprobar sus huellas contra el catálogo antes de usar archivos externos. No se distribuyen los brutos.

```bash
norte=/ruta/PNOA_2025_437_4573.laz
sur=/ruta/PNOA_2025_437_4572.laz
python lectura_moviles.py "$norte"
python camaras_moviles.py ../../BaseOriginal
python ajuste_p04.py "$norte"
python ajuste_trigo.py "$norte" "$sur" ../../BaseOriginal
python contraste_umbral.py "$norte"
python contraste_mobiliario.py "$norte" ../../BaseOriginal
python control_f01.py "$norte"
blender -b --factory-startup --python-exit-code 1 --python modelo_moviles.py -- ../../BaseOriginal
blender -b ../Geometria/Estudio_Sepulveda.blend --python-exit-code 1 --python rayos_moviles.py
python control_moviles.py "$norte" "$sur" ../../BaseOriginal
python fichas_plazas.py
MUESTRAS=9 HILOS=2 blender -t 2 -b ../Geometria/Estudio_Sepulveda.blend --python-exit-code 1 --python render_moviles.py -- castillo Trigo norte suelo
python crear_plazas.py ../../BaseOriginal
python prueba_plazas.py
```

Los archivos de ajuste son propuestas de superficie. El montaje que usan los renders debe incorporar la versión correspondiente de los firmes y el GLB de mobiliario. Si se altera la geometría, regenerar el montaje con el flujo de Geometría antes de repetir los rayos y las capturas.
