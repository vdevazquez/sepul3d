# La puerta del Regidor · Plaza de España 1

[Abrir el comparador](Comparar.html) · [Ensayo en Blender](Portada.blend) · [Modelo GLB](Portada.glb) · [Comprobación de 2016](Reserva.json) · [Tendidos opcionales](Tendidos/LEEME.md)

**La opción B es la que utiliza el [lote actual del Castillo del Reloj](../../Castillo_ensayo.glb).** El modelo [Portada.glb](Portada.glb) contiene el mismo lote completo. En el comparador, A corresponde a [Fábrica](../Materiales/LEEME.md). B conserva ese trabajo de piedra y sustituye los volúmenes del portal y parte del zócalo. La [captura C108 con el suelo de la plaza](../../Capturas/Piloto_C108.png) permite comprobar el encuentro de los peldaños con la rasante del montaje.

Las tres primeras comparaciones muestran el lote aislado. Las dos últimas, C100 y C72, ensayan además unos [tendidos opcionales](Tendidos/LEEME.md). Solo la portada y el basamento pasan al juego en esta revisión. Las trazas aéreas siguen pendientes de comprobación.

Para ver la puerta desde la plaza, abrir [C108](Comparar.html?vista=C108). Los botones A y B alternan las imágenes completas. La línea se mueve con el dedo, el ratón o las flechas del control. Al pulsar la fotografía se abre la miniatura completa. Los enlaces a Wikimedia permiten ampliar cada original con conexión.

## Qué aparece en las fotografías

