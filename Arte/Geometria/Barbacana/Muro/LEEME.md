# La muralla sobre la calle Barbacana

En la [vista C86](../../Capturas/Piloto_C86.png) se distingue el paramento al subir hacia la corona. [C87](../../Capturas/Piloto_C87.png) lo muestra junto a los primeros tejados de 0585. La [sección de contraste](Medidas.json) cruza el vuelo PNOA de 13/09/2025 con la línea de muralla [OSM 636250181](https://www.openstreetmap.org/way/636250181), etiquetada como `barrier=city_wall`. La línea pasa cerca de la banda alta. Si se usara su traza para situar el pie, se ganaría indebidamente una mediana de 1,76 m de espacio horizontal en la calle.

## Pie y coronación

Se midieron [22 secciones transversales](Anchura.csv) en el tramo principal, de U = 0,50 a U = 21,50 m cada metro, con origen local (23,75, 26,75) y eje longitudinal (−0,495203044, 0,868777270). Se mide desde la alineación de los números 8, 10 y 12 de Barbacana. Las longitudes de la tabla son proyecciones horizontales salvo donde se indica otra unidad. Una sección de fachada a pared incluye aceras y obstáculos. El paso útil debe medirse a pie de calle.

| Magnitud | Mínimo | Mediana | Máximo |
|---|---:|---:|---:|
| Fachada a pie | 6,68 m | 7,66 m | 8,65 m |
| Fachada a coronación | 8,26 m | 8,82 m | 9,39 m |
| Fachada a línea de muralla OSM | 9,05 m | 9,46 m | 9,86 m |
| Eje viario a pie | 2,10 m | 3,03 m | 4,46 m |
| Retranqueo entre pie y coronación | 0,74 m | 1,13 m | 1,90 m |
| Desnivel vertical del paramento | 9,68 m | 9,94 m | 10,12 m |
| Inclinación transversal | 79,31° | 83,51° | 85,68° |

El [recorte de terreno](../../../Nube/Borde.json) sustituye 420 celdas con 370 vértices y 598 triángulos. Se ha aplicado el material del muro a 282 caras de arranque y 42 de pared. El color aéreo, la intensidad y la etiqueta de clase se conservan como controles. Dentro de una tolerancia de 20 cm hay 126 retornos en el arranque y 93 en la pared de la misma pasada. De estos últimos, 60 son retornos posteriores al primero y 70 tienen clase 4 o 5. La clasificación por sí sola tampoco demuestra vegetación sobre el paramento. La perspectiva de septiembre de 2026, consultada para [el número 9](../Nueve/LEEME.md), permite aproximar el acabado irregular. Quedan por confirmar la transición de roca a fábrica, el despiece real, el pie cubierto por peatones y cualquier drenaje. No se abrieron huecos de desagüe.

El [control de coronación](../../../Precision/Paso591/Merlones/Grupos.json) identifica doce agrupaciones de 75 retornos altos, cotejadas con los retornos inferiores, y un paso medio cercano a 1,86 m. La pieza se limita al tramo de datos con apoyo. El último resalte queda cortado al final de la banda. La [verificación de contacto](Union.json) proyecta los triángulos de cubierta y base de la pieza sobre la superficie de terreno y evalúa los extremos en cada intersección. Hay 898 vértices de recorte sobre 14,221 m². La base entra en el terreno de 76 a 88 mm y la altura exterior va de 0,30 a 1,99 m. El paño no llega a tocar 0585. Se conserva la [transición inclinada](../Nueve/Junta.json). Son distancias internas entre mallas y no precisiones arqueológicas.

## Cómo se eligió el acabado

Se han conservado las pruebas de una misma vista con [A](Continuidad/Junta_A.png), [B](Continuidad/Junta_B.png) y [C](Continuidad/Junta_C.png). También se pueden cotejar C86 y C87 en la [carpeta de comparación](Continuidad/). **B está integrada.** La colocación, los colores base por vértice y las aberturas permanecen iguales en las tres pruebas. A usa la caliza del castillo en la pieza norte y en la coronación. B prolonga el patrón del muro por el retorno y la coronación, dejando el contraste de color de cada cuerpo. C reduce el relieve y el contraste de la caliza conservando una escala de juntas diferente.

| Muestreo frontal cada centímetro | Variación relativa del color lineal | Salto absoluto medio por cm | Relieve aparente P90 por cm |
|---|---:|---:|---:|
| Muro junto al encuentro, 46.371 muestras | 0,150 | 0,0091 | 7,41 mm |
| [Retorno A](Contraste.json), 44.806 muestras | 0,353 | 0,0519 | 13,87 mm |
| [Retorno B](Continuidad/Contraste_B.json), 44.806 muestras | 0,161 | 0,0095 | 7,10 mm |
| [Retorno C](Continuidad/Contraste_C.json), 44.806 muestras | 0,205 | 0,0298 | 8,48 mm |

La escala aparente de juntas de B es la más próxima a la del resto del paño en esta prueba. La referencia exterior disponible permite verificar continuidad y silueta, pero no el tono de cada piedra. El color y la altura se generan con [ecuaciones y semilla propias](paramento.js). La [ficha de los mapas](Mapas.json) establece 2.048 × 1.024 píxeles en RGB lineal sobre 29,333 × 14,667 m. En Blender, U se divide por el ancho y la V se obtiene restando 75,5 m a la cota local y dividiendo por el alto. En glTF la coordenada vertical se invierte. El relieve de 58 mm modifica el sombreado sin modificar los apoyos ni las colisiones. La [prueba de lectura](Continuidad/Lectura.json) usa GLTFLoader de Three.js r170. Los errores de transformación y de posición en las caras frontales quedan por debajo de 0,001 píxel y 0,004 mm, respectivamente. El control compara el mismo modelo transferido entre programas.

## Papelera cartográfica

El [punto OSM 13980303220](https://www.openstreetmap.org/node/13980303220), editado el 01/07/2026, se sitúa en (19,374, 35,412) m, 64 cm hacia dentro desde el pie. La proyección sobre la pendiente cae a Z local 77,41 m. El [cruce con 209 contornos](Papelera.json) dejó cero elementos de calle en un radio de 2 m. El vuelo es anterior a la edición del punto. Los tres retornos separados más de 30 cm de la pared no acreditan la base ni el tipo de papelera. Se ha conservado para el reconocimiento en campo, sin colocar obstáculo en el itinerario.

## Reproducción

Desde Arte/Geometria, con Python, NumPy, Shapely 2, laspy, lazrs y Node, indique la ruta al LAZ original en la variable LAZ. El proyecto incluye los resultados derivados y permite revisar el control sin descargar el vuelo.

```sh
python3 Barbacana/Muro/medidas.py "$LAZ"
python3 Barbacana/Muro/papelera.py
python3 Barbacana/Muro/union.py
node Barbacana/Muro/mapas.mjs
node Barbacana/Muro/Continuidad/lectura.mjs
for alternativa in A B C
do
    python3 Barbacana/Muro/contraste.py "$alternativa"
done
```

Las caras de Remate y Merlones mantienen coordenadas métricas en los GLB. El acabado B se aplica al ensamblar el estudio. Los archivos de control con prefijo Inicial y la diferencia de código en Continuidad documentan el paso previo.

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, INSPIRE, municipio 40227. Información transformada sin carácter oficial.
