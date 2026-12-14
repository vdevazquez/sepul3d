# Suelo y observaciones del casco

**Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es** · IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. MDT05 del IGN, CC BY 4.0. Huellas de la Dirección General del Catastro. Ejes de © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. [Procedencia, uso y créditos](../../Docs/Fuentes.md).

El [visor de observaciones](Nube2025.html) permite mirar el vuelo del 13 de septiembre de 2025 desde dentro de la plaza o desde el aire. Sus 513.690 puntos son un recorte de 302 × 255 m. Incluye vegetación y edificios. Usa centímetros enteros para las coordenadas y 8 bits para cada canal de color. La clase automática de un punto puede ser errónea. El visor funciona sin acceder a internet.

## Del vuelo al juego

El origen convencional es E 437250 m, N 4572050 m y cota 900 m. Sistema horizontal ETRS89 / UTM 30N, EPSG 25830. La cota es ortométrica. Las columnas del fichero de suelo avanzan hacia el este y las filas hacia el sur. La esquina superior izquierda está en −152,50 y +152,50 m locales. Cada paso añade medio metro.

1. [Recortar](recortar.py) conserva una banda extra de apoyo y descarta puntos marcados para exclusión y ruido de clase 7. El cálculo usa 243.520 retornos de suelo clasificados como 2.
2. [Superficie](superficie.py) ajusta planos locales con catorce vecinos, ponderación por distancia, referencia a la mediana y tres iteraciones de ajuste robusto. Al perder apoyo aumenta el peso del MDT05. También hay una transición de nueve metros al borde del cuadrado. Las esquinas de cada celda forman dos triángulos. [suelo2025.json](suelo2025.json) contiene 611 × 611 alturas locales en metros. Su equivalente binario guarda centímetros con signo de 16 bits en orden de byte pequeño. [distancia.bin](distancia.bin) guarda la distancia al punto más cercano en decímetros de 8 bits saturados.
3. El paso [bajo el Azogue](control_azogue.json) interpola 6,57 m entre ambas bocas. La sección de paso de ensayo tiene 2,10 m de anchura y está desplazada 1,13 m hacia el sur respecto al eje. La extensión de la interpolación afecta a treinta nodos. La [cárcel](control_carcel.json) precisa una transición distinta en 324 nodos. Ninguna de las dos correcciones de borde varía las celdas que contienen alguno de los 215.961 retornos comprobados. Hay además una corrección de un nodo sin apoyo dentro de la parte 0585. La bóveda oculta el suelo al vuelo. Sigue haciendo falta medirlo.
4. Se sustituyen celdas completas en [Barbacana](Borde.json), [0584](Pie0584.json), [0530](../Subida/Pie0530B.json), [desembarco](../Subida/Desembarco.json), [terraza de Barbacana 2](../Precision/Terraza/Pie0817.json) y [pie del pretil](../Subida/PiePretil.json). Se añade el [apoyo del Ayuntamiento](../Trigo/Firme/Pie0551.json), el [perfil de la parte superior de la Subida](../Subida/Planeamiento/Perfil_2.json), la [esquina del Azogue](../Precision/PieAzogue/Pie0583.json), la [jamba](../Precision/Paso591/Pie0591.json), la [calle de Los Fueros](../Precision/Fueros/PieFueros.json) y dos paños del [acceso de levante](../Subida/Frentes/Bordes/Pavimento/AccesoEste/LEEME.md). En el quinto hito los [trece ajustes](../../PrototipoWeb/borde.js) emplean 3.946 vértices y 6.852 triángulos en 2.073 celdas, con 518,25 m² en planta. Los perímetros cosen con la malla regular. La representación visual y la marcha consultan esas caras. Se conserva el resto de la cuadrícula.
5. [Solapes](solapes.py) corta caras visuales en los recintos cerrados de [0566](bajo0566.json) y [0585](bajo0585.json). Evita que una cubierta clasificada como suelo sobresalga. Se conservan las alturas, las paredes y la colisión del exterior.

## Qué miden las cifras

Se retiró aproximadamente un 10 % al azar del suelo antes de repetir el ajuste, con semilla 2025. En el sector interior de control quedaron 18.021 muestras de reserva. Su diferencia vertical absoluta tiene mediana de 1,74 cm, percentil 95 de 7,65 cm y máximo de **4,1964 m**. El máximo muestra el riesgo de confundir niveles incluso si la mediana es buena. Esta validación interna comparte el vuelo de origen y evalúa la superficie regular previa a los recortes. La precisión absoluta frente a topografía independiente sigue sin medir.

| Perfil de origen | Cotas 2025 estimadas, m | Máxima diferencia absoluta con MDT05, m | Mayor distancia al suelo observado, m | Muestras de reserva a menos de 1,40 m del eje |
|---|---:|---:|---:|---:|
| [Trigo](Trigo.csv) | 977,505 → 977,604 | 0,604 | 0,457 | 49 |
| [España](España.csv) | 977,604 → 979,018 | 0,703 | 0,454 | 37 |
| [Barbacana](Barbacana.csv) | 979,018 → 975,901 | 2,271 | 0,376 | 124 |
| [Azogue](Azogue.csv) | 975,901 → 979,719 | 1,242 | 3,082 | 37 |
| [Subida El Salvador](Subida.csv) | 986,631 → 1007,516 | 1,003 | 0,846 | 120 |

Los cortes siguen los ejes de referencia. El acceso de juego usa una maniobra entre las dos jambas. Las alturas intermedias de la Subida permiten identificar cambios de pendiente. Los cantos, las franjas de paso y los rellanos precisan [comprobación a pie](../Subida/LEEME.md). Véanse las [estadísticas completas](estadistica.json), el [contraste de superficies](../Precision/LEEME.md) y el [estudio de juntas de los firmes](../../Pruebas/firme.mjs).

## Cómo regenerar el recorte

Con los recursos restaurados, la compilación del juego utiliza los ficheros ya calculados. Para repetir el cálculo desde los LAZ se necesitan Python con NumPy, SciPy, laspy, lazrs y Shapely 2.2, además de las dependencias de Node de `PrototipoWeb`. Las dos teselas figuran en [Teselas_2025.json](../Precision/Teselas_2025.json) con URL, tamaño y SHA-256. El orden de lectura sí afecta a la selección aleatoria. Se usa primero 437-4572 y después 437-4573.

En una copia de trabajo, desde la raíz del proyecto y sustituyendo las dos rutas por los archivos del catálogo, ejecutar lo siguiente.

```bash
python Arte/Nube/recortar.py /datos/437-4572.laz /datos/437-4573.laz /tmp/nube.npz
python Arte/Nube/superficie.py /tmp/nube.npz
python Arte/Nube/pie0584.py /tmp/nube.npz --guardar
python Arte/Nube/borde.py
python Arte/Nube/solapes.py
python Arte/Nube/puntos.py /tmp/nube.npz
node Arte/Nube/visor.mjs
node Pruebas/firme.mjs
```

La banda de Barbacana necesita también las secciones y observaciones incluidas en [Precisión](../Precision/Barbacana/LEEME.md). El proceso actualiza los derivados en esta carpeta. No escribe en el archivo de la maqueta. Los demás recortes disponen de sus instrucciones y observaciones por separado.
