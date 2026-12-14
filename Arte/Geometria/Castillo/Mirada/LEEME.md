# La espadaña desde la Plaza de España

[Abrir la comparación](Comparar.html) · [Frente de 2025](../../Capturas/Piloto_C100.png) · [Oblicua de 2016](../../Capturas/Piloto_C101.png) · [Segunda vista de 2018](../../Capturas/Piloto_C102.png) · [Atlas](../../Atlas.html)

La comparación entre G y E mantiene fijas la huella, la portada, la galería y el reloj de la Casa del Regidor. En el cuerpo superior hemos vuelto a trazar el arco, las molduras de las jambas, las dos campanas de boca hueca, sus yugos y apoyos, la cruz y el volumen del nido. El nido es estacional. Se desconoce la fecha de sus cambios de perfil. El herraje y la talla de la piedra son aproximaciones que requieren una inspección cercana.

**Cómo mirar las imágenes.** Elija un año, mueva el deslizador o active la vista doble. En 2025 puede contrastar la fotografía con la escena de Blender. El encuadre cambia ligeramente para situar el ojo a 1,65 m del firme. Las otras parejas comparan dos geometrías, siempre con la cámara fija entre A y B. A es el [antecedente G](Anterior/Castillo_G.blend). B es [la espadaña E](Corona/Reloj_E.blend), incorporada a la [escena 03](../../Estudio_Sepulveda.blend). Los recortes ampliados facilitan la inspección de la silueta y la lectura de la boca de ambas campanas. Las vistas de paso sirven para valorar su presencia a la distancia del jugador.

La versión de juego añade a E los [detalles leídos en el portal 1 y la esfera](../Portal1/LEEME.md), el [aparejo del muro y de los torreones](../Materiales/LEEME.md) y el [despiece de la puerta y del zócalo](../Carpinteria/LEEME.md). Las dos vistas de detalle en el Estudio, [C108](../../Capturas/Piloto_C108.png) y [C109](../../Capturas/Piloto_C109.png), permiten distinguir el número, el cartel del cordero asado y el nombre de la Plaza del Trigo.

## Posiciones y ópticas

Se mantienen las tres XY estimadas a partir de las fotos. En la escena 03 se midió la rasante bajo cada cámara y se situó la mirada 1,65 m por encima. Las coordenadas de la tabla son locales en metros. Para obtener ETRS89 UTM 30N sumar 437 250 a X, 4 572 050 a Y y 900 a Z. Los decimales permiten reproducir cada toma. La calibración de una fotografía, en especial su profundidad, sigue siendo incierta.

| Cámara de recorrido | Referencia | X | Y | Z del ojo | Subida respecto del ajuste de foto |
|---|---:|---:|---:|---:|---:|
| C100 | 2025 | 77,0086 | −17,5079 | 80,9800 | 1,12 cm |
| C101 | 2016 | 73,7267 | −25,8257 | 81,0445 | 56,81 cm |
| C102 | 2018 | 73,4536 | −19,6980 | 81,0170 | 44,29 cm |

[Ojos_actuales.json](Ojos_actuales.json) repite en los tres puntos la intersección vertical con la rasante y con el pavimento dibujado en la escena 03. Se compara con el [control topográfico anterior](Anterior/Terreno_G.json) y con las alturas del estudio de la espadaña. La modificación bajo el soportal del número 18 no cambia esos puntos. [Ojos.json](Ojos.json) conserva las cotas y la diferencia entre la superficie física y la lámina visual del pavimento. [Proyeccion.json](Proyeccion.json) distingue cuatro lecturas.

* **foto** usa la [calibración previa](../control_camaras.json), incluida la posición del centro óptico.
* **elevar** solo cambia Z al valor de la tabla.
* **ocular** también gira la mirada hasta recuperar el lugar que ocupaba el centro del reloj del modelo en el encuadre previo.
* **giro** utiliza las tres posiciones del jugador, ángulo vertical de 56°, formato 16:9 y sin descentrado. La dirección biseca la visual al pie de la puerta y la punta de la cruz G, idéntica entre las dos maquetas.

## Qué mejora y qué queda pendiente

Se marcaron la punta y el centro de la cruz, la clave del arco, la silueta izquierda y las dos bocas de campana. La tabla muestra la mediana de la distancia de proyección a esas seis marcas de foto, en píxeles sobre un ancho de 960. El reloj se controla por separado. El contorno de ramas queda fuera de esta métrica. Las fotografías sirvieron también para ajustar el modelo. Para una validación independiente faltan tomas con posición y altura medidas, o un levantamiento terrestre.

| Año | Foto con G | Foto con E | Máximo con E | Ojo a 1,65 m con G | Ojo a 1,65 m con E |
|---|---:|---:|---:|---:|---:|
| 2016 | 9,56 | 4,36 | 8,23 | 4,63 | 6,22 |
| 2018 | 10,26 | 4,46 | 6,39 | 5,52 | 3,72 |
| 2025 | 11,46 | 5,69 | 8,68 | 11,47 | 5,97 |

Con la óptica fotográfica se recupera el extremo de la cruz de 2025. En G su proyección caía 5,79 px por encima del borde superior. En E aparece a 8,83 px bajo el borde, frente a una lectura de 4 ± 3 px en la foto. La punta pasa de Z local 103,771 a 103,393 m. El [detalle por marca](Corona/Contraste.json) conserva también las discordancias. La boca inferior empeora en la foto de 2016 de 1,26 a 3,79 px y en la de 2018 de 1,18 a 2,54 px. Con la altura de juego también empeora el conjunto de 2016. La esfera sigue 19,55 px baja en la toma de 2025, frente a 2,08 y 1,86 px en las otras dos. El desacuerdo entre fotos aconseja volver a comprobar la perspectiva antes de mover el reloj.

