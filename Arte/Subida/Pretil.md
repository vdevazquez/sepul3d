# El pretil entre la Subida y el pórtico de El Salvador

**14 de diciembre de 2026.** La parte alta y la calle contigua conservan sus propios niveles. El recorte de suelo y el pretil están incorporados al prototipo. Se han comprobado por separado la forma, la navegación y la cámara. Siguen pendientes la anchura real de la albardilla, el aparejo, las juntas, el final de cada extremo y los escalones de acceso al templo. El pretil de la curva junto a la plaza Eulogio Horcajo es otro elemento del itinerario.

[Plano y cortes](Control_Pretil.pdf) · [Llegada a la iglesia](Capturas/Pretil_abside.png) · [Vista hacia el portal](Capturas/Pretil_llegada.png) · [Camino alto](Capturas/Pretil_alto.png) · [Camino bajo](Capturas/Pretil_bajo.png) · [Giro junto al ábside](Capturas/Pretil_giro.png)

## Cómo se separaron los dos suelos

Se tomó una línea de la parcela del templo en la publicación INSPIRE del Catastro del 21 de agosto de 2026. La [comprobación de la geometría](medir_pretil.py) exige que la misma parcela contenga los centros de las partes 0394, 0395 y 0396 y que coincidan los dos vértices de esta linde. Sirve de referencia local sin fijar por sí misma la posición de un muro.

* P se sitúa en X −60,2785 e Y 36,6215. Q se sitúa en X −92,2790 e Y 41,0520. El eje S crece desde P hacia el oeste a lo largo de los 32,306 m de la linde. El desplazamiento perpendicular E es positivo hacia la calle baja. En la Subida se emplea otro eje, medido desde el Teatro.
* Se trabaja en metros. Para pasar a ETRS89 / UTM 30N hay que sumar 437250 m a X y 4572050 m a Y. Las cotas del juego se convierten en alturas del vuelo sumando 900 m.
* El [recorte de observaciones](observaciones_pretil.json) conserva la clase y la intensidad originales. Incluye la posición del primer y el último retorno de cada pulso para comprobar las zonas donde un rayo inclinado atravesó dos niveles. Se utilizó el vuelo LiDAR del 13 de septiembre de 2025, tesela 437-4573.
* Hay 100 primeros retornos en la banda alta y estrecha que sigue la coronación del pretil. El clasificador del vuelo asignó 28 a vegetación baja y 72 a vegetación media. En 71 pulsos también hay una segunda altura al lado bajo, con diferencia mediana de 1,413 m y separación lateral mediana de 33,66 cm. Las dos distancias describen un rayo oblicuo. La mayor separación longitudinal entre los 100 apoyos es 70,34 cm.
* El 90 % central de los ecos de la coronación ocupa una franja de 47,65 cm centrada en E −7,59 cm. La sección de ensayo usa 48 cm y centro E −7,60 cm. La línea media sube de 1008,020 m a 1010,106 m en 32,23 m. La dispersión transversal de los impactos solo permite estimar el ancho.
* La banda pegada al pórtico entre S 16 y 29 m contiene 27 retornos altos de clase 3. En 22 casos el mismo pulso toca primero el alero clasificado como edificio, a cotas entre 1014,784 y 1015,077 m. Los segundos impactos quedan entre 1008,789 y 1009,395 m. Su alineación, su continuidad con el suelo vecino y el espacio peatonal visible en las referencias justifican ensayar ese nivel. El intervalo máximo sin apoyos del lado alto alcanza 2,40 m. Se conserva la clasificación original en todos los registros.
* La [medición reproducible](medicion_pretil.json) compara curvas de uno a dieciséis intervalos. Se retiran por turnos franjas completas de un metro, y entre los modelos crecientes a menos de 1 mm del mejor error cuadrático medio se escoge el más sencillo. La coronación se ajusta con una recta, el paso alto con cinco intervalos y el bajo con diez. Se añaden al ajuste del lado alto dos pendientes transversales regularizadas. El cambio entre ambas queda entre S 14 y 18 m. Su prolongación bajo el borde del alero es provisional.

En la curva hacia el arranque del pretil hay **ocho impactos** sobre el remate, cuatro con un retorno adicional en el nivel inferior. Se sitúan entre 89,22 y 91,53 m del eje de la Subida, de 2,72 a 3,25 m a su izquierda en ascenso. El tramo oblicuo del modelo mide 2,494 m en planta y va de X −58,055 e Y 35,546 a X −60,268 e Y 36,697. El ajuste cuadrático comparte con la recta la cota en la unión. Las dos rasantes de este giro se estiman con 9 y 13 observaciones. Las clases 1, 3 y 4 usadas en el estudio se tratan como hipótesis de interpretación local.

