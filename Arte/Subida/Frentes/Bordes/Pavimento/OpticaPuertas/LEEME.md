# El Salvador · contraste de las puertas en Blender

Abre [Visor.html](Visor.html) con la carpeta del proyecto completa. Incluye cinco fotografías de Wikimedia Commons y siete pares de vistas propias de Blender. Las flechas cambian la vista. Los botones **Modelo inicial** y **Estudio** alternan la geometría. Las fotografías se consultan como archivos independientes, sin retoque ni calco sobre las superficies. Los [créditos de las imágenes](LICENCIAS.md) identifican a los autores y las licencias.

La fotografía de la entrada oriental de 2017 está en el banco común de [referencias](../../../../../Referencias/Fotografias/vista2017.jpg). Las cuatro vistas de 2012 se conservan con su [ficha de atribución](Referencias/Créditos.csv). Si el navegador impide consultar archivos locales, las parejas también pueden verse en **Lecturas** y las figuras de comparación en esta carpeta.

| Comparativa | Ficheros de apoyo |
|---|---|
| Levante desde la explanada | [Foto y contraste](Comparativa.png) · [Inicial](Lecturas/25_base.png) · [Prueba](Lecturas/25_estudio.png) |
| Levante desde una cota más baja | [Inicial](Lecturas/28_base.png) · [Prueba](Lecturas/28_estudio.png) |
| Comprobación de 2017 | [Foto y contraste](Levante_2017.png) · [Inicial](Lecturas/41_base.png) · [Prueba](Lecturas/41_estudio.png) |
| Frontal a 1,65 m en levante | [Inicial](Lecturas/Frontal_E_base.png) · [Prueba](Lecturas/Frontal_E_estudio.png) |
| Poniente en diagonal | [Foto y contraste](Poniente_diagonal.png) · [Inicial](Lecturas/17_base.png) · [Prueba](Lecturas/17_estudio.png) |
| Poniente de frente | [Foto y contraste](Poniente_frontal.png) · [Inicial](Lecturas/19_base.png) · [Prueba](Lecturas/19_estudio.png) |
| Frontal a 1,65 m en poniente | [Inicial](Lecturas/Frontal_O_base.png) · [Prueba](Lecturas/Frontal_O_estudio.png) |

## Cómo desmontar los dos estudios

Ambos archivos usan las posiciones locales reales y son autónomos. La colección **01** contiene el resto de la iglesia, la **02** la fachada oeste inicial y la **03** la rasante de contraste recortada a 50 cm. La colección **04** es la propuesta. La **05** guarda las cámaras. Para comparar en Blender se cambia la visibilidad tanto en el visor como en el render.

- En [Levante_seis.blend](Levante_seis.blend) basta apagar **04** para recuperar el estado de partida. El añadido consta de una pieza cerrada de 40 vértices y 76 triángulos con UV en metros. Se conservan seis caras verticales cuya posición procede de la prueba de cámaras. La parte azul clara prolonga las cotas hacia el interior y la azul oscura representa los cierres geométricos laterales e inferiores. La hipótesis de espesor termina bajo el terreno y no constituye una medición.
- En [Poniente_reja.blend](Poniente_reja.blend) se apaga **04** y se enciende **02**. Se sustituye el conjunto del muro de poniente para mover también el vano. El ensayo consta de 248 vértices de piedra, 216 de metal y 12 en la losa de comprobación, 768 triángulos en total y UV métricas. Se mantiene la simplificación de las barras y el despiece del modelo de referencia. La losa agrupa en azul el volumen interior sin apoyo suficiente y deja en ocre el pequeño canto de prueba.

Las vistas de **Lecturas** utilizan colores alternos en los frentes para separarlos con claridad. El tono no identifica el material de cada escalón. El directorio **Vistas** conserva las pruebas de iluminación ordinaria. Los archivos de producción, la colisión y el suelo jugable permanecen intactos.

## Límites antes de cualquier integración

El [estudio de fotografías y retornos](ESTUDIO.md) documenta el ajuste y sus 14 variantes por entrada. Se selecciona la variante **comun**, con la misma cámara física y el mismo término radial en las cuatro fotografías EX1. Para la lectura este se aplican las traslaciones de contraste de las bandas 2 y 3. En las variantes que omiten la cámara 41, los campos de sesgo de esa cámara se dejan en cero como valor de ausencia. Se deben ignorar si la cámara no consta en la lista correspondiente.

[Geometria.json](Geometria.json) incluye las posiciones, el área hasta la sexta arista, los ejes de proyección, el control a 121 posiciones por cara y la procedencia de los datos. Las cotas se expresan en metros sobre el origen local de 900 m.

