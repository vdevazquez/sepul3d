# La cubierta de Fernán González 12 desde la calle de los Santos

[Alzado y pretil](../../../Referencias/Fernan12_ensayo.json) · [Control geométrico](Control571.json) · [Ensayo de encaje](Encuentro571.json) · [Volver al recorrido del Museo](../../Portales/Museo/LEEME.md)

La pieza [Cubierta571](../../Cubierta571_ensayo.blend) sustituye visualmente **solo la parte 0571** en el ensayo. Se conserva su huella de ocho lados y 78,1161 m². La [exportación GLB](../../Cubierta571_ensayo.glb) incorpora el cuerpo hasta la rasante y el tejado. Las caras sin documentación suficiente quedan lisas. El lote separado **Fernan12** aporta los huecos del testero en las aristas 5 y 6, el pretil y los apoyos bajo el alero. Los dos lotes comparten el origen local en E 437250, N 4572050, Z 900 m, en ETRS89 / UTM 30N. La cubierta carece de colisión adicional. La base original sigue disponible en el estudio comparado.

## Por qué se eligió B

La imagen catastral del 13 de abril de 2015 y la ficha 390 del catálogo del Plan Especial distinguen el tramo de teja curva sobre canecillos. En la toma aérea de 2025 aparecen tres pendientes dominantes. Se ajustaron al interior con una banda de guarda de 33 cm desde la huella, un intervalo vertical local de 94,35 a 96,70 m y una regresión robusta con escala de 55 mm. Se admitieron 355 de 358 retornos interiores en 2025. Los otros tres son retornos posteriores de sus pulsos. En dos de esos tres pulsos el primero alcanza la zona alta. En 2018 quedaron fuera 25 de 174. Se conservan las [observaciones discordantes](Pulsos571.json), incluidas las que no se pueden explicar por su posición en un pulso.

[A](Malla571_A.json) prolonga los planos interiores hasta el borde. [B](Malla571_B.json) estima por separado la caída exterior de los tres tramos expuestos y enlaza ambas lecturas en 1,4 m. Cada prueba retira una quinta parte de la muestra en rotación y vuelve a ajustar la malla. La tabla indica el percentil 95 del error vertical absoluto en las 457 observaciones de cubierta retenidas para control, incluidos los vuelos.

| Cómo se separó la muestra | A | B |
|---|---:|---:|
| Por orden de observación | 18,96 cm | 11,20 cm |
| Por zona de planta | 20,74 cm | 11,74 cm |
| Por franjas transversales | 19,58 cm | 11,68 cm |

Además, A dejaba 33.935 de 53.550 puntos de prueba de las piezas de madera por encima del tejado. En B todos quedan bajo la cara superior, a entre 3,56 y 4,29 cm de ella. Los nueve apoyos se insertan unos 8–9 cm en el espesor provisional de 13 cm. **Esto verifica el encuentro entre modelos**. La posición y la sección reales de los canecillos siguen pendientes de medición.

| Contraste sobre la planta del tejado B | Mediana del error absoluto | Percentil 95 |
|---|---:|---:|
| Vuelo de septiembre de 2025, utilizado en el ajuste | 3,35 cm | 11,02 cm |
| Campaña de 2018, independiente | 10,18 cm | 26,24 cm |

La cubierta ocupa 86,2825 m² en proyección horizontal. Hay 355 vértices y 639 triángulos en la superficie superior antes de dar espesor y de modelar la silueta. Z local va de 94,600 a 96,113 m. El [control del GLB](ControlGLB571.json) comprueba las dos primitivas sólidas por separado, las normales y las coordenadas UV métricas. En 4.872 triángulos exportados no hay aristas de borde ni aristas con más de dos caras dentro de cada sólido.

## Límites que deben conservarse

- El vuelo del testero de 42,5 cm enlaza con las piezas de madera. Los retornos más salientes de 2018 y 2025 alcanzan 45,8 y 31,2 cm en las secciones consideradas. La dispersión y la densidad de muestreo impiden asegurar el espesor y el ancho del remate.
- Se ensayan 31,0 y 27,8 cm en los tramos laterales. Un retorno de 2018 llega a 54,9 cm. Falta una lectura ortogonal o medición del borde. Un residuo aislado de más de un metro en 2025 tampoco permite deducir la forma de un objeto sobre la cubierta.
- La cantidad y curvatura de tejas del borde, la tonalidad y los encuentros con la medianera son aproximaciones. Las ortofotos de julio de 2023 y del vuelo de 2025 permiten cotejar planta y apariencia general. Su color depende de la luz y de la compresión.
- La [rasante de la esquina](../../../Referencias/Fernan/Pie0571.json) se aplica en el montaje integrado. El archivo aislado de cubierta sirve para revisar su geometría.

## Cómo repetirlo

Ejecute en `Arte/Geometria` con Python, NumPy, SciPy, Shapely, Pillow, laspy y lazrs. [campanas.py](../../Portales/campanas.py) verifica las huellas SHA-256 de los dos LAZ oficiales antes de leer las ventanas de interés. Defina `LIDAR_2018` y `LIDAR_2025` con los archivos descargados en su equipo. Los originales se consultan en el [directorio de la segunda cobertura, H50 0431](https://ftp.itacyl.es/cartografia/02_Altimetria/023_LIDAR/2017-2021/LAZ_RGBIr/Resto-CYL_LAZ_rgbi/H50_0431/) y en la [ficha de la tesela de 2025](../../../Precision/Teselas_2025.json).

```sh
export LIDAR_2018=/datos/LIDAR_PNOA_H10-0431_2-1_xy_436-4574_SE-17_hu30_rgbi.laz
export LIDAR_2025=/datos/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz
python3 Techos/Fernan12/malla571.py
python3 Techos/Fernan12/encaje571.py
python3 Techos/Fernan12/pulsos571.py
blender -b --factory-startup -t 1 -noaudio --python-exit-code 4 -P Techos/Fernan12/modelo.py
python3 Techos/Fernan12/control.py
```

El paso de Blender vuelve a escribir la versión B. Para revisar la superficie sin recalcular los LAZ basta abrir el archivo de Blender o usar las mallas A y B ya derivadas. Las fechas del vuelo de la segunda cobertura son 15 de agosto y 13 de septiembre de 2018, aunque el identificador regional lleva el año 2017. La tercera cobertura se obtuvo el 13 de septiembre de 2025.

## Créditos

Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Ortofotografía derivada de PNOA MA 2023 y OrtoExpeditaLIDAR2025 CC BY 4.0 scne.es. Dirección General del Catastro, INSPIRE Edificios y Direcciones de Sepúlveda 40227, consulta de 21/08/2026. Datos transformados sin carácter oficial. La consulta exterior de 2015 y el [Plan Especial de Sepúlveda](https://servicios.jcyl.es/PlanPublica/ldoc_files.do?cDocId=292892), catálogo de 2016, ficha 390, páginas 257–258, se utilizaron para comprobar hechos visibles. No se incluyen imágenes ni planos de estas dos consultas.