## Error en metros y centímetros

El modelo de partida interpola suelo de clase 2 en una cuadrícula de 50 cm. Ante el pórtico se apoya en el nivel equivocado cuando el alero oculta el paso alto. El [control de las dos superficies](control_pretil.json) vuelve a evaluar el terreno triangulado con precisión de 32 bits. Se indica la raíz del error cuadrático medio en el conjunto usado para construir el ensayo. Los subconjuntos de la tabla se solapan.

| Posición | Ecos | Cuadrícula inicial | Suelo del ensayo |
|---|---:|---:|---:|
| Paso alto | 143 | 42,36 cm | 2,30 cm |
| Solo clase 2 del paso alto | 75 | 3,47 cm | 2,16 cm |
| Ante el pórtico entre S 16 y 29 m | 27 | 91,56 cm | 2,19 cm |
| Calle baja | 175 | 2,21 cm | 1,91 cm |
| Giro, parte alta | 9 | 4,32 cm | 3,37 cm |
| Giro, parte baja | 13 | 4,66 cm | 4,36 cm |

Hay empeoramientos particulares de hasta 6,80 cm en el lado alto. En el giro bajo el error absoluto mediano crece de 2,93 a 3,49 cm. Al retirar franjas enteras de un metro, los errores absolutos del percentil 95 en la curva de la coronación y en los perfiles alto y bajo son 9,48, 5,22 y 4,53 cm. En el corto retorno hacia la cuesta, al retirar un eco cada vez, el percentil 95 de la coronación alcanza 10,23 cm. Todos los datos proceden del mismo vuelo. Queda pendiente el contraste con mediciones independientes a pie de calle.

## Qué se entrega

* [PiePretil.json](PiePretil.json) sustituye 518 celdas, 129,50 m². Mantiene los 184 lados de su perímetro, 536 posiciones de la cuadrícula, 346 ajustes de altura interiores y 218 vértices nuevos. Suman 754 vértices y 1322 triángulos. La altura de los nodos anteriores cambia entre −40,46 y +113,11 cm. La pieza es disjunta de los cuatro recortes anteriores. Comparte 11 puntos y 10 aristas con [Desembarco](Desembarco.md).
* La transición entre cotas discurre entre E −21,7 y +5,9 cm en la recta y sigue el giro en la cabeza de la cuesta. Las 218 caras de pendiente mayor de 45° quedan dentro de la huella del pretil o de la galería. El jugador no debe atravesar el salto de cota. La distancia mínima en planta del pretil a los ejes de la Subida, el paso alto y la escalera lateral es de 2,74, 0,75 y 0,64 m, respectivamente.
* [Pretil_ensayo.blend](Pretil_ensayo.blend) conserva seis cámaras a 1,65 m del suelo y el contexto de la rasante. Para las vistas de contexto se importa la iglesia desde [el modelo del templo](../Referencias/Salvador_ensayo.glb) después de guardar. El [archivo de juego](Pretil_ensayo.glb) contiene el pretil con 15 440 triángulos. Las piedras y el mortero se dibujan mediante geometría propia. Su color, la modulación y los biseles no son medidas de la fábrica real.
* Los [41 prismas de colisión](mobiliario_pretil.json) conservan las cotas superior e inferior de cada sección en metros locales. El [control en Blender](prueba_pretil_blender.json) abrió el BLEND, reimportó el GLB y contrastó los cierres de los 41 prismas con la rasante del prototipo. En 4152 cortes verticales a lo largo del eje y dos paralelas a 18,5 cm, el sólido siempre cruzó la cota de apoyo. La mayor diferencia entre coronación teórica y primer contacto visible desde arriba es 9,90 cm en juntas estrechas donde se ve el mortero.
* En la pilastra de esquina de la galería 0396 se añadieron dos cajas de colisión, una para el cuerpo y otra para la moldura. La [copia de comprobación](Pilar0396_estudio.json) es idéntica a [la activa](../Referencias/mobiliario_salvador.json). Solo se importa la activa. La discrepancia de las ocho esquinas exteriores con el GLB fue inferior a 0,01 mm. Es una verificación digital de la correspondencia, independiente de la precisión del elemento real.

## Resultado de juego

