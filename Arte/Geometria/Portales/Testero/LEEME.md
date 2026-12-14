# Trigo 2 visto desde Los Fueros

[EV114, posición en la curva](Vistas/EV114_A.png) · [EV098, cerca de la esquina](Vistas/EV098_A.png) · [Ensayo descartado en EV114](Vistas/EV114_B.png) · [Detalle de la hipótesis B](Vistas/EV098_B.png)

Al llegar a la plaza se ven dos superficies distintas, la testera de la vivienda 0549 sobre el último tramo del pretil y el lateral del cuerpo 0548 hacia el valle. La primera tiene un plano cálido sin huecos atribuidos. La segunda mantiene el volumen de [Casco 2025](../../Techos/control.csv). Ninguna de las dos se ha comprobado a pie de calle.

## Qué explican las medidas

El [registro](Medidas.json) expresa distancias locales en metros, UTM 30 N, Este menos 437 250, Norte menos 4 572 050 y altura menos 900. En cada arista, U avanza del sur hacia el norte y V aumenta hacia el exterior del edificio. Los retornos se recortan de los dos LAZ a ambos lados de la línea N 4 572 000. Los 1 874 ecos del recorte corresponden a una sola pasada, la 7531 del 13/09/2025.

| Contraste | Resultado | Decisión |
|---|---|---|
| F0549-00-001, tramo de 5,307 m | 21 ecos de clase 6, entre Z 79,083 y 83,391. El plano aproximado V = −0,545 + 0,126 U deja residuo absoluto mediano 4,84 cm y P95 10,41 cm. Color RGB mediano 190, 180, 157 en las muestras. | Se conserva el paño en la posición DGC. El color del vuelo se usa solo como indicio. Faltan referencias fiables de ventanas, redes y arranques. |
| F0548-00-000, tramo de 2,308 m | En la parte, 67 retornos en la banda de forjado con Z mediana 81,519 m. La cubierta ajustada del Casco tiene mediana 81,518 m, unos 4,6 m por encima de la extrusión inicial. | El ajuste vigente recoge el nivel superior del forjado. La referencia original permanece sin cambios. |
| Remate occidental del 0548 | 12 ecos desde Z 82,368 hasta 82,508 m. La mediana 82,429 m queda 0,91 m por encima del forjado. Diez pulsos dobles, varios con segunda reflexión en torno a Z 81,53. | La banda alta es medible. Se desconoce si la completan piezas macizas, una barandilla u otro elemento. Se mantiene fuera de la escena activa. |

El ajuste del 0549 usa la mediana de pendientes por pares, estimador de Theil y Sen. Retener solo los primeros ecos del pulso produce un origen de −0,543 m y pendiente 0,129. Al incluir la banda baja cambia a −0,571 y 0,150. Al limitar el ajuste a la mitad norte cambia a −0,351 y 0,054. La posición más septentrional entre los 21 retornos está a 4,037 m sobre un recorrido de 5,307 m. El tramo restante no queda acotado por la muestra. Aplicar la primera recta como sustitución dejaría 50,5 cm entre ella y el extremo del [pretil de Los Fueros](../../../Precision/Fueros/Perfil.json). No se desplaza la pared ni se abre un hueco.

En la cámara EV114, al volver por el enlace a 16 m del arranque, la testera 0549 y la cara 0548 ocupan respectivamente 2,142 % y 0,351 % del cuadro. En EV098 ocupan 10,156 % y 1,684 %. Son muestras de tramos proyectados a 320 × 180. Los renders usan la misma pose a 960 × 540 sin actores. La comparación [A](Encuadres_A.json) y [B](Encuadres_B.json) difiere en la banda alta del anexo.

[Terraza_T2.blend](Terraza_T2.blend) dibuja una hipótesis mínima con dos apoyos esquemáticos y un travesaño. Se respetó la alineación de Catastro para cotejar el perfil. Las secciones elegidas no son medidas físicas. Se descartó integrar la muestra porque la naturaleza del cierre es desconocida. Se conserva como material de control, sin colisión ni uso en el juego.

## Fuentes y vigencia

- Edificios y Direcciones DGC 40227, partes 0548, 0549 y 0550 del mismo inmueble. Las fotos exteriores del 13/04/2015 y la ficha del catálogo del [Plan Especial de 2016](https://servicios.jcyl.es/PlanPublica/ldoc_files.do?cDocId=292892), p. 242, permiten contrastar el alzado de Trigo 2 en la plaza. El lateral que da al pretil queda fuera. Consultas para identificar hechos, sin calcos ni redistribución.
- [Vista del valle de Michael Jean](https://commons.wikimedia.org/wiki/File:Sep%C3%BAlveda,_Segovia.jpg), CC BY-SA 3.0, publicada el 06/09/2013, toma sin datar. La [pose de contraste](../../../Referencias/Entrada/V21.json) lleva la parte 0548 al área de una terraza vista desde el sur. Se distingue un límite y una estructura sobre el plano. La toma oblicua no permite precisar el remate occidental y la estructura alta no dispone de soporte suficiente en el vuelo de 2025. La posición de cámara de Commons no se ha usado.
- Se descartó la [perspectiva publicada por El Español el 20/07/2026](https://www.elespanol.com/viajes/escapadas/20260720/pueblo-medieval-perfecto-visitar-pie-conjunto-historico-artistico-santuario-buitres-leonados/1003744279661_0.html) en este costado. No se logró encajar conjuntamente las cubiertas de la izquierda y los cuerpos del flanco derecho con una misma óptica. La fecha de publicación no prueba la fecha de la toma. Consulta privada, sin incorporar la fotografía.
- Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es, IGN. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Ejes de referencia © colaboradores de OpenStreetMap, ODbL. [Fuentes y licencias del proyecto](../../../../Docs/Fuentes.md).

## Repetición

Desde Arte/Geometria, instalar por separado laspy con lazrs, NumPy, SciPy y Shapely. La carpeta de los LAZ contiene PNOA_2025_437_4572.laz y PNOA_2025_437_4573.laz. Usar una ruta temporal para el recorte.

~~~sh
python3 Portales/Testero/extraer.py RUTA_LAZ RECORTE.npz
python3 Portales/Testero/contraste.py RECORTE.npz
blender -b -t 2 --python-exit-code 1 -P Portales/Testero/remate.py
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 1 -P Portales/Testero/camaras.py
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 1 -P Portales/Testero/camaras.py -- "$PWD/Portales/Testero/Terraza_T2.blend" B
~~~