| Frente oriental de abajo arriba | Distancia exterior a la arista de Edificios BU | Cota alta | Salto | Ancho visible ensayado |
|---|---:|---:|---:|---:|
| 1 | 2,403 m | 108,950 m | 15,4 cm | 4,824 m |
| 2 | 2,001 m | 109,133 m | 18,4 cm | 4,738 m |
| 3 | 1,714 m | 109,307 m | 17,4 cm | 4,500 m |
| 4 | 1,211 m | 109,486 m | 17,9 cm | 4,128 m |
| 5 | 0,877 m | 109,662 m | 17,5 cm | 3,125 m |
| 6 | 0,587 m | 109,856 m | 19,5 cm | 2,370 m |

Estas cifras permiten reconstruir el ensayo, con incertidumbre de centímetros a decímetros. Las medidas de las caras altas y del flanco sur son especialmente sensibles al punto de vista. El hueco hasta la fachada queda visible. El suelo existente tapa alrededor del 19 % de la cara inferior y pequeñas partes de las tres siguientes. La tapa de la galería del modelo está a 110,28 y el arranque provisional del metal en 110,265. El sexto canto queda 41 cm por debajo de la reja. No se añade ninguna contrahuella por esa diferencia.

El [control de contacto](Contacto.json) da 8,268 m² de proyección con el retorno de cierre. Hay 0,231 m hasta la parte 0396 y 0,320 m hasta la 0394. La pieza carece de intersecciones con las tres partes catastrales y con sus triángulos modelados. De 3.353 puntos interiores a paso 5 cm, el motor de laboratorio considera 3.306 libres de colisión para radio 27,5 cm. Se produciría una inconsistencia si se incorporase al juego como adorno. No se ha autorizado la introducción de un nuevo corte de paso.

En poniente, la variante ensayada desplaza el centro 0,910 m hacia el sur y da un ancho de 1,765 m. El metal arranca a 111,478 m con el retranqueo original provisional de 32 cm. El borde se sitúa sobre el plano de la fachada del modelo para sostener una comparación consistente. El contacto de las barras con el suelo pasa de 13 a 5, con penetración máxima de 1,318 m antes y 0,019 m en el estudio. El perfil del piso tapa parte del canto de la losa en el extremo norte. Ninguna superficie de la propuesta enlaza el interior del pórtico con otra calle.

### Control de cámara y visibilidad

En [Cotejo.json](Cotejo.json), la diferencia media con las cuatro referencias occidentales de jamba y arco se reduce de 31,2 a 6,3 px en diagonal y de 54,2 a 2,9 px de frente. En el este la separación vertical mediana de los seis bordes en la cámara de Blender es −2,6 px en 25, −1,8 px en 28 y −9,8 px en 41. Se calcula sobre el ancho de referencia de 960 px y se publican por separado los valores con la distorsión aproximada de la cámara. En 28 se usa la abscisa lateral 0,95 m por la ocultación del atril. En 25 y 41 se toma 0,50 m.

El [control de reapertura](Reapertura.json) confronta la geometría inicial de los dos archivos con [el modelo conservado](../../../../../Referencias/Salvador_ensayo.glb). Las posiciones coinciden en ambos sentidos para 95.424 vértices de importación y 31.808 de taller. La cámara Blender reabierta reproduce los cálculos de proyección con error máximo de 0,00067 px. Esta precisión se refiere al traslado de la cámara calculada a Blender.

En las cuatro vistas orientales quedan descubiertos 50 o 51 de 63 puntos del primer frente. Desde las dos cámaras bajas, el estudio tapa 21 de 63 puntos del cuarto frente. En poniente son visibles 39 de 39 muestras de barras en frontal y 21 en diagonal. La propia jamba explica la diferencia. El detalle de las pruebas geométricas y los rayos contra el entorno figura en [Levante_seis.json](Levante_seis.json) y [Poniente_reja.json](Poniente_reja.json). La reapertura añade el control de oclusión por las propias piezas. Se han omitido elementos de contexto sin medición como el vehículo, el atril o las copas de fotografías históricas.

## Reproducir los estudios

Las referencias de datos y las versiones se explican en [ESTUDIO.md](ESTUDIO.md) y en el [paño de conjunto](../LEEME.md). Los scripts operan dentro de esta carpeta y leen la base original del proyecto. El taller comprueba por SHA-256 la versión del generador de la iglesia y la del GLB inicial antes de separar sus componentes en memoria.

```bash
python -B propuesta.py --guardar
python -B penetracion.py --guardar
python -B cotejo.py --guardar
VISTAS=todo blender -b --factory-startup -t 1 --python-exit-code 1 --python taller_puertas.py
blender -b --factory-startup -t 1 --python-exit-code 1 --python revisar_blender.py
blender -b --factory-startup -t 1 --python-exit-code 1 --python luz_lectura.py
python -B comprobar_visor.py --guardar
```

El último comando usa Playwright y Chromium. El navegador administrado del entorno bloquea el esquema de archivo local. La [prueba del visor](Visor.json) responde en memoria únicamente con los archivos expresamente previstos. No abre un puerto ni realiza peticiones externas. Se comprueban doce estados por tamaño, 1440 × 900 y 390 × 844. Los originales y los resultados del estudio se mantienen separados del contenido jugable.
