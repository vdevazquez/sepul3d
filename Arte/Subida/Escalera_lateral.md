# Escalera lateral de El Salvador y calle inferior

**Diagnóstico a 14 de diciembre de 2026.** La [vía 292739246](https://www.openstreetmap.org/way/292739246) parte del extremo occidental del paso peatonal 222653974 junto a la iglesia. El [registro de la red](../Calles/Atributos_OSM.json) recoge la versión 1 del 14 de julio de 2014 con la etiqueta de escalera y sin recuento. Es una vía diferente de la [Subida El Salvador](https://www.openstreetmap.org/way/292662915) y del [enlace de la plaza del Trigo](https://www.openstreetmap.org/way/292662910).

[Ver el plano y el perfil](Capturas/Escalera_lateral.png) · [Láminas completas](Control_Pretil.pdf) · [Llevar la ficha A4 para comprobar el giro](Lateral_campo.pdf) · [Coordenadas y rumbos](Lateral_referencias.json)

## Qué sucede en el juego

Para comprobar el [pretil del pórtico](Pretil.md), se probó en el motor el tramo de la vía lateral entre los nodos K, L y M en ambos sentidos, con cámara normal y suave. Es una prueba técnica que no se ha incorporado al menú. Al bajar, **las dos marchas se detienen en X −86,63873 e Y 37,85884**, a 10,447 m de K y 2,028 m antes del giro M. Se reprodujo el mismo resultado con la superficie de partida y con el pretil y su suelo activados. El saliente de la pilastra de 0396 también quedó controlado. Las dos detenciones persisten. Las pruebas en sentido inverso terminaron. El éxito en ese sentido no demuestra que la transición sea físicamente correcta.

En los 15 cm de planta que siguen a la detención, la interpolación de la cuadrícula cambia de 1008,380 a 1007,768 m de cota. Una caída de **61,22 cm** en esa distancia es un resultado numérico que hay que verificar. La observación de suelo del nivel alto más próxima está a 97,16 cm en planta, la del nivel bajo a 1,21 m. El retorno más cercano de las bandas de estudio se sitúa a 36,20 cm, es de clase 3 y queda a una altura intermedia. [El perfil](medicion_lateral.json) conserva las muestras a intervalos horizontales de 3 cm.

## Lo que distingue el vuelo

El [recorte de 2025](observaciones_lateral.json) conserva los retornos completos disponibles de los pulsos seleccionados en el entorno. X e Y son metros desde E 437250 y N 4572050 en ETRS89 / UTM 30N. La cota es Z más 900 m. El eje S empleado para estudiar las bandas corresponde a la linde sur de la parcela del templo y se define en [la documentación del pretil](Pretil.md).

| Banda de estudio | Retornos | Clase del vuelo | Alcance |
|---|---:|---|---|
| Paso superior | 40 | 2 | Suelo al sur del pretil del pórtico. |
| Banda alta | 18 | 3 y 4 | Serie lineal de impactos con pendiente suave. |
| Banda intermedia | 10 | 2, 3 y 4 | Serie corta en torno al giro. |
| Calle inferior | 164 | 2 | Dos franjas conectadas con apoyo de suelo, excluidas las huellas de edificio. |

Hay **14 pulsos** que tocan una de las dos bandas intermedias de estudio y después el nivel bajo. En uno de ellos, los tres impactos tienen cotas de 1008,839, 1007,941 y 1005,981 m. Entre el primero y el último hay 2,858 m de desnivel y solo 76,53 cm de separación en planta. El rayo incide oblicuamente. La presencia de varias alturas próximas requiere comprobar en sitio si hay un cierre, un vuelo, vegetación o un cambio en el trazado de la escalera. Los datos no determinan por sí solos el material, la arista ni el número de peldaños.

La ortofoto PNOA MA de 2023 y la expedita del vuelo LiDAR de 2025 se consultaron en la ventana E 437150–437180, N 4572072–4572096, a 0,25 m por píxel. Las sombras y las oclusiones impiden seguir las tabicas. Las vistas institucionales de exteriores de Victoriano de la Serna y Subida Salvador del 13/04/2015 muestran algunos accesos, sin cubrir el giro en su conjunto. Se descartó la vista de la fachada norte del templo para este problema.

## Aislamiento del terreno bajo

[Calle_inferior_estudio.json](Calle_inferior_estudio.json) es una triangulación de diagnóstico con el indicador activo deshabilitado. Se han utilizado los 164 puntos de suelo del nivel bajo como vértices. La construcción descarta triángulos con alguna arista horizontal mayor de 1,10 m, pendiente resultante superior a 0,95 o superficie horizontal de 0,002 m² o menos. La malla restante tiene una componente, 274 triángulos y **23,63 m²**. No se rellena el espacio entre las bandas ni se prolonga la calle más allá de los apoyos.

La superficie aislada queda a 1,20 m de la detención y a 29,67 cm del giro M. La línea cartográfica desde la abscisa 8,50 m de K hasta M queda fuera. Sobre el último segmento en dirección suroeste, hay cobertura a partir de 36 cm del giro y hasta 8,87 m, muestreando a un centímetro. El radio del personaje limita aún más el espacio comprobable.

Al quitar un apoyo cada vez, 123 de los 164 conservan cobertura de triángulos admisibles. En esos 123 puntos, la mediana y el percentil 95 del error absoluto son de 1,71 y 4,72 cm, con un máximo de 6,50 cm. La malla de juego en las mismas 123 posiciones tiene un percentil 95 de 4,37 cm con todos los puntos disponibles. Esta segunda cifra incluye los datos que la primera prueba retira. No hay evidencia de que reemplazar la superficie en esta zona mejore la precisión.

## Prueba de marcha por el nivel bajo

La [prueba del motor](prueba_lateral.json) emplea 60 Hz, arquitectura y arbolado activos y coches desactivados. Mide los siguientes movimientos en la rasante del prototipo y después calcula qué parte de cada recorrido queda respaldada por la triangulación independiente.

* Cuatro trayectos guiados entre las distancias 0,84 y 7,25 m desde M hacia el suroeste. Se prueban las dos cámaras y ambos sentidos.
* Cuatro trayectos manuales en la misma línea y dieciséis desplazados 10 y 20 cm a izquierda y derecha entre las distancias 0,92 y 4,10 m. Se prueba la marcha y la petición de carrera, respetando los límites de velocidad de las escaleras.
* Ocho recorridos manuales de comprobación en secciones paralelas a la linde, con E 3,70 y 3,85 m, entre S 19 y 25,31 m. Estas secciones no se agregan a la red.

Los **32 recorridos** terminaron. Se verificaron 6739 posiciones sin contactos de cuerpo o cámara y sin acercamientos al suelo por debajo del margen. El salto vertical entre pasos no superó 2,08 cm y el de cámara alcanzó 7,29 cm. El coste medio de simulación y registro fue 0,288 ms por paso en esta ejecución de Node. La prueba no mide el dibujo de la escena.

Todas las posiciones están dentro de la malla de referencia, con una distancia mínima al borde de 27,618 cm para un radio del avatar de 27,5 cm. Al limitar la arista máxima de los triángulos a 90 cm o ampliarla a 1,30 m se conserva la cobertura. La diferencia de altura entre el juego y la triangulación es de 1,17 cm de mediana y 2,63 cm de percentil 95. Es una comprobación en planta y en altura al nivel de los pies. Faltan el gálibo, las orillas, los apoyos de cada tabica y el enlace con el nivel superior.

## Qué medir desde la vía pública

La [ficha rellenable](Lateral_campo.pdf) reúne un croquis 1:150 impreso en A4 al 100 %, cuatro referencias de mapa, rumbos geodésicos y 26 campos para notas y medidas. K, L y M son los tres primeros vértices de la vía cartográfica recibida. R se toma a 7,25 m de M en el último tramo de la polilínea, hacia el suroeste. El GPS del teléfono solo orienta. Las referencias sirven para reconocer el lugar y repetir encuadres.

| Punto | Latitud WGS84 | Longitud WGS84 | Rumbo verdadero | Mirada |
|---|---:|---:|---:|---|
| K | 41,2978391 | −3,7506484 | 123,70° | Desde el cruce alto hacia L. |
| L | 41,2978157 | −3,7506020 | 110,87° | Desde el primer giro hacia M. |
| M | 41,2977907 | −3,7505150 | 290,87° | Hacia L solo si se reconoce acceso público. |
| R | 41,2977359 | −3,7505621 | 33,00° | Desde el nivel bajo hacia el giro M. |

Lo primero es identificar el último punto visible desde cada nivel y comprobar la continuidad sin invadir accesos particulares. Las fotos deberían mostrar ambas orillas y cubrir tanto los primeros como los últimos cantos, con tomas solapadas en ambos sentidos. La hoja recoge nombres de archivo. No carga ninguna imagen ni envía datos. La [comprobación de los 26 campos](prueba_ficha_lateral.json) utiliza datos sintéticos. Falta probar el visor del teléfono y realizar el levantamiento real.

## Reproducción y fuentes

Estos comandos se ejecutan desde Arte/Subida. Para partir de los datos originales se puede sustituir la primera línea por `python medir_lateral.py PNOA_2025_437_4573.laz`. El diagnóstico toma las posiciones de [la prueba del pretil](prueba_pretil.json) y las cruza con los recortes de nube. Python requiere NumPy, Shapely 2.1 o posterior y SciPy. Para los PDF se necesitan pyproj, ReportLab, las familias tipográficas DejaVu Sans y Serif y pdftoppm. La prueba de formularios utiliza PyMuPDF y pypdf.

```sh
python medir_lateral.py --local
python prueba_lateral.py
python lamina_pretil.py
python ficha_lateral.py
python prueba_ficha_lateral.py
```

Obra derivada de LiDAR-PNOA-cob3 2022–2025 y ortoimágenes PNOA MA 2023 y expedita LiDAR 2025, IGN, CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, 40227, edición INSPIRE del 21 de agosto de 2026. Producto derivado sin carácter oficial. Ejes © colaboradores de OpenStreetMap, ODbL 1.0. [Fuentes y condiciones de uso](LEEME.md#fuentes-derechos-y-fechas).
