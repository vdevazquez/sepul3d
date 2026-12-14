# El giro del Trigo

[Revisión de las vistas públicas de 2025 y 2026 en Trigo 5, el Ayuntamiento y la salida de Los Fueros](Consultas_2026.md)

**Revisión del paño 0542/30.** Se ha localizado una [vista elevada en El Pregonero](https://elpregonerodesepulveda.es/index.php/reloj-de-sol), sin fecha acreditada de toma. En este ángulo se distinguen dos paneles de pared, un pequeño hueco bajo, la bajante junto al siguiente paño y el reloj de sol. La interpretación inicial de portal y barandilla a 5,444 m no concuerda con esa vista. El [estudio de la esquina de la Cárcel](../EsquinaCarcel/LEEME.md) conserva separadas las dos lecturas. La versión en juego incluye el [alzado con reloj y la cubierta de 0542](../EsquinaCarcel/Contraste.html). El resto de este documento describe las pruebas del primer alzado.

Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. [Condiciones](https://elpregonerodesepulveda.es/index.php/aviso-legal). Consulta de hechos exteriores, sin reproducción de imágenes.

[Comparar las vistas en el navegador](Contraste.html) · [Blender de juego](../Encuentro_ensayo.blend) · [GLB de juego](../Encuentro_ensayo.glb) · [Ficha de campo](Campo.csv)

**Lo que se incorpora al recorrido.** Al ir hacia la Plaza de España se reconoce a la izquierda el retorno de la Cárcel, en la parte 0542. A la derecha asoma el testero meridional de Trigo 8, partes 0747 y 0748. El [manifiesto](../Encuentro_ensayo.json) conserva las tres huellas existentes. La malla añade el frente, los cantos, los vuelos y parte de los servicios de pared. Se mantienen los edificios, los accesos cerrados y las colisiones previas. La parte de fachada sin observación queda como pared continua provisional. Faltan medidas de los huecos, materiales y alturas de paso para afirmar que el alzado coincide punto por punto con el actual.

| Archivo | Datos que incluye | Uso |
|---|---|---|
| [Archivo A](../EsquinaCarcel/Anterior/Encuentro.glb) | 25.028 triángulos, 5 primitivas, 2.136.700 bytes | Tres paños exteriores sobre los edificios existentes. Mantener Esquina25, Castillo y Cárcel. |
| [Encuentro_Trigo7.blend](Encuentro_Trigo7.blend) | Misma geometría exterior más la colección auxiliar 03 oculta | Taller. Para ver la hipótesis del acceso activar 03 en la vista y habilitar los objetos para render. |
| [Portal_Trigo7.glb](Portal_Trigo7.glb) | 912 triángulos de la colección 03 | Ensayo del umbral, la visera y la barandilla. Queda fuera del juego. |
| [Pretil_Trigo8.blend](Pretil_Trigo8.blend) y [GLB](Pretil_Trigo8.glb) | 448 triángulos y una primitiva | Comprobación del desnivel y el paso secundario. Queda fuera del juego. |

El archivo de proyecto usa metros. La posición local de Blender se recupera mediante **X = E − 437250, Y = N − 4572050, Z = H − 900**. Referencia ETRS89 / UTM 30N, EPSG 25830. E y N son metros de la cuadrícula, H la cota ortométrica. El glTF utiliza (X, Z, −Y). La traslación ya está en los nodos. Las abscisas de fachada siguientes se miden desde el extremo izquierdo mirando de la calle al muro. Las coordenadas de la ficha son objetivos de inspección, no posiciones donde situar una cámara.

## Qué se pudo comprobar

### La fachada del número 7

El tramo **F0542-00-030** va de (33,98, −32,56) a (39,53, −28,32), longitud de 6,984 m. Las cotas del terreno interpolado en esos extremos son 977,267 y 977,866 m. En el vuelo del 13/09/2025 hay once ecos compatibles con el alero entre las abscisas 0,51 y 4,90 m. Su altura mediana es 987,961 m. El borde se modela a 987,964 m y se enlaza por interpolación con el alero del paño vecino. Los datos no determinan la forma exacta de ese empalme.

La [imagen de 2016](../Fotografias/carcel.jpg) da una dirección muy oblicua. Se distinguen el resalte de piedra en la esquina, un farol con brazo de pared, una bajante, parte del cableado y un panel estrecho. El panel queda sin texto, la piedra tiene una modulación gráfica y las fijaciones se simplifican. El alzado de la puerta de la antigua cárcel y las papeleras ya se incluyen en otros módulos. La geometría del retorno se compara con la [pose central de 1280 × 960 píxeles](../../Geometria/control_carcel.json) y dos variantes de focal. En la central el anclaje y el centro del farol difieren 0,69 y 0,84 píxeles de los puntos elegidos. Las lecturas de la bajante y la esquina difieren 10,59 y 7,69 píxeles. La variación de focal puede desplazar la proyección del apoyo hasta 6,14 píxeles. El error mediano de la pose general es 7,87 píxeles y el máximo 32,67. Estas comparaciones no certifican el vuelo ni la altura real de la lámpara.

**Por qué falta el portal.** El punto de entrada de la [serie de direcciones](../Direcciones.csv) se proyecta en la abscisa 5,444 m y se separa 1,095 m del plano catastral. En las vistas oblicuas de 2015 y 2016 se alcanzan a distinguir perfiles compatibles con una barandilla y una pequeña visera. En 2016 un vehículo tapa la parte baja. La lectura de ese borde de barandilla tiene una diferencia de 3,07 píxeles y una variación de hasta 7,61 al cambiar la focal un 5 %. En una ventana de 18 cm hacia el interior y 1,05 m hacia el exterior, entre Z locales 78 y 87 m, no hay retornos de fachada.

En la hipótesis de estudio el umbral ocupa 1,082 m de ancho, con centro sobre la proyección de la dirección. La cota del suelo bajo él cambia de 977,612 a 977,765 m. Mantenerlo horizontal a 977,778 m daría un salto de 16,6 cm en un extremo y 1,3 cm en el otro. Se desconocen el ancho, el número de contrahuellas, las jambas y la carpintería. Por ello la escena de juego mantiene el plano de fondo. En el comparador se puede activar la hipótesis sin alterar la ruta.

### El testero del número 8

Los frentes **F0747-00-000** y **F0748-00-008** se leen juntos entre (43,55, −35,08) y (51,54, −38,93). La cuerda mide 8,869 m y la rasante pierde aproximadamente 3,20 m entre extremos. La dirección del 8 corresponde a otra cara del inmueble. Sus accesos hacia la plaza ya se encuentran en [Esquina25](../Esquina25_ensayo.json).

La ficha 504 del catálogo municipal muestra el testero a un lado de la esquina. Permite distinguir una balconera baja sostenida por tres ménsulas claras, una pequeña ventana más a la derecha y una balconera alta sobre un vuelo más largo. El vuelo deja ver vigas oscuras y barandilla. Se han representado las tres ménsulas claras y solo los apoyos superiores visibles. Las vistas de calle y de planeamiento corresponden a momentos distintos. En la otra fachada cambió el aspecto de planta baja. Se conserva la interpretación anterior de esa cara. El semisótano y buena parte de la mitad oriental del testero están sin documentar. Quedan sin definir vanos en esas zonas.

| Grupo del 13/09/2025 | Ecos | Cota mediana | Distancia espacial mediana a Esquina25 sin testero | Distancia mediana al nuevo paño |
|---|---:|---:|---:|---:|
| Alero | 20 | 985,447 m | 8,50 cm | 1,64 cm |
| Tablero alto | 10 | 982,797 m | 70,92 cm | 0,95 cm |

Los diez retornos del tablero se extienden entre las abscisas 0,13 y 7,52 m y presentan vuelos aparentes de 0,14 a 0,93 m. La longitud exacta del barandal y la continuidad del último tramo quedan pendientes de inspección. Dos puntos cercanos a Z local 79,06 m, junto a la esquina, pueden pertenecer al peto o al propio borde del edificio. No fijan por sí mismos la altura del balcón bajo. Las [medidas tridimensionales](Medidas.json) usan el mismo vuelo que orientó el diseño. Una distancia pequeña al triángulo más cercano mide el ajuste y depende del número de superficies de la malla. La incertidumbre de la observación es mayor.

### El pretil entre los números 8 y 9

En dos consultas exteriores de 2015 y en el catálogo del Plan Especial se distingue un pretil de piedra rematado por una albardilla curva. La [comprobación inicial](../Control_moviles.json) había agrupado catorce retornos en una envolvente convexa que incluía espacio sin medir. El nuevo [estudio de sección](Control_pretil.json) usa otra ventana y once ecos para probar la forma del remate.

* Origen local (43,626, −35,106). La abscisa s sigue el vector unitario en dirección (−0,90, −0,436). La ordenada v crece hacia el lado bajo de la calle.
* El eje de la albardilla se ajusta con v = 0,11171 − 0,01766 s. La cresta sigue Z = 79,08234 − 0,30777 s. El radio de ensayo de 0,324 m alcanza el máximo impuesto. Al admitir radios de hasta 0,45 m el ajuste encuentra 0,444 m y baja la mediana del residuo vertical de 14,6 a 8,7 mm. La anchura no es única ni se deduce de los residuos.
* La [huella auxiliar](Pretil_Trigo8.json) se une 18 mm al fondo en la dirección del eje para cerrar la esquina. El contacto ocupa 0,01166 m² de la 0747. La pieza queda a 0,10 m de la jardinera de Esquina25, a 3,44 m de la línea principal de los primeros 65 m y a 13,75 m del punto de personaje o acción más próximo.
* La huella **cruza 1,131 m del eje peatonal OSM 292739242**. En tres secciones paralelas junto al testero, sobre una banda con ecos de cota baja, se obtienen pendientes medianas de 37,0 %, 32,6 % y 33,8 % en intervalos de medio metro. La interpolación puede mezclar escalones, rampa y cambios de nivel. La existencia de espacio a un lado no prueba una conexión transitable.

Conservar la vía y las cotas guardadas. Se necesita comprobar el extremo inferior, el ancho real, la relación con la escalera y la alineación del paso antes de colocar un obstáculo. En la banda meridional hay otro grupo de retornos elevados sin identificación segura.

### Dos paredes todavía sin observación suficiente

* **F0541-00-000.** Los 3,292 m coinciden en sentido contrario con F0543-00-003. La fachada 0541/5 se trabaja en Cárcel. La foto histórica del plan y las vistas de 2015 muestran una configuración previa del edificio vecino. La cubierta de 0543 plantea una discrepancia entre la ortofoto de julio de 2023 y la nube de septiembre de 2025. No se asignan huecos de calle a esa posible medianera, ni se afirma la causa del cambio.
* **F0549-00-001.** De (19,75, −55,40) a (20,86, −50,21), 5,307 m. El catálogo del número 2 y la vista de calle muestran sobre todo el frente principal. Falta perfil de la cara oeste, encuentro con el lindero y base. La primera estación I01 conserva un 13,80 % del encuadre con este lateral y un 6,89 % con la posible medianera anterior.

## Controles de continuidad y cámara

[Contacto con el suelo](Contacto.json) · [Control de esquinas](Esquinas.json) · [Mediciones de pantalla](Presencia_local.json) · [Apoyos de la Casa Consistorial](Apoyos_551.json)

En la proyección frontal de las grandes caras opacas quedan cubiertos 74,96 m² y 102,24 m² en los dos lienzos. Se omiten 18 mm en cada extremo y se corta antes del borde superior de la cornisa. Se lanzan 4.776 rayos a intervalos horizontales de hasta 2 cm y seis alturas de −5 cm a 2,10 m respecto al suelo. Los zócalos de taller penetran al menos 31,5 cm y 73,0 cm en la rasante de juego. En vértices situados a más de 25 cm del frente la holgura vertical menor es 3,65 m en el 7 y 3,12 m en el 8. Estas cotas de apoyo sirven para evitar rendijas y no representan una medición de cimientos.

En cinco encuentros se lanzan 25.925 rayos sobre bandas de ±73 mm, cada una desde cinco direcciones, desde 33 mm bajo la cota del vértice hasta cerca del alero. Se usan las masas que siguen visibles, los paños y los edificios contiguos. Todas las muestras encuentran pared a menos de 78 cm detrás del vértice, o por delante. El contraste no abarca el interior, la transparencia de cristales ni el cielo visto desde detrás de los aleros.

La cámara Calle del [laboratorio web W](../../../Pruebas/Web/Lectura/W/Calle.jpg) y la del comparador comparten X 37,94, Y −37,32, Z 79,1772, rumbo 0,66 rad desde el norte, inclinación de 0,264 rad y campo vertical de 56°. El cálculo de visibilidad usa el [rasterizador de Geometría](../../Geometria/Presencia/ensayo.py), sin personajes, coches, árboles ni transparencias. Se comprueba cada 2 m y en los extremos. Entre las 62 muestras de ida y vuelta la distancia mínima de cámara a la pieza nueva es 3,235 m. Se trata de un muestreo discreto, independiente del ensayo de juego y de las colisiones.

| Paño de la toma Calle en 1440 × 810 | Pantalla que ocupaba antes | Fracción de ese paño cubierta por las superficies nuevas |
|---|---:|---:|
| 0542/30 | 22,66 % | 100 % |
| 0747/0 | 17,59 % | 99,71 % |
| 0748/8 | 2,43 % | 100 % |

Queda a la vista un 0,050 % del encuadre con la superficie anterior de 0747/0. Los porcentajes miden primer impacto opaco. La geometría visible desde esta cámara sigue requiriendo fotografías y mediciones independientes.

**Ayuntamiento.** El script del número 1, parte 0551, emplea la diagonal NO–SE en las celdas que fijan la cota de los muebles. En el juego se emplea SO–NE. El cambio en el centro de los dos bancos sería de 2,67 y 1,70 mm, y en los de las jardineras de 0,96 y 2,30 mm. El máximo en los puntos de colocación es de 9,34 mm en un pie. En la superficie de su base aparece una diferencia puntual de 20 mm en (30,75, −47,75). La menor penetración de apoyo en la rasante es de 59 mm. Se conserva el modelo actual.

## Fuentes, fechas y licencia

Consulta del 14/12/2026. La [sección municipal de urbanismo](https://www.sepulveda.es/urbanismo) conduce al [inventario de planeamiento](https://servicios.jcyl.es/PlanPublica/searchVPubDocMuniPlau.do?bInfoPublica=N&pager.sortname=fPublicacion&pager.sortindex=-3&provincia=40&municipio=195). El Plan Especial del Conjunto Histórico de la Villa de Sepúlveda figura el 12/04/2016 y se publica el 29/04/2016. [Expediente 292892](https://servicios.jcyl.es/PlanPublica/ldoc_files.do?cDocId=292892). Promueven el Ayuntamiento de la Villa de Sepúlveda y la Consejería de Cultura y Turismo de la Junta de Castilla y León. Redacción de Yolanda-Gema Rodríguez Muñoz e Isabel Marqués Martín.

| Consulta | Fecha y alcance |
|---|---|
| [Anexo 4. Catálogo de protección arquitectónica](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83416) | PDF creado el 24/04/2015 y actualizado el 10/12/2015. Fichas 375, 377, 380 y 504 en páginas PDF 233–236, 241–242 y 314–315. Los metadatos del PDF no fechan las fotos. SHA-256 `6ffce8fb0ed52492c64e937fc72b4f0d0e32a8b6eaef558386ee81eb718bb38c`. |
| [Anexo 1. Documentación fotográfica](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83415) | PDF de 04/09/2014, actualización de 05/05/2015. Serie de 2003, F15 y F16, y FH-28 histórica en p. 47. Los encuadres antiguos no resuelven el umbral actual. SHA-256 `8b8ea035de22436b3bb163e9f19c0380ed953607322f63da50c2e2431990bf39`. |
| [Galería municipal](https://www.sepulveda.es/galeria-de-imagenes) y [fondo abierto de imágenes consultadas](../Fotografias.csv) | Vistas del centro y las plazas. La oclusión o la perspectiva impiden identificar los cantos y la base del portal del 7. |
| Dirección General del Catastro, INSPIRE 40227 | Contornos y direcciones de 21/08/2026. Vistas de calle de 13/04/2015, portales 2, 5, 6, 8 y 9, en consulta interna. El 6 y el 7 comparten referencia y la consulta no aporta otra toma frontal del 7. |
| [Vieja cárcel de Sepúlveda](https://commons.wikimedia.org/wiki/File:Vieja_c%C3%A1rcel_de_Sep%C3%BAlveda,_Segovia,_Espa%C3%B1a,_2016_33.jpg) | Benjamín Núñez González, 02/07/2016, Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Miniatura local de 330 × 247 sin retoque. El ajuste usa el tamaño de trabajo de 1280 × 960. |
| [Nube de 2025](../../Precision/LEEME.md) y [catálogo de teselas](../../Precision/Teselas_2025.json) | PNOA, vuelo 13/09/2025 según marcas GPS. Ventanas exploratorias con retornos de varias clases. La naturaleza de un objeto no se infiere solo por la clase asignada. |

No se localizó permiso abierto para redistribuir las fotografías del Plan Especial. Se consultaron para comprobar rasgos exteriores observables desde vía pública. Las imágenes municipales y catastrales, los enlaces directos de consulta de parcela, nombres comerciales, listados de personas y matrículas quedan fuera del proyecto. Ninguna foto se proyecta sobre las mallas. La [ficha de campo](Campo.csv) reserva columnas para fecha, permiso, escala, precisión y revisión de privacidad. Hacer las tomas desde zonas permitidas, sin exponer interiores, viandantes ni identificadores personales.

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. Obra derivada de PNOA MA 2023 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © Dirección General del Catastro, cartografía derivada sin carácter oficial. © OpenStreetMap contributors · ODbL 1.0. Interpretación de la toma pública de la Cárcel y vistas derivadas bajo CC BY-SA 4.0. [Créditos generales y condiciones de uso](../../../Docs/Fuentes.md).

## Repetir las pruebas

Ejecutar en esta carpeta. Blender 4.3.2, Python 3, NumPy, SciPy, Shapely 2.1 o posterior, laspy, lazrs y compilador C++17. Sustituir las dos rutas LAZ por las teselas indicadas. El segundo control de lectura usa ambas por reproducibilidad. Las muestras del peto están en la del norte. El script de visibilidad omite la copia ya integrada de Encuentro en memoria y mantiene las otras mallas del montaje presente. Los resultados pueden cambiar si cambia la escena de partida.

```sh
norte=/ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz
sur=/ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4572_NPC01.laz
blender -b --factory-startup --python-exit-code 1 --python modelo.py
blender -b --factory-startup --python-exit-code 1 --python portal.py
blender -b --factory-startup --python-exit-code 1 --python pretil.py
python medir.py "$norte" "$sur"
python control_pretil.py "$norte" "$sur"
python contacto.py
python esquinas.py
python visibilidad.py
python apoyos_551.py
```

[publicar.py](publicar.py) reexporta los tres archivos del primer Encuentro a [Anterior](../EsquinaCarcel/Anterior). Para el montaje vigente se emplea [EsquinaCarcel/publicar.py](../EsquinaCarcel/publicar.py). Las pruebas de esquina, alero y vistas leen los laterales del [archivo de control](../../Geometria/Planeamiento/Control). Comprueba los controles antes de escribir y compara byte a byte todo el bloque binario de ambas mallas. Solo el nombre del módulo cambia en la cabecera JSON. Por este motivo el SHA-256 del archivo GLB completo cambia de `1c8230ac…` a `64bced30…`. El bloque compartido tiene SHA-256 `992bdc00ee465b8d8f9084d8293432711dfb15b554fb1c47bd7ec015d6615883`. La colección 03 y el pretil no se exportan al juego.

```sh
blender -b --factory-startup --python-exit-code 1 --python publicar.py
HILOS=2 MUESTRAS=9 PORCENTAJE=80 blender -t 2 -b ../../Geometria/Estudio_Sepulveda.blend --python-exit-code 1 --python vistas.py -- Calle_con Calle Testero Paño_con Calle_sin Vuelta_con Bajo Foto
HILOS=1 MUESTRAS=4 PORCENTAJE=65 blender -t 1 -b ../../Geometria/Estudio_Sepulveda.blend --python-exit-code 1 --python vistas.py -- Cresta Cresta_peto Paño Vuelta
```

La [prueba del comparador](Prueba_comparador.json) recorrió las ocho vistas en Chromium, en 1440 × 1080 y 390 × 844. Comprobó trece imágenes, las teclas del deslizador, el arrastre en escritorio, el toque simulado en el ancho móvil, el ajuste horizontal y la ausencia de errores en las solicitudes. [Captura del portal como hipótesis](Pruebas/Comparador.png). Repetir con `python probar_comparador.py`, Playwright y Chromium.

Las vistas son pruebas de Blender con dos ajustes de muestreo. Las diferencias de ruido entre resoluciones proceden de la iluminación. La variante izquierda o derecha se designa en cada pareja del comparador.
