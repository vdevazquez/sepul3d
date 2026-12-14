# Losas de la Cárcel y curva de la Barbacana

[Abrir el comparador de Blender](Comparar.html) · [Control de la Cárcel en Three.js](../../Referencias/Pavimentos/Comparar.html) · [Control de la Barbacana en Three.js](../../Calzada/Adoquin/Comparar.html)

**Para consultar un punto**, coloca el puntero sobre la imagen. También se puede tocar la pantalla o seleccionar la vista con el tabulador y mover el círculo con las flechas. Inicio vuelve al rayo central. El deslizador enseña A a la izquierda y B a la derecha. Se pueden abrir los PNG a tamaño completo.

El escenario mantiene sus cotas. En ambas pruebas cambian el material y su proyección sobre la lámina visual. Se conservan las mallas, las transiciones de borde de la Barbacana y las superficies físicas que pisan los personajes. La [referencia del ensayo](Base.sha256) es la escena 03 de PLANO 10. Los ocho renders aíslan el nuevo acabado de cada zona en memoria. Otros cambios de arquitectura del montaje general pueden verse en las [vistas piloto](../Atlas.html).

## Qué se ha medido

| Encuadre | Cámara | Punto central a | Rayos que alcanzan el paño | Superficie visible ponderada | Luma A → B | Detalle A → B |
|---|---|---:|---:|---:|---:|---:|
| Cárcel | C110 | 6,05 m | 875 | 38,0 % | 174,8 → 167,4 | 4,0 → 6,5 |
| Barbacana 1 | C111 | 4,87 m | 1122 | 41,7 % | 43,0 → 46,4 | 1,9 → 3,1 |
| Barbacana 4 | C112 | 5,38 m | 854 | 29,9 % | 39,8 → 43,8 | 2,0 → 3,1 |
| Barbacana 12 | C113 | 5,63 m | 1029 | 38,4 % | 118,4 → 129,7 | 2,0 → 3,8 |

Cada cámara está a 1,65 m sobre el terreno, con 56° de campo vertical. Hay 2304 rayos en una cuadrícula de 64 × 36 y un rayo central adicional. La intersección más próxima se calcula en la geometría del montaje. Las celdas que alcanzan primero otra superficie se omiten. El límite es 60 m. La columna ponderada suma la opacidad interpolada de cada impacto sobre el paño y divide por el número total de celdas. La lectura no incluye el efecto del filtrado, la transparencia de objetos interpuestos ni las sombras.

De los 9216 rayos de cuadrícula, 3880 alcanzan la lámina estudiada. El comparador presenta el centro de la celda señalada. Los cálculos de luma y detalle utilizan solo las 2557 celdas con opacidad superior al 99,9 %. La luma es la mediana de la suma ponderada 0,2126 R + 0,7152 G + 0,0722 B en los PNG sRGB. El detalle mide la variación aparente a cuatro píxeles de distancia en los dos ejes. Incluye la iluminación y el ruido de Cycles. La luz de la toma desde el 12 explica parte de la diferencia con el 1 y el 4 en sombra. Las cifras no miden el albedo del pavimento real.

[Medidas por vista](Vistas.json) · [Intersecciones](Rayos.json) · [Reapertura](Reapertura.json) · [Ensayo del visor](Prueba_lector.json)

## Coordenadas y escalas

El marco es ETRS89 / UTM 30N, EPSG 25830. A las tres coordenadas locales en metros se les suma 437250, 4572050 y 900, respectivamente. La cota es la de la lámina gráfica, elevada 4 mm sobre el terreno de juego. El error máximo de volver de las intersecciones al encuadre original de 1440 × 810 es 0,0053 píxeles. Cycles redondea la salida al 65 % a 936 × 526. Las lecturas de imagen usan la escala horizontal y el centro de los PNG. Queda una fracción de píxel por el redondeo de altura.

| Prueba | Vértices | Triángulos | Planta | Despliegue en el mapa | Error máximo de UV |
|---|---:|---:|---:|---:|---:|
| [T02](Control_T02.json) | 761 | 1313 | 138,616 m² | 138,616 m² | 0,000068 px |
| [BA01](Control_BA01.json) | 2456 | 3930 | 368,500 m² | 364,659 m² | 0,001929 px |

