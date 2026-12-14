# Pavimentos de Sepúlveda · comprobación del recorte en Three.js

[Comparar 16 pares de imágenes del juego](Camaras/Comparar.html) · [Medidas de color](Camaras/Diferencias.json) · [Control geométrico](Control.json) · [Tiempos de cálculo](Tiempos.json) · [Fuentes de Los Fueros](../LEEME.md)

El recorte de AO4 reduce de **64 511 a 33 609** los triángulos de los 25 paños ensayados. Mantiene los contornos y las cotas de apoyo de AO3 dentro del margen de cálculo. La modificación se aplica al dibujo del suelo en el navegador. La nube, las piezas de rotura, las colisiones y las coordenadas de los personajes conservan sus datos de entrada.

## Observación en el juego

Los dos HTML de prueba cargaron 43 lotes en Chromium 156.0.8078.79, con Mesa llvmpipe, sombras, sol a las 09:00, sonido desactivado y lienzo de 960 × 540. Se compararon la llegada a Los Fueros, diez posiciones de la ruta principal y cuatro de la Subida El Salvador. Se usó el mismo motor a pasos de 1/60 s y se detuvo el reloj para mirar el firme en primera persona en 14 encuadres. Se dejaron dos en tercera persona, en la puerta y frente al Museo. Los segundos son de simulación por recorrido y las pruebas de ruta y Subida usan su propio arranque técnico. La última imagen de subida corresponde al metro 57,6 del eje, en el tramo que conduce a la cumbre.

El [visor](Camaras/Comparar.html) usa los JPEG originales, con la referencia a la izquierda y el nuevo recorte a la derecha. Las teclas **1**, **2** y **3** permiten alternar la primera imagen, la división y la segunda. La regla se mueve con el ratón o con las flechas cuando tiene el foco. El visor conserva los nombres originales de los archivos. La toma 11 muestra la linde del jardín. El estudio de la posible verja y del zócalo sigue [separado](../../Paso591/LEEME.md).

Se midieron 8 294 400 píxeles antes de comprimir. El cambio absoluto medio por canal fue 0,1274 en escala 0–255. En 1 461 píxeles, el 0,0176 %, algún canal cambió más de 8. El máximo fue 24 en la toma de la puerta, sobre la losa clara de la fuente. Se compararon posición, orientación, campo de visión, paso y parámetros de dibujo de cada par. En las cámaras revisadas no se apreciaron nuevas aberturas ni pérdida de apoyo al acercarse a los bordes del pavimento.

| Toma | P99 del mayor cambio por píxel | Máximo | Lectura del detalle |
|---|---:|---:|---|
| [02](Camaras/AO4_02_Juntas.jpg) | 3 | 19 | Giro de las juntas hacia el pretil |
| [03](Camaras/AO4_03_Empalme.jpg) | 1 | 14 | Se conserva la arista común de las bandas del Trigo y Los Fueros |
| [04](Camaras/AO4_04_Trigo.jpg) | 1 | 8 | Losas frente a los bancos |
| [06](Camaras/AO4_06_Transicion.jpg) | 5 | 17 | Mayor diferencia media entre tonos en la calzada |
| [08](Camaras/AO4_08_Puerta.jpg) | 3 | 24 | Fuente, jamba y encuentro de pavimentos a los 93 s |
| [10](Camaras/AO4_10_Jardin.jpg) | 1 | 3 | Empalme entre suelo orgánico, calzada y adoquín |
| [11](Camaras/AO4_11_Verja.jpg) | 0 | 0 | Coincide incluso el SHA-256 del PNG de la vista próxima del talud |
| [12](Camaras/AO4_12_Museo.jpg) | 1 | 17 | Conjunto de calle y jardín a los 107,45 s |
| [14](Camaras/AO4_14_Canal.jpg) | 2 | 11 | Tramo de firme junto al resalte en la Subida |
| [16](Camaras/AO4_16_Cumbre.jpg) | 2 | 8 | Canal central y franjas laterales |

[AO3](Camaras/AO3.json) y [AO4](Camaras/AO4.json) detallan posiciones, óptica y firmas. Los triángulos de esas fichas son los enviados al renderizador en cada vista de la escena completa. Pueden incluir geometría oculta, por lo que la coincidencia de color de la toma 11 admite recuentos distintos. La comparación cubre cámaras fijas y un solo motor gráfico. Quedan por comprobar otras GPU, movimiento continuo y otros soles. El despiece, la transición de tonos y los materiales son interpretaciones de trabajo.

## Recorte y control de las alturas

Se conserva [la versión anterior](Referencia.js.txt) junto a [la de AO4](tramado.js), firmada con SHA-256 cf35ab9c44d4abd905023bbb8ec2307bf3e9f39fa981175ed1d9a0959946f883. El programa de prueba carga cada uno de los módulos en memoria por separado, con las dependencias del juego.

1. Se localizan los triángulos del suelo que pueden entrar en el paño, fila a fila, incluidos los de las piezas de borde. Se omiten las celdas sustituidas.
2. Se recorta el contorno del paño frente a cada uno de los tres lados de un solo triángulo de apoyo. Así se evitan diagonales largas extendidas de una fachada a otra. Las partes cóncavas se triangulan comprobando su área y, si se precisa, se resuelve sólo esa cara por partes.
3. Cada nuevo vértice toma su cota por interpolación en el plano de apoyo. Se comparte su índice cuando coinciden X e Y a precisión Float32 y la diferencia de Z está dentro de 0,01 mm.
4. En LF02, BA01 y BA02 se divide una arista compartida en las dos caras contiguas si la función de mezcla en el punto medio se separa de la recta en más de 0,065 o si los pesos extremos distan más de 0,8. Se consideran posiciones de ¼, ⅜, ½, ⅝ y ¾ de la arista. El tono procede de la misma función del material.
5. J01 conserva el reparto de triángulos de referencia por la dependencia de su textura respecto a la inclinación de cada cara. En la variante inicial, la redistribución alteraba mucho las normales del talud.

