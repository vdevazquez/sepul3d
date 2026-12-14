# 0490 en Los Fueros. Encuentro de la fachada con dos alturas

[Abrir los 101 cortes interactivos](Perfil.html) · [Cámara C91 de la escena](../../Capturas/Piloto_C91.png) · [Perfiles cada 5 cm hacia la calle](Secciones.csv) · [Cálculo completo](Contraste.json)

**Decisión de esta entrega.** Se mantiene la geometría de ensayo. El salto entre el terreno alto y la calzada está documentado. La cuña que se aprecia junto a la esquina es consecuencia de interpolar una zona sin retornos directos de suelo junto al edificio. La forma exacta del contacto sigue pendiente de una sección de campo. Las dos hipótesis de esta carpeta son estudios de sensibilidad. Abrir el lector y mover el control no modifica el juego ni la escena de Blender.

## Posición y escala

La esquina oeste de F0490-00-006 está en E 437 194,07 y N 4 571 997,84, ETRS89 / UTM huso 30 N. El eje U avanza por la fachada hacia el quiebro de F0490-00-005. D crece en horizontal hacia la calzada. Las distancias son metros. A la altura indicada se suman 900 m para obtener la elevación ortométrica. El dibujo de planta utiliza los ejes del frente, con el edificio por encima de la línea horizontal. El borde corto en U = 0 se muestra esquemático. Las áreas y el número de puntos interiores se calculan con la huella original.

En la [lámina interactiva](Perfil.html) hay cortes entre U = −1 y +4 m cada 5 cm, con un punto cada 2,5 cm a lo largo de la sección. Es muestreo de una malla de medio metro. La línea de lectura azul en el perfil está a 10 cm del plano de fachada. En U = 1,45 m se lee Z local 77,495 m en el terreno del juego y 75,425 m en las dos alternativas.

## Qué se observa

La franja situada entre U = −2 y +0,30 m y D = −1,25 y +1,80 m permite separar tres concentraciones de altura. Los intervalos son de clasificación del estudio. En la columna de elevación se muestra la mediana de los ecos que caen en esa banda.

| Franja Z local | Cobertura 2018 | Cobertura 2025 |
|---|---|---|
| 74,80 a 76,60 m | 6 retornos de clase 6, mediana 75,46 m | Ningún retorno |
| 77,40 a 78,10 m | 3 de clase 6, mediana 77,77 m | 14 de clases 1, 2 o 3, mediana 77,74 m |
| 78,10 a 79,50 m | 7 de clase 6, mediana 79,03 m | 17 de clase 4, mediana 78,93 m |

Los retornos de 2018 del nivel inferior tienen clasificación de edificio. En 2025, la clase 4 de los ecos superiores corresponde a vegetación media. Estas etiquetas, la altura y el color de la foto no permiten fijar con precisión el encuentro con una posible tapia. En [la proyección V21](../../../Referencias/Entrada/V21.json) la línea del pretil y un vehículo ocultan el arranque. Mantener el paso occidental abierto o cerrado exigiría comprobarlo sobre el terreno. Aquí no se modifica la navegación.

## Dos hipótesis conservadas para cotejo

A partir de 51 apoyos de suelo de 2025 y 13 observaciones bajas de 2018 se ajustó el plano robusto Z = 75,34426 + 0,05578 U − 0,00604 D. Las observaciones de 2018 corresponden al 13 de septiembre. Se aplicó exclusivamente a la prueba la diferencia mediana de −10,14 cm de los [14 controles de proximidad a 25 m](../../../Referencias/Entrada/Segunda/Registro.json). Esta compensación estima el registro local entre campañas. El firme pudo cambiar en los siete años transcurridos.

| Lectura | [Prueba amplia](Nodos_prueba.json) | [Prueba estrecha](Nodos_estrecha.json) |
|---|---:|---:|
| Nodos modificados | 18 | 6 |
| Dentro de la huella 0490 | 8 | 4 |
| Superficie afectada en planta | 7,125 m² | 2,875 m² |
| Superficie al exterior de la huella | 3,960 m² | 1,033 m² |
| Distancia mínima al eje viario OSM | 2,499 m | 3,220 m |
| Descenso máximo en un nodo exterior | 2,223 m | 2,223 m |
| Cambio en nodos de celdas con retornos de clase 2 o 12 en 2025 | Ninguno | Ninguno |
| Observaciones bajas de reserva de 2018 afectadas | 2 de 12 | 0 de 12 |

En la prueba amplia el percentil 90 del error absoluto en la reserva de 2018 sube de 19,36 a 42,25 cm. La prueba estrecha excluye cualquier celda asociada a los 2.032 ecos de las dos campañas dentro del cuadrado de 24 m centrado en la esquina y entre Z local 74 y 80 m. Solo desplaza nodos del nivel alto sin ese apoyo. El cambio exterior queda a menos de 75 cm del frente. Aun así, implica extrapolar el nivel inferior hasta la fachada. Su sensibilidad al estimar el plano con una sola de las campañas alcanza 8,22 cm en el grupo amplio. La banda junto al zócalo y la cota del pie continúan sin verificación.

[Antes](../../../Referencias/Entrada/Segunda/C91P_Antes.png) · [Solo el portón](../../../Referencias/Entrada/Segunda/C91P_Ensayo.png) · [Portón y esquina amplia](../../../Referencias/Entrada/Segunda/C91P_Conjunto.png) · [Portón y esquina estrecha](../../../Referencias/Entrada/Segunda/C91P_Estrecha.png)

Los cuatro encuadres de C91P cambian la inclinación a −9° para observar el arranque desde el mismo punto. La prueba de 229 nodos del portón corresponde a [otro ámbito](../../../Referencias/Entrada/Segunda/Ensayo.json) y carece de nodos comunes con estas dos variantes. Para aislar la esquina en las capturas comparar cada alternativa con la segunda imagen. La continuidad peatonal por el extremo occidental sigue sin acreditarse.

## Repetición

Partir de las [dos teselas de 2018](../../../Referencias/Entrada/Segunda/Contraste.json) con sus nombres de descarga o con los alias `436_4572.laz` y `436_4574.laz`. Se comprueba el SHA-256 de cada fichero. Para 2025 usar el NPZ procedente de [recortar.py](../../../Nube/recortar.py), sin alterar las clases. Los programas requieren NumPy, SciPy, Shapely y laspy con lazrs. La prueba de lectura utiliza Chromium y Playwright.

Desde Arte/Geometria, donde CYL2018 indica el directorio local y NUBE el NPZ

```sh
python3 Portales/Ladera/esquina.py "$CYL2018" "$NUBE"
python3 Portales/Ladera/contraste.py "$CYL2018" "$NUBE"
python3 Portales/Ladera/estrecha.py "$CYL2018" "$NUBE"
python3 Portales/Ladera/seccion.py
python3 Portales/Ladera/prueba.py
```

El [control del lector](Control_lector.json) recorrió 101 secciones, cuatro accesos directos y ambos estados de la casilla en [escritorio](Corte_1350.png) y [móvil](Corte_390.png).

Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022-2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) [scne.es](https://scne.es). © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Geometría derivada de la Dirección General del Catastro, INSPIRE, municipio 40227, sin carácter oficial. Eje viario [35913295](https://www.openstreetmap.org/way/35913295), [© colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Referencia V21, [Michael Jean, «Sepúlveda, Segovia»](https://commons.wikimedia.org/wiki/File:Sep%C3%BAlveda,_Segovia.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), publicación de septiembre de 2013, toma sin fecha.
