# Las puertas del pórtico de El Salvador

El 14 de diciembre de 2026 se contrastaron las posiciones del modelo con fotos públicas de 2009 a 2017, la cobertura aérea de septiembre de 2025 y la planta BU de Catastro. Las capturas sirven para probar el encaje. El paso interior sigue cerrado. La geometría de este estudio es desmontable y queda fuera del catálogo de juego.

## Resultado y alcance

| Elemento | Lectura | Límite |
|---|---|---|
| Puerta oeste | El centro coincide con los siete ecos de una pequeña plataforma al desplazarlo **0,93 m hacia el sur** en la dirección de la fachada. Ancho óptico 1,76 m. | Sin los anclajes exteriores de suelo, la cota calculada se desplaza unos 18 cm. |
| Losa oeste | La separación de los bordes de piedra da unos 3 cm de canto aparente en el centro si ambos proyectan sobre la misma vertical. | Se resuelve una sombra muy fina. La profundidad, el labio completo y los extremos siguen sin medirse. |
| Escalera este | Se distinguen seis frentes consecutivos. Los dos superiores son más estrechos que los inferiores. El encuentro superior podría ser el propio umbral. El desnivel conjunto se sitúa alrededor de 1 m. | Se ensayan los seis frentes visibles. Los planos posteriores, los retornos laterales y la conexión con la galería son hipótesis. |
| Centro de la entrada este | La identificación del canto alto queda entre 0,26 y 0,58 m hacia el norte respecto al modelo original. | Perspectivas muy próximas, con incertidumbre importante en profundidad. La altura de la reja del juego y el zócalo plano no encajan con el borde recuperado. |