El [ensayo a 60 Hz](prueba_pretil.json) comprueba 323 750 posiciones de la rasante entre el cálculo aislado y la versión integrada. Las 64 marchas manuales paralelas a ambos lados, las cuatro marchas completas de la Subida y las cuatro del paso junto al pórtico terminan. Se corrigen ocho detenciones al correr. De las cuatro marchas adicionales por la [escalera lateral](Escalera_lateral.md), dos siguen deteniéndose en el mismo sitio previo al ajuste. En total se cuentan **74 de 76 recorridos completos**, con 55 410 pasos de simulación, sin contactos ni bajadas de la cámara por debajo del margen. Los coches se desactivaron y quedaron activos el arbolado y los modelos de ensayo.

Se intentó cruzar el pretil 692 veces. Antes se atravesaba la línea en 667 pruebas. Con el volumen activo ningún intento atraviesa la huella y tres movimientos rodean un extremo. La transición de cámara próxima en las 32 marchas del lado bajo reduce el mayor desplazamiento entre pasos de 116,29 a 19,85 cm. Se usa una vista cercana en 208 pasos del conjunto.

El [control de la pilastra](prueba_pilar.json) repite doce trayectos con 2520 posiciones próximas. De 85 muestras que acercaban la cámara a menos de 12 cm de la geometría, quedan cero con los dos límites verticales activos. La distancia mínima resultante es 18,61 cm. Las dos detenciones de la calle lateral persisten.

La segunda comprobación en Blender recorre las 39 600 posiciones de las 76 marchas situadas entre S −10 y 40 m. En los 65 632 triángulos del pretil y del templo no se detecta oclusión de ojos ni torso. Las distancias mínimas de cámara, ojos y eje del cuerpo a esas mallas son 18,61, 28,03 y 27,51 cm. La última queda muy próxima al radio de 27,5 cm. La prueba toma seis alturas del avatar y no incluye todas las animaciones ni todos los ángulos. Estos resultados describen la marcha web, sin ejecución de Unreal Engine.

## Reproducción

Los apoyos seleccionados se incluyen en el proyecto. El recálculo de la fuente completa utiliza los archivos originales de la tesela y del ZIP de parcelas, Python con laspy, lazrs, NumPy, SciPy y Shapely 2.1 o posterior. Los comandos se ejecutan desde Arte/Subida en una copia de trabajo.

```sh
python medir_pretil.py PNOA_2025_437_4573.laz cp.zip
```

Para partir del recorte incluido se sustituye la orden anterior por la primera del bloque siguiente. La comparación de navegación requiere Node 24, el catálogo del prototipo regenerado y el terreno activo. Los procesos de control cargan las alternativas únicamente en memoria.

```sh
python medir_pretil.py --local
python pie_pretil.py --guardar
blender -b --factory-startup --python-exit-code 1 --python modelo_pretil.py
node ../../PrototipoWeb/catalogo.mjs
node prueba_pretil.mjs --guardar
blender -b --factory-startup --python-exit-code 1 --python prueba_pretil_blender.py
blender -b --factory-startup --python-exit-code 1 --python prueba_pilar.py
```

Con SOLO_RENDER=1 se pueden regenerar las vistas conservando los modelos guardados.

```sh
SOLO_RENDER=1 RENDER=1 MUESTRAS=18 PORCENTAJE=80 blender -b --factory-startup --python-exit-code 1 --python modelo_pretil.py
```

## Documentación de contraste

Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, 40227, edición INSPIRE del 21 de agosto de 2026. Producto derivado sin carácter oficial. Ejes © colaboradores de OpenStreetMap, ODbL 1.0. Véanse [fuentes y condiciones de uso](LEEME.md#fuentes-derechos-y-fechas).

Se contrastaron las vistas de [Borjaanimal de 2008](../Referencias/Fotografias/sanexterior.jpg), CC BY-SA 3.0 ES, [Windwhistler de 2009](../Referencias/Fotografias/portico.jpg), CC BY-SA 3.0, y [Borjaanimal de 2017](../Referencias/Fotografias/vista2017.jpg), CC BY-SA 4.0. El [índice fotográfico](../Referencias/Fotografias.csv) conserva procedencia y licencias. La vista institucional de Subida Salvador 13 del 13/04/2015 a las 18:38:04 aporta color y presencia de un cierre lateral en la parte alta. Se usó para comprobar hechos observables y queda fuera de la entrega. Las fechas y el ángulo de las fotografías limitan la identificación de reparaciones posteriores y de los remates ocultos.
