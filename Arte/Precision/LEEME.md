# Sepúlveda · Control de rasante y cubiertas

**El vuelo del 13 de septiembre de 2025 permite revisar la calle y la cubierta por separado.** En la Barbacana, a 132,50 m del inicio del recorrido, la mediana de suelo está 2,278 m por debajo del terreno de la maqueta. Bajo el Azogue, el sensor aéreo ve el tejado y pierde la calle. El intradós y la anchura útil del vano siguen pendientes de levantamiento terrestre.

[Ver las dos rasantes](Perfiles.png) · [Ver la sección del Azogue](Azogue.png) · [Consultar el resumen numérico](Resumen.json) · [Examinar las partes catastrales](Edificacion_2025.csv)

## Referencia y alcance

- Misma extensión que la base entregada, 1.500 × 1.500 m en ETRS89 / UTM 30N, EPSG 25830. E 436500–438000 y N 4571300–4572800. Coordenadas de Blender X = E − 437250, Y = N − 4572050, Z = cota − 900. Las cotas de los CSV y GeoTIFF son ortométricas absolutas en metros salvo la columna indicada como altura sobre suelo. El proyecto PNOA prescribe EGM2008-REDNAP.
- El [catálogo de teselas](Teselas_2025.json) contiene las cuatro URL de origen, SHA-256, bytes, fechas, límites, recuentos por clase y recorte. Se verificaron 31.126.700 registros en 249.812.724 bytes de LAZ. Se conservaron 19.049.098 dentro del cuadro de trabajo. Se excluyeron los puntos marcados como retirados. La tesela 437-4573 cubre el tramo inicial y la Subida.
- Los tiempos GPS ajustados de las cuatro teselas sitúan las pasadas el 13/09/2025 UTC. Se sumaron 10⁹ segundos y se descontaron los 18 segundos de diferencia GPS–UTC aplicables a esa fecha. El 09/04/2026 es la fecha de creación de los LAS. Los cambios urbanos posteriores al vuelo requieren otra referencia.
- LAS 1.4, formato 8, escala almacenada de 0,001 m y clasificación automática inicial **NPC01**. Las [especificaciones del IGN](https://pnoa.ign.es/web/portal/pnoa-lidar/especificaciones-tecnicas) dan 5 puntos/m², precisión planimétrica estimada ≤25 cm y error cuadrático medio en Z ≤10 cm para la nube de tercera cobertura. Son umbrales de producto. Aquí falta una red independiente de puntos de control para verificar la exactitud local.

### Clases de la nube

| Clase | Interpretación | Registros en el cuadro |
|---|---|---:|
| 1 | Sin clasificar | 498.963 |
| 2 | Suelo natural o artificial | 7.724.245 |
| 3 | Vegetación baja, menos de 1 m | 1.498.582 |
| 4 | Vegetación media, de 1 a menos de 3 m | 1.391.480 |
| 5 | Vegetación alta, desde 3 m | 2.911.866 |
| 6 | Edificación | 601.049 |
| 7 | Ruido o artefactos | 3.213 |
| 12 | Exceso en solape entre pasadas | 4.419.700 |

Ver [clasificación, apartado 2.1](https://pnoa.ign.es/resources/archivos/EspTec/Especificaciones_tecnicas_clasificacion-LID3.pdf) y [definición de clases](https://pnoa.ign.es/resources/archivos/EspTec/Definicion_clases-LID3.pdf). En este conjunto faltan categorías separadas para mobiliario, vehículos y puentes. La clase 6 puede incluir puntos mal asignados. Las ventanas, los colores, los aleros y los soportales requieren contraste fotográfico.

## Perfiles de calle

[Contraste_rasante.csv](Contraste_rasante.csv) usa los ejes OSM incluidos en la base. El inicio concatena 292739224, 32451203, 32451172 y los seis primeros vértices de 31729919. La Subida sigue 292662915 en sentido ascendente. Hay una muestra cada 25 cm de longitud en planta y otra en el extremo. Los círculos se solapan y producen muestras correlacionadas. Se conserva la mediana y los percentiles 5 y 95 de clase 2 en un radio de 0,75 m solo cuando hay al menos tres retornos y el más cercano queda a 0,60 m o menos. La línea de la calle es una referencia cartográfica aproximada.

La tabla recoge diferencias absolutas entre esa mediana y dos terrenos interpolados bilinealmente en centros de píxel. Las métricas cuantifican discrepancias entre fuentes. El paso de muestreo carece de relación directa con la exactitud.

| Eje | Longitud XY | Con apoyo | MDT05 mediana / p95 | MDT 2 m mediana / p95 |
|---|---:|---:|---:|---:|
| Trigo a Azogue y salida | 187,021 m | 727 de 750 | 0,402 / 1,920 m | 0,087 / 0,292 m |
| Subida El Salvador | 92,830 m | 369 de 373 | 0,377 / 0,876 m | 0,412 / 0,587 m |

- **Azogue**. Entre las muestras 163,50 y 169,00 m faltan 23 medianas consecutivas. A 163,25 m hay cota 976,981 m y a 169,25 m, cota 977,968 m. Cualquier enlace jugable en ese intervalo es provisional. La [sección](Azogue.png) proyecta los puntos a 1,25 m o menos del eje en cada lado. La franja sombreada indica la falta de apoyo según el criterio más estricto del CSV. La sección amplía la vista de la cubierta de Parte_0591.
- **Subida El Salvador**. Faltan las muestras 0,00, 0,25, 0,50 y 20,00 m. Entre la primera con apoyo, a 0,75 m y cota 986,666 m, y la última a 92,83 m y cota 1.007,515 m, la diferencia es **20,849 m**. La mediana suaviza las discontinuidades. El recuento y dimensión de peldaños, descansillos y rampas precisan medición en calle.
- **Terreno de dos metros**. Se utilizó un [GeoTIFF público de ITACyL](https://ftp.itacyl.es/cartografia/02_Altimetria/023_LIDAR/2017-2021/MDT-LIDAR_CE19_SE17_NW21_NE18-21_2x2/H50_0431/LIDAR_2017_CyL_2m_EL_mdt_som_hu30_H25_0431-1.tif) solo para el contraste. Serie 2017–2021, año nominal 2017. Datos Float32 en EPSG 3042 con correspondencia de ejes GDAL 2,1. El recorte 750 × 750 dio cotas de 906,323 a 1.044,620 m. [Estadísticas](Comparacion_2m.json). El fichero regional se recupera aparte.

## Cubiertas y relieve

[Edificacion_2025.csv](Edificacion_2025.csv) cruza las 1.123 partes de Catastro con la clase 6 en planta, respetando los patios. Hay 1.063 con algún retorno y 972 con al menos 12 puntos dentro de un contorno retraído 0,35 m. El grupo «escasa o borde» emplea la huella completa y queda fuera de las estadísticas agregadas. Otras 60 partes carecen de apoyo. La columna de diferencia resta a la mediana observada la cota plana de la extrusión original en [volumenes.json](../Geometria/volumenes.json).

En las 972 partes con núcleo, la diferencia firmada mediana es +0,690 m, la absoluta mediana 1,622 m y su percentil 95 alcanza 5,405 m. **214 partes difieren más de 3 m**. Entre las que requieren inspección están Parte_0539 (+9,639 m) y Parte_0586 (+5,885 m). La mediana mezcla faldones o cuerpos a distinta altura y puede pasar por alto una torre. Evítese desplazar el bloque entero con esa cifra. Parte_0591 ofrece una mediana de cubierta de 988,431 m y un percentil 95 de 988,940 m.

Los dos rásteres propios son observaciones agrupadas sin relleno. Tienen 3.000 × 3.000 celdas, paso de 0,50 m, esquina superior izquierda E 436500 N 4572800, filas hacia el sur, Float32 y sin datos −9999. Se emplea el intervalo [oeste, este) y (sur, norte] para asignar píxeles. La malla de medio metro indica tamaño de celda. La clasificación, la oclusión y la pendiente limitan la precisión.

| Fichero | Agregación | Celdas con valor |
|---|---|---:|
| Suelo_observado_050.tif | Media de clase 2 | 5.325.523 de 9.000.000 |
| Superficie_observada_050.tif | Máximo excluyendo clases 7 y 12 | 7.901.674 de 9.000.000 |

Son productos de trabajo independientes del MDT y MDS oficiales. En la superficie pueden aparecer árboles, vehículos y objetos transitorios. En el suelo hay 1.931.373 celdas con al menos dos retornos.

## Acceso público y reproducción

El [geoportal de ITACyL](https://geoportal.itacyl.es/web/guest/agro-y-geo-tecnologia/descarga-datos-geograficos/datos-altimetricos) enlaza al [directorio descargable de 2025](https://ftp.itacyl.es/cartografia/02_Altimetria/023_LIDAR/2025/H50_0431/). El centro cae en MTN25 0431-1 y MTN50 0431. [Inventario CNIG](Catalogo/Productos.json) contiene las búsquedas y fichas de las ocho familias consultadas para el punto central el 13/12/2026. Allí aparecieron [LiDAR NPC01](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462) y [MDT02 de segunda cobertura](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10410230). Las dos búsquedas de productos oficiales de 50 cm devolvieron cero ficheros en ese punto. Se respetó la validación interactiva de descarga de CNIG. La distribución regional tiene nombres propios y queda pendiente comparar ambas copias byte a byte.

[IGN_WCS](IGN_WCS/) conserva las respuestas de capacidades y descripción de cobertura y tres recortes históricos de primera cobertura. El [servicio MDS](https://wcs-mds.idee.es/mds?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=mdsn_e025&SUBSET=x(436500,438000)&SUBSET=y(4571300,4572800)&FORMAT=image/tiff) permite sustituir el identificador de cobertura por cada uno de estos nombres.

- `mds05` contiene cotas absolutas de superficie a 5 m.
- `mdsn_e025` y `mdsn_v025` contienen alturas relativas de edificación y vegetación. Su paso nominal es 2,5 m. El servicio entregó 599 × 599 celdas, paso efectivo 1.500/599 m, EPSG 3042, ejes GDAL 2,1. La última columna del CSV de edificios resume las celdas positivas con centro dentro de la parte. La falta de celdas positivas carece de valor probatorio sobre la existencia de edificios actuales.

En una copia de trabajo, desde esta carpeta, usar Python 3.11 o posterior con laspy[lazrs], shapely 2, numpy, scipy, Pillow, matplotlib y GDAL con gdal_translate. Los scripts de cálculo regeneran sus resultados. El recuperador coteja SHA-256 y tamaño y rechaza sustituir LAZ distintos. La reproducción requiere conservar BaseOriginal/Base_Sepulveda y Arte/Geometria en su ubicación relativa.

```bash
python recuperar.py originales
python medir_lidar.py originales
python azogue.py originales/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz
gdal_translate -projwin 436500 4572800 438000 4571300 -co COMPRESS=DEFLATE /vsicurl/https://ftp.itacyl.es/cartografia/02_Altimetria/023_LIDAR/2017-2021/MDT-LIDAR_CE19_SE17_NW21_NE18-21_2x2/H50_0431/LIDAR_2017_CyL_2m_EL_mdt_som_hu30_H25_0431-1.tif ita_mdt02.tif
python perfiles.py ita_mdt02.tif
```

### Comprobación local

En la carpeta de entrega ejecutar `python verificar.py` con numpy, Pillow y gdalinfo. [Resultado guardado](Verificacion.txt). Se comprobaron los recuentos, los huecos de los perfiles, las diferencias agregadas, los identificadores, las geotransformaciones y los valores ausentes de los dos GeoTIFF. Los cuatro LAZ se cotejaron por tamaño y SHA-256 en una carpeta temporal con los nombres originales. El manifiesto de [huellas SHA-256](SHA256SUMS) permite comprobar los archivos de esta carpeta con `sha256sum --check SHA256SUMS`.

## Créditos y condiciones

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Adaptaciones de este estudio mediante recorte, filtrado, estadística, cambio de origen, rasterización y perfiles. MDS y MDS normalizados de primera cobertura y MDT05 del IGN / SCNE, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Condiciones de uso del IGN](https://www.ign.es/resources/licencia/Condiciones_licenciaUso_IGN.pdf).

El catálogo nacional indica CC BY 4.0 para el producto LiDAR citado. El directorio regional contiene también una [licencia general IGCYL-NC-2012](https://ftp.itacyl.es/cartografia/LICENCIA-IGCYL-NC-2012.pdf) y la [norma autonómica](https://bocyl.jcyl.es/boletines/2012/07/25/pdf/BOCYL-D-25072012-1.pdf) remite las coproducciones a sus acuerdos. Para explotación comercial, verificar qué condiciones rigen la copia regional o cotejar con un ejemplar de CNIG bajo su ficha específica. El estudio omite los LAZ brutos y el GeoTIFF autonómico.

Huellas derivadas de la Dirección General del Catastro, INSPIRE Buildings 40227, sin carácter oficial. Ejes © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Datos de partida y atribuciones adicionales en el [LEEME de la base](../../BaseOriginal/Base_Sepulveda/LEEME.md).