**Nube de puntos.** Se trazó un rayo vertical descendente sobre cada eco por encima de Z local 98,60 m, dentro de un cuadrado de 4,20 m de lado orientado con la espadaña. Se comparó la primera superficie encontrada con la Z del retorno sin desplazar su XY. En [G](Vuelo.json) se encontraron diferencias menores de 15 cm en 2 de 35 ecos de 2025 y 0 de 8 de 2018. En [E](Corona/Vuelo.json) las cifras suben a 18 de 35 y 4 de 8. Para los ecos de 2025 sobre 101,50 m que interceptan el material del nido, la mediana firmada de malla menos eco es +0,629 m en G y +0,016 m en E. El conjunto cambia de 10 a 16 ecos según la huella proyectada de las ramas. Las pruebas adicionales con radios de 7,5, 15 y 30 cm son optimistas porque conservan el mejor desplazamiento de cada eco. No se usaron para la cifra anterior.

**Conservación del entorno.** Se compararon todos los triángulos orientados, con posición, normal, color y UV, fuera de la pequeña zona de remate. Se conservan 54 622. En el remate pasan de 2 110 a 5 254. La [prueba de contacto](Corona/Apoyo_Reloj_E.json) encuentra unión geométrica de 435 componentes. Queda por documentar cómo se fijan en realidad los herrajes y cómo cambia el nido.

**Transferencia a Blender.** La [prueba en la escena reabierta](Corona/Escena.json) proyecta las seis marcas de E y el reloj a 960 × 540. Reproduce el cálculo del GLB con error máximo de 0,000291 px. De los 21 rayos centrales, 20 encuentran el material esperado. El borde izquierdo de C102 da cielo justo en el centro y piedra en 6 de 25 rayos separados medio píxel alrededor del punto. Las imágenes de los dos lotes mantienen la misma focal y el mismo encuadre. Los archivos auxiliares de [A](Vistas/) y [B](Corona/Vistas/) usan las marcas de G como puntos fijos para verificar que la cámara se mantiene. El archivo Escena.json prueba los puntos propios de la malla E.

## Fuentes y licencia

Se consultaron las fotografías de [Benjamín Núñez González, 02/07/2016](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonzalez,_Sep%C3%BAlveda,_2016_02.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), [Jose Luis Cernadas Iglesias, 01/04/2018](https://commons.wikimedia.org/wiki/File:5810-Sepulveda_%28Segovia%29.jpg), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), y [Jl FilpoC, 18/02/2025](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Solo se distribuye la [miniatura de 2025](../../../Referencias/Fotografias/castillo.jpg), sin retoque. Las capturas interpretativas de estos encuadres se ofrecen bajo CC BY-SA 4.0. No se proyectaron las fotografías sobre el modelo.

Datos transformados de la Dirección General del Catastro, municipio 40227, sin carácter oficial. Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.

## Repetición

Desde Arte/Geometria y en una copia completa, usar Blender 4.3.2, Python con NumPy y SciPy, laspy y lazrs, Playwright y Chromium. Indicar las variables LIDAR_2018 y LIDAR_2025 descritas en [Fernán González 12](../../Techos/Fernan12/LEEME.md). Conservar los archivos de G en Anterior. Se pueden repetir sus mediciones directamente en el Estudio entregado porque se toma la rasante sin alterar la geometría.

```sh
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 4 -P Castillo/Mirada/ojos.py
python3 Castillo/Mirada/proyeccion.py
export REVISION_RELOJ=E
blender -b --factory-startup -t 1 --python-exit-code 4 -P Castillo/Mirada/cima.py
blender -b Castillo/Mirada/Corona/Reloj_E.blend -t 1 --python-exit-code 4 -P Castillo/Mirada/apoyo.py
python3 Castillo/Mirada/contraste.py
python3 Castillo/Mirada/vuelo.py
python3 Castillo/Mirada/vuelo.py --corona
for prueba in perfil control_uv secciones
do
    python3 Castillo/"$prueba".py Castillo/Mirada/Corona/Reloj_E.glb
done
blender -b --factory-startup -t 1 --python-exit-code 4 -P modelo_castillo.py
```

El último programa comprueba la variante y la instala. La opción `-- --rehacer-remate` también vuelve a generar las piezas y repite su prueba de contacto. Rehacer el [montaje completo](../../../../Docs/Geometria.md) si se ha cambiado la malla. Para regenerar los encuadres sobre el Estudio reabierto, ejecutar lo siguiente.

```sh
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 4 -P Castillo/Mirada/ver.py
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 4 -P Castillo/Mirada/variante.py
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 4 -P Castillo/Mirada/escena.py
python3 Portales/Revision/cotejos.py
python3 Portales/Revision/comprobar_lectores.py
python3 Portales/Revision/portable.py 2025 Plaza.html
```

La última orden crea una copia HTML autónoma con imágenes incluidas para compartir. Se puede cambiar 2025 por 2016, 2018 o `corral`. El [control de lectores](../../Portales/Revision/Lectores.json) cubre el escritorio y el móvil, la cortinilla y la vista doble, sin accesos a red.