En T02, el [mapa de la Cárcel](../../Referencias/Pavimentos/Texturas.json) cubre 24 × 12 m en una sola isla UV de 2048 × 1024. La coordenada V crece desde el borde inferior en Blender. Las medidas y la fecha de las evidencias están en el [estudio de pavimentos](../../Referencias/Pavimentos/LEEME.md). La cuadrícula cabe dentro de la textura sin repetición.

En BA01, el [eje suavizado](../../Calzada/Adoquin/Hiladas.json) tiene 82 estaciones. U mide el avance y V el desplazamiento a su derecha. Se divide cada longitud por el periodo de 2,16 m. El archivo de origen denomina d al desplazamiento hacia la izquierda, por lo que V incorpora un cambio de signo. La textura de 1024 × 1024 repite 16 hiladas y 10 piezas por hilada. El [recorte de base](../../Calzada/BA01.json) retiene el indicio anterior de asfalto en OSM. El despiece nuevo se ensaya a partir de las [mediciones en fotografías de 2015](../../Calzada/Adoquin/Estimacion.json) y del [perfil del vuelo de 2025](../../Calzada/Adoquin/Perfiles.json). El tipo de pavimento y sus medidas actuales requieren confirmación sobre el terreno.

La [comprobación inversa de la curva](../banda_calzada.py) reconstruye posiciones en planta desde las UV, con la normal entre estaciones. El error máximo en vértices es 0,00468 mm. La interpolación lineal de los triángulos da un máximo de 3,71 mm en sus centros y 2,36 mm en las intersecciones medidas. No hay inversiones. Los percentiles 1, 50 y 99 de la razón de áreas UV/planta, ponderados por área en planta, son 0,885, 0,997 y 1,049. Las hileras se abren al exterior y se comprimen en el interior.

**Estos errores describen el cálculo y la transferencia entre programas.** No determinan la precisión del deslinde, de la altura de los portales, del material ni de las juntas en la calle.

## Repetición

Desde Arte/Geometria, con Blender 4.3, Python, NumPy y Pillow. La prueba del visor requiere Playwright y Chromium. Los dos primeros comandos abren dos veces la escena anterior en memoria y conservan sus [firmas](Base.sha256). Para una repetición sobre el montaje actual también se puede pasar Estudio_Sepulveda.blend en ambos. En ese caso los controles generan los dos acabados sobre el entorno actualizado. Los nuevos PNG se guardan en la ruta indicada y quedan separados de los pares de referencia.

~~~sh
blender -b /ruta/al/estudio/base.blend -t 1 --python-exit-code 4 -P Calzadas/vistas.py -- --zona T02 --salida /tmp/ensayo_calle
blender -b /ruta/al/estudio/base.blend -t 1 --python-exit-code 4 -P Calzadas/vistas.py -- --zona BA01 --salida /tmp/ensayo_calle
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 4 -P miradas_calzada.py -P Calzadas/reapertura.py
python3 Calzadas/medidas.py
python3 Calzadas/comparar.py
python3 Calzadas/comparar.py --autonomo /tmp/Del_Trigo_a_la_Barbacana.html
python3 Calzadas/prueba_lector.py
~~~

Con el conjunto de control de Three.js que contiene prueba.json y las 18 vistas de las cuatro cámaras, se puede contrastar la luma en la misma máscara opaca de los dos motores.

~~~sh
python3 Calzadas/cruce_web.py /ruta/al/ensayo_web /tmp/Cruce_web.json
~~~

La prueba comprueba las posiciones, los ejes frontal y superior del cuaternión y el campo de visión. El detalle de pantalla se mide a 6 px en los JPEG de 1440 × 810 para aproximar el mismo ángulo de los 4 px en los PNG. En los seis pares de Three.js la dirección del cambio en la luma mediana coincide con la de Blender. La mediana de las diferencias absolutas entre la versión de detalle y la ligera de Three.js va de 1,79 a 5,00 niveles según la hora y la cámara. Difieren el cielo, el procesado, la resolución y la hora solar de ambos motores.