[El control de aristas](Bordes.json) cubre 2 348,591 m² en planta. La discrepancia máxima en perímetro es 0,0069 mm. Ninguna cara del nuevo recorte está invertida ni degenerada. Ninguna arista pertenece a más de dos caras y no se extiende firme a caras verticales. Se comprobaron [los nodos coincidentes](Nodos.json) y doce casos en memoria con seis polígonos sencillos, estrechos o cóncavos ensayados en ambas orientaciones.

En [340 925 muestras](Muestras.json) sobre una cuadrícula de 8,3 cm coinciden las coberturas y no se detectan solapes interiores en el nuevo recorte. El cambio máximo de cota es 0,00699 mm. Frente a la consulta de altura del motor, el mayor desvío en los centroides nuevos es 0,00865 mm. Son errores de cálculo entre superficies derivadas del mismo soporte. La exactitud topográfica depende de la nube, de las lagunas de visión y de los ajustes documentados en cada tramo.

| Paño | Triángulos AO3 | Triángulos AO4 | Cambio P95 de normal interpolada |
|---|---:|---:|---:|
| LF01 · losas de Los Fueros | 5 971 | 975 | 1,115° |
| LF02 · franja de tono intermedio | 2 332 | 749 | 1,640° |
| T01 · Trigo | 2 733 | 1 969 | 1,062° |
| BA01 · calzada | 12 274 | 6 948 | 0,803° |
| BA02 · borde | 1 817 | 1 337 | 0,811° |
| ES01 · Subida | 13 036 | 4 699 | 1,983° |
| J01 · jardín | 2 794 | 2 794 | <0,000002° |

La tabla compara el sombreado interpolado entre las dos construcciones. En ES01 aparece un máximo local de 20,88° cerca de X −2,959 e Y 14,879. El control independiente de [normales del terreno](Normales.json) suma las seis caras originales en cada nodo de una cuadrícula regular a más de 0,708 m del contorno, excluyendo las celdas sustituidas. En los 3 770 nodos útiles de paños opacos de proyección regular, incluidos 629 de ES01, el nuevo desvío máximo respecto al soporte queda por debajo de 0,000002°. En 988 nodos de BA01 el P95 desciende de 0,701° a 0,302°. BA02 es demasiado estrecho para este segundo contraste.

La discrepancia P95 de proyección de la banda LF01 pasa de 2,55 a 3,37 mm y la de las distancias al canal de ES01 de 1,45 a 1,67 mm. Las diferencias de peso respecto a la función directa del material, calculadas en cada paño completo, tienen estos valores P95 en una escala de 0 a 1.

| Paño | AO3 | AO4 |
|---|---:|---:|
| LF02 | 0,08865 | 0,05545 |
| BA01 | 0,10952 | 0,05676 |
| BA02 | 0,35666 | 0,13012 |

Hay errores mayores en posiciones aisladas. BA02 todavía alcanza 0,505 entre peso directo e interpolado y 0,4885 al muestrear sólo la transición propiamente dicha. Se conservan los datos de la [primera variante](BaseTramado.js.txt), [sus bordes](BaseBordes.json) y [sus muestras](BaseMuestras.json) como antecedente descartado. El [ensayo original de LF01](Ensayo.json) reducía la triangulación previa del contorno por sí sola. Sus [diagonales](Triangulos.json) se mantienen únicamente para repetir ese estudio.

## Coste y repetición

En [Tiempos.json](Tiempos.json), ocho tandas alternadas tras dos calentamientos en un proceso de Node 24.22.3, Three.js 170 y CPU AMD EPYC 9V74 dieron medianas de **303,53 y 94,50 ms** para construir los 25 paños antes de aplicar materiales. Los atributos e índices de la geometría final suman 2 463 038 y 1 524 586 bytes, con 43 331 y 27 689 vértices respectivamente. La medición de CPU queda limitada al recorte y la escritura de atributos. Las texturas, la descarga, el resto de la escena y la tasa de fotogramas quedan fuera.

Desde esta carpeta y con las dependencias del prototipo instaladas, se puede ejecutar el control rápido con `node --no-warnings control.mjs`. Para regenerar las medidas locales se utilizan los comandos siguientes. Los tiempos variarán con la máquina y su carga.

```sh
node --no-warnings borde.mjs --guardar
node --no-warnings nodos.mjs --guardar
node --no-warnings medir.mjs --guardar
node --no-warnings normales.mjs --guardar
node --no-warnings --expose-gc tiempos.mjs --guardar
node --no-warnings control.mjs --guardar
python -B Camaras/visor.py
```

La última orden comprueba las firmas de los 32 JPEG y el contenido del visor. Para repetir las vistas hacen falta dos HTML compilados de las versiones correspondientes, Chromium, Playwright, NumPy y Pillow. El arnés entrega todos los datos al navegador en memoria. La captura reemplaza la evidencia local. Las versiones históricas se identifican por sus firmas en las fichas de cámara.

```sh
python -B Camaras/ver.py /ruta/JuegoAO3.html /ruta/JuegoAO4.html
python -B Camaras/visor.py --guardar --probar
```

Se comprobó el visor con las 32 imágenes, cambio de encuadre, teclado, ratón y ventanas de 320, 375, 824 y 1 400 píxeles. En el equipo de prueba Chromium restringe la apertura directa de archivos locales. Playwright sirvió los recursos desde memoria sin conectar a un servidor externo.