Las tomas [frontal](https://commons.wikimedia.org/wiki/File:Fachada_de_la_Casa_del_Regidor,_Sep%C3%BAlveda.jpg) y [oblicua](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg) son de Jl FilpoC, 18/02/2025, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Se incluyen las miniaturas ya publicadas en Referencias. Los [contornos y firmas de los originales](../Portal1/Lectura.json) se conservan por separado. En ambas imágenes se reconocen la junta central y los recuadros de las dos hojas. La sombra modifica mucho la lectura del lado izquierdo. La fachada no tiene una iluminación uniforme.

El modelo usa cuatro columnas y ocho filas por hoja, una banda superior oscura, un tapajuntas y nueve contornos sucesivos en cada panel. La nueva [carpintería](puerta.py) sustituye las 194 cajas del estudio anterior. El paso nominal es 203 mm en horizontal y 256,8 mm en vertical. Las hojas se representan cerradas y centradas sobre el hueco disponible. El perfil del bisel, la profundidad de los rebajes y el color de la madera son estimaciones visuales. Se dejan pendientes la posible asimetría, los elementos de herraje, la holgura y el desgaste. No se han aplicado píxeles de las fotografías a la madera.

Se conservan la señal del 1, las placas de la fachada y la esfera del reloj modeladas en [Portal1](../Portal1/LEEME.md). El paño neutro de la derecha sigue pendiente de una lectura fiable. El ensayo no añade colisiones, puertas practicables, interiores ni cambios de rasante.

## Medir en fotografías diferentes

[Medidas de 2025](Medidas.json) · [Control de 2016](Reserva.json) · [Cámaras y luz](Vistas.json)

Se rectifican cuatro esquinas del hueco y se toman 400 × 400 muestras de luma. El desplazamiento horizontal que mejor repite el dibujo se estima por autocorrelación en el interior de cada hoja. Un análisis de frecuencia en vertical busca el máximo entre seis y doce ciclos por altura. La frecuencia medida a lo largo de toda la luz incluye las bandas superior e inferior. La dimensión métrica depende de la abertura provisional, de 1,879 × 2,511 m.

| Error absoluto respecto a las fotos | Base A | Ensayo B |
|---|---:|---:|
| Paso horizontal, media de dos tomas de 2025 | 32,79 mm | 2,53 mm |
| Paso vertical, mismas tomas | 54,84 mm | 3,07 mm |
| Luma mediana, 0 a 255 | 16,24 | 5,00 |
| Paso horizontal, hoja izquierda de 2016 | 28,19 mm | 4,70 mm |
| Paso vertical, franja visible de 2016 | 71,50 mm | 15,96 mm |

La [fotografía de Benjamín Núñez González del 02/07/2016](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonzalez,_Sep%C3%BAlveda,_2016_02.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), se reservó para contrastar el nuevo despiece. Ya se había utilizado para el análisis del castillo. El extremo inferior derecho aparece oculto. Para el paso horizontal se compara solo la hoja izquierda. En vertical se aplica la misma máscara del 13 al 81,5 % del hueco a esa fotografía y a los dos modelos. La claridad en la sombra de 2016 no permite calibrar el color.

Estos errores miden la coincidencia entre motivos proyectados, sin expresar precisión de obra. El control de 2016 mejora en ambos ejes, aunque mantiene una diferencia vertical de alrededor de 16 mm. La comparación de color depende de la exposición, el proceso de cámara y la luz de Blender.

## El desplazamiento en el zócalo

[Detalle ortogonal](Comparar.html?vista=Zocalo) · [Puntos y perfiles](Zocalo.json) · [Cálculo](zocalo.py)

La abscisa U arranca en el punto local E 47,35 m, N −20,64 m y crece según la dirección normalizada (3,34, 9,36). Se aplica la homografía del [frente 0540](../../../Referencias/Contraste_F01.json) a las fotografías de 2025. En la coronación de la izquierda se fija el tramo entre su arista exterior y el borde de la jamba, de 0 a 4,724 m en el modelo. Los puntos se contrastan con máximos oscuros de perfiles de 35 muestras a través de cada hilada.

| Coronación izquierda | Junta 1 | Junta 2 |
|---|---:|---:|
| Frontal de 2025 | 1,618 m | 3,020 m |
| Oblicua de 2025 | 1,612 m | 3,037 m |
| Media adoptada | 1,615 m | 3,029 m |
| Proyección de 2016 respecto al modelo completo | 1,799 m | 3,190 m |
| Proyección de 2016 referida a la misma jamba | 1,702 m | 3,094 m |

La primera propuesta de 1,560 y 2,965 m difería en 23,9 y 22,5 cm de la proyección de 2016. Con la corrección de los extremos del tramo en 2025, las discrepancias absolutas son 18,4 y 16,1 cm. En la imagen de 2016 la arista izquierda está tapada. Sí se identifica el punto donde el borde del umbral alcanza el labio de la piedra a (2049, 2403) px del original de 4000 × 3000. Con la [óptica de 2016](../Mirada/Proyeccion.json) se proyecta en U 4,82065 m. El desplazamiento local del pie de jamba es +9,66 cm. Al restar solo esa traslación se conservan residuos de **+8,71 y +6,47 cm**. La separación de las dos juntas resulta 1,392 m en 2016 y 1,414 m en el nuevo ensayo.

A la derecha, el arranque de la coronación está tapado en 2016. Se mantienen los indicios de 2025 en U 8,035 y 8,300 m. Las dos perspectivas de 2025 discrepan en 14,2 y 9,4 cm respecto de la jamba. El control global de 2016 da −6,25 y −1,33 cm. El máximo inferior tiene solo un 4,7 % de contraste relativo. Conviene volver a medir ambos encuentros in situ.

El banco de la plaza se interpone en la lectura inferior izquierda de 2016. Se ha descartado la junta que se había inferido en U 4,00 m. El basamento reproduce cuatro divisiones observadas, sin extender el aparejo de la fachada a piezas no identificadas. Los biseles de 10,5 mm son provisionales. Solo en el detalle ortogonal se oculta el terreno gris a la cámara para revisar la cara inferior de la piedra. El alzado de planta baja y C108 conservan el soporte gris.

## Geometría y coste

[Control directo del GLB](Malla.json) · [Lote, medidas y firmas](Portada.json)

| Dato | A | B |
|---|---:|---:|
| Triángulos de la madera modificada | 2.328 | 4.496 |
| Triángulos de las seis bandas de piedra | 72 | 212 |
| Triángulos del lote completo | 62.368 | 64.676 |
| Primitivas del lote | 10 | 10 |

Se conservan 59.968 triángulos con posición, normal, color y UV idénticos al comparar sus datos de coma flotante de 32 bits. Las cajas de las seis bandas difieren como máximo en 0,00166 mm por redondeo de coordenadas. El contorno de la madera se conserva en 0,00016 mm. Los perfiles tienen normales concordantes con la orientación de cara. Las áreas UV de las bandas de piedra, convertidas a metros, quedan entre 0,99993 y 1,00004 veces su área geométrica.

El GLB ocupa 6.647.228 bytes. El aumento de 2.308 triángulos no crea materiales adicionales. La [reimportación](../../control_glb.json) conserva las diez primitivas. Los [97 perfiles](control_perfil.json), las [costuras UV](control_uv.json) y las [852 secciones](control_secciones.json) reproducen los controles de Fábrica. Los tiempos de los renders fijos de Blender no miden el rendimiento del juego.

## Reproducción

Trabajar desde Arte/Geometria en una copia del proyecto con Blender 4.3.2, Python, NumPy, SciPy, Pillow y, para el lector, Chromium y Playwright. Las variables de las fotografías apuntan a los originales completos enlazados arriba. Los cálculos comprueban sus firmas antes de leerlos.

~~~sh
C=Castillo/Carpinteria
blender -b --factory-startup -t 1 --python-exit-code 4 -P "$C/modelo.py"
python3 -B "$C/control.py"
blender -b --factory-startup -t 1 --python-exit-code 4 -P "$C/vistas.py"
python3 -B "$C/zocalo.py" "$FOTO_REGIDOR" "$FOTO_CASTILLO"
python3 -B "$C/medir.py" "$FOTO_REGIDOR" "$FOTO_CASTILLO"
python3 -B "$C/reserva.py" "$FOTO_2016"
python3 -B "$C/comparar.py"
python3 -B "$C/prueba_lector.py"
python3 -B "$C/vigencia.py"
python3 -B "$C/comparar.py" --autonomo Portada.html
~~~

Para actualizar el lote desde el estudio de carpintería, ejecutar también las comprobaciones de geometría y el instalador. Las escenas anteriores del reloj, la placa y las texturas se conservan como antecedentes.

~~~sh
for control in perfil control_uv secciones
do
  python3 -B "Castillo/$control.py" "$C/Portada.glb" || exit 1
done
blender -b --factory-startup -t 1 --python-exit-code 4 -P modelo_castillo.py
~~~

El proceso crea el estado intermedio de la madera en un directorio temporal y lo combina con la piedra. Se reutilizan dos capturas de la versión A de [Fábrica](../Materiales/Vistas.json), verificadas por su firma. El detalle del basamento se genera de nuevo para las dos versiones. El modo opcional SOLO_ZOCALO=1 recalcula ese detalle si los modelos, la iluminación y las vistas restantes permanecen intactos.

La página autónoma incluye las imágenes y puede abrirse sin servidor. Los controles del lector se guardan en [Prueba_lector.json](Prueba_lector.json). En Chromium se comprobaron cinco pares de imágenes en escritorio de 1380 × 860 y móvil de 390 × 825, tanto con rutas locales como con las imágenes dentro del HTML. Pasaron el selector de fotos, los detalles, el arrastre y el ajuste por teclado. No hubo errores de página ni solicitudes externas. El [control de vigencia](vigencia.py) requiere las cinco vistas. Para reproducir también el [estudio de tendidos](Tendidos/LEEME.md), ejecutar sus pasos antes de generar la página. Los archivos de Blender y los PNG contienen datos de sesión y de renderizado, por lo que las firmas binarias de una regeneración pueden cambiar.

Las capturas de este análisis se ofrecen bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Datos transformados de la Dirección General del Catastro, municipio 40227, sin carácter oficial. Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022–2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) [scne.es](https://scne.es). © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.