Los frentes de esta entrada miran a la explanada. Son distintos de los peldaños rectos anchos que llegan a la explanada junto a la tapia y del tramo empedrado que gira bajo el ábside. La toma de [Pelayo2, 2002](https://commons.wikimedia.org/wiki/File:SepIglSalvador_21.8.2002.jpg) separa ambas escaleras y permite reconocer la rejilla central del tramo curvo. Un vehículo oculta el contacto de la reja con la plataforma. La foto [de 2009](https://commons.wikimedia.org/wiki/File:IglesiaElSalvadorNoreste-rectangular.jpg) fue corregida en perspectiva. Carece de focal original fiable y sirve para reconocer la aproximación a pie de poniente.

## Marco y cámaras

Coordenadas EPSG 25830 en metros. El Este es 437250 + X y el Norte es 4572050 + Y. La cota absoluta resulta de sumar 900 a Z. La s de cada puerta parte del **centro del modelo inicial**. Crece al sur para poniente y al norte para levante. La e de cada una mide profundidad hacia el exterior desde la arista de la parte BU 0396. Esta referencia es distinta de la progresiva de la calle y de la línea de parcela empleada en el estudio de contención.

[Portales.json](../Portales.json) contiene los orígenes, ejes y cotas iniciales de las dos rejas de 0396. En el GLB ambas arrancan en Z 110,265. El terreno de la malla regular sobre su eje está en 111,500 y 108,921 respectivamente. Las diferencias son discrepancias entre modelos. Deducir un número de peldaños de esas diferencias daría una falsa precisión.

La ficha [Fuentes.csv](Fuentes.csv) identifica las fotos, sus autores, fechas, licencias y huellas. La [lista de créditos](LICENCIAS.md) distingue la consulta visual de la medición. El ajuste se hace sobre observaciones anotadas a escala de 960 px de ancho y sobre perfiles de contraste de los originales de mayor tamaño. Las señales se calculan localmente sin transmitir los datos ni emplear fotos privadas. La base de 2009 y las fotografías de turismo y planeamiento quedan fuera del ajuste.

[Ajustes.json](Ajustes.json) contiene 14 variantes por lado. Las orientaciones se estiman con mínimos cuadrados robustos, un término radial, aleros y esquinas aproximados, direcciones de aristas y puntos correspondientes. Se publican las posiciones iniciales y las ajustadas. Los puntos sobre fachadas y cubiertas son identificaciones manuales con pesos explícitos en [referencias.py](referencias.py), apoyadas en la planta catastral y el [control de alturas](../../../../../Referencias/LiDAR.csv). Ninguna coordenada de jamba o peldaño interviene como cota conocida. La lente común de las cuatro fotografías EX1 de Rowanwindwhistler da 658,78 px en el ancho normalizado. Su EXIF indica 5,2 mm y 24 mm equivalentes.

| Foto | Mediana del error de reproyección | Percentil 90 | Máximo |
|---|---:|---:|---:|
| 17 · oeste diagonal, 2012 | 1,38 px | 2,45 px | 3,17 px |
| 19 · oeste frontal, 2012 | 1,36 px | 2,30 px | 3,35 px |
| 25 · este, 2012 | 1,37 px | 3,01 px | 5,28 px |
| 28 · este desde cota baja, 2012 | 1,62 px | 7,43 px | 16,48 px |
| 4 · este con la base oculta, 2010 | 1,40 px | 4,05 px | 4,64 px |
| 41 · este con la base recortada, 2017 | 1,84 px | 5,55 px | 12,55 px |

Estos errores corresponden a los puntos utilizados en la orientación. Los bordes de la entrada de 2017 se reservaron para un control diferente. Proyectar en esa imagen las aristas recuperadas desde 2012 deja un desplazamiento vertical mediano de −8,3 px y una deriva de aproximadamente 5,6 px del primer al sexto borde. Esta diferencia limita el uso métrico del conjunto. Los máximos de 12 a 16 px y la baja separación angular de las cámaras orientales aconsejan verificar el pie y el fondo con una toma lateral.

## Poniente

Las fotos 17 y 19 están separadas un minuto. Los rayos de la pareja a las jambas inferiores forman ángulos de 57 a 61 grados. Se ajustan 16 contactos de suelo a ambos lados a partir de un perfil de 65 retornos de clase 2 exteriores a la puerta. Se mantienen fuera del ajuste los siete ecos retrasados de [Portales.json](../Portales.json). Todos caen entre las dos jambas reconstruidas. Su mediana de altura es 111,478 m locales y su rango es 111,439 a 111,484. La pequeña banda contiene cinco pulsos simples y dos retornos posteriores de pulsos múltiples.

La sensibilidad incluye retirar la torre, la galería, la esquina, el suelo exterior y los puntos homólogos, variar la profundidad del muro, desplazar el centro de imagen y variar la focal nominal un 3 %. El centro se mantiene a 0,851–0,954 m al sur del vano del GLB. El ancho resulta 1,753–1,806 m. El borde bajo visible de la piedra fluctúa mucho más en cota, de 111,222 a 111,447. La elevación de la reja de estudio toma como apoyo los siete ecos, con profundidad provisional. Su anchura y su posición lateral se basan en las jambas. El ángulo amplio permite localizar bien las jambas. Para el canto, la intersección libre de dos líneas resulta mal condicionada. Mantener una misma vertical de frente da 3,08–3,20 cm. Se trata de una prueba de escala. No se declara un peldaño oeste.

## Levante

[Lectura.json](Lectura.json) conserva las rectas de máxima variación de brillo, el intervalo de columnas, número de perfiles y residuo mediano. La banda 0 indica el límite con el piso. Las bandas 1 a 6 son frentes consecutivos. La 7 sigue una segunda señal oscura en el contacto superior, excluida del recuento. Las fotos 25 y 28 sí ven el pie. El atril tapa la parte izquierda de 28. La toma de 2017, con otra cámara, corta el piso y permite contrastar los seis bordes.

Se reconstruye cada borde de forma independiente intersectando los planos definidos por sus líneas de imagen. La sección de lectura está en s = 0,50. Las variantes ensayan una focal común y focales independientes, ±3 % de la equivalente nominal, centro de imagen desplazado, retirada de correspondencias, cámaras y controles concretos. El desnivel observado varía entre 0,966 y 1,106 m. La distancia entre el primer y sexto canto alcanza 1,509–1,839 m. Al invertir las fotos sin el suelo, la profundidad de la sexta arista cambia más de un metro entre las variantes.

El [contraste independiente](Contraste.json) estudia si las bandas observadas podrían corresponder a retornos reales del vuelo. La hipótesis contempla una traslación del conjunto en profundidad y otra en altura. Las posiciones relativas de los seis frentes permanecen libres de regularización.

| Testigos | Proximidad a la fachada | Altura local | Condición |
|---|---|---|---|
| A | 2,403–2,640 m | 108,797–108,832 m | 4 ecos de clase 2 previos a los frentes |
| B | 1,878–1,962 m | 109,097–109,110 m | 2 de clase 3, uno simple y otro segundo retorno |
| C | 1,631–1,714 m | 109,301–109,314 m | 2 de clase 3 de pulso simple |

En cada una de las 14 variantes se prueban las 15 parejas ordenadas de frentes. Solo la asignación 2–3 satisface simultáneamente una tolerancia de 5 cm de profundidad y 5 cm de cota en todas las variantes. Si se elimina la holgura en profundidad, quedan 9 de 14. A 10 cm aparecen también las hipótesis 1–2 y 1–3. La tolerancia sirve para medir sensibilidad. La clasificación 3 indica vegetación baja y el material no está demostrado por el vuelo.

Para 2–3, al centrar el intervalo admisible de traslación y minimizar el máximo residuo absoluto en Z, la cota de los testigos difiere como máximo 2,67–4,30 cm. El primer canto queda a e = 2,355–2,408 y el sexto a 0,564–0,846 m. Las posiciones son condicionales. Un eco adicional de clase 2 queda entre 6,2 y 7,8 cm por debajo de la superficie predicha y la banda C rebasa el extremo sur aparente del tercer frente en una mediana de 7,1 cm. Otros dos retornos múltiples quedan cerca del lateral. Estos casos se señalan en el estudio y se excluyen de las conclusiones sobre el ancho.

En campo conviene medir la normal a la fachada desde las dos jambas hasta el pie, tomar una vista estrictamente transversal de las piedras de la parte sur y registrar la altura del umbral desde la explanada. Una toma perpendicular de poniente con una escala junto al canto resolvería la diferencia entre una junta visible y un labio que sobresale.

## Repetición del cálculo

Con Python 3, NumPy, SciPy, Pillow y Shapely se pueden repetir los ajustes partiendo de las observaciones numéricas incluidas. Para renovar las lecturas de brillo se necesitan los originales de las tomas 25, 28 y 41 con los nombres indicados en el bloque siguiente. Para recalcular las cotas hace falta el recorte del vuelo preparado como se explica en el [estudio del pavimento](../LEEME.md). Se recomienda una copia de trabajo.

```bash
export OPENBLAS_NUM_THREADS=1
python -B senales.py /ruta/originales --guardar
python -B geometria.py /ruta/nube.npy --guardar
python -B comparar.py Ajustes.json
python -B testigos.py /ruta/nube.npy --guardar
```

El primer argumento de `senales.py` es una carpeta con `25_url.jpg`, `28_url.jpg` y `41_url.jpg`. Si se usan [Lectura.json](Lectura.json) y [Superficies.json](Superficies.json) ya calculados, basta el tercer comando para repetir las orientaciones, triangulaciones y variantes.
