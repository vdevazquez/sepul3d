# Límite de la banda occidental

**Ensayo independiente, pendiente de ampliar el terreno de detalle.** Las piezas de este directorio quedan fuera del manifiesto de producción y de los tres motores. La comparación se hace en memoria. [Ver la alineación y el corte junto al acceso](Alineacion.png).

## Qué se puede delimitar

Al oeste del [tramo de la curva](../LEEME.md), 542 retornos de la misma campaña del 13/09/2025 dibujan una banda elevada hasta X −148,465, Y −84,936. El siguiente retorno alto de la serie está en X −154,405, Y −86,262. Las progresivas sobre el eje de referencia son 133,098 y 139,204 m, con una separación en planta de 6,086 m y de 6,107 m sobre el eje. La coincidencia del hueco con el enlace de una vía de servicio es un motivo para detener la pieza antes de ese paso. La banda posterior, parcialmente acompañada por escalones, requiere otra campaña de validación.

La longitud de la línea reconstruida a partir del ajuste es 134,019 m. Su extremo oriental comparte el corte de 58 cm con la pieza principal. La altura sobre la calle se estima entre 0,541 y 0,948 m. Las anchuras de tramo de 0,61 y 0,79 m son aproximaciones basadas en la dispersión de los retornos. La transición entre X −53,731 y −53,123 no resuelve la forma exacta de la junta. La malla de Blender conserva 372 secciones, 53 piezas de colisión y 13 024 triángulos. El volumen considera cotas de arranque y remate. Queda por reconocer en campo el paso inferior señalado en OSM 1080409812.

| Control | Resultado |
|---|---|
| Clase 2 del vuelo | 13 500 observaciones analizadas. 1 290 apoyos de rasante. Ninguna en el interior del pretil. |
| Banda alta | 39 de clase 3, 472 de clase 4 y 31 de clase 5. Quedan 535 dentro de la huella y 7 a menos de 4 cm de ella. Máxima laguna consecutiva en la banda de 0,991 m. |
| Residuo vertical de la banda | P95 absoluto de 8,51 cm, con extremos de −11,49 y +10,86 cm. |
| Inserción en la malla | Mínima de 7,42 cm en 14 433 intersecciones sobre 99,455 m². |
| Separación a los ejes OSM | Vía principal 35913295 a 2,146 m. Servicio 292739206 a 1,246 m. Enlace 1080409808 a 2,382 m. Escalones 1080409809 a 2,506 m. |

Estas distancias horizontales se refieren al eje cartografiado. Para determinar el ancho libre exacto hay que observar los bordes. [Contraste.json](Contraste.json) conserva el desglose. El sector no debe darse por transitable en toda su extensión hasta validar la pendiente de los accesos, la cota de la vía inferior y el vano.

## Por qué queda pendiente PieOeste

El extremo occidental se acerca al límite X −152,5 del muestreo fino. En los nueve metros finales, la transición al MDT05 desvía la superficie actual respecto al apoyo que indican los retornos. [PieOeste.json](PieOeste.json) ensaya modificar 69 de 118 nodos, sin bajar ninguno, dentro de 93 celdas y 186 caras. El ajuste máximo es 34,36 cm. [Comprobacion_pie.json](Comprobacion_pie.json) compara simultáneamente los dos lados.

| Residuo absoluto P95 | Antes | Ensayo |
|---|---:|---:|
| 58 puntos de suelo junto a la calle | 29,15 cm | 5,30 cm |
| 115 observaciones de solape, reservadas para contraste | 27,14 cm | 7,38 cm |
| 100 puntos de suelo de ambos lados | 59,45 cm | 52,39 cm |

Se reduce el error absoluto de los 100 puntos de clase 2 y queda una discrepancia de 74,34 cm en la parte baja. Entre las observaciones reservadas para comprobación, el peor empeoramiento puntual es 6,85 cm. El error máximo en la línea de pie baja de 44,1 a 14,6 cm. La mediana de los máximos de gradiente de 54 comprobaciones entre vías sube de 10 a 16 %. Para el siguiente ensayo conviene ampliar la malla del vuelo, separando la cara baja antes de modificar el extremo alto. El candidato se conserva para poder repetir la comparación.

En [Motor.json](Motor.json) se comparan el terreno de referencia, la pieza sola y la pieza con recorte a 60 Hz. Los 32 recorridos paralelos pasan y la pendiente máxima de esos itinerarios cambia de 27,05 a 25,78 %. En 2 976 aproximaciones transversales se observan cero cruces con el pretil. Las 2 643 muestras de los cuatro ejes conservan cota. Persisten detenciones del radio de la mula en los contactos de los caminos de servicio con el tramo de escaleras y una pendiente puntual del orden del 151 % en el camino inferior. El resultado es el mismo antes y después. Estos casos permanecen abiertos.

## Fachadas hacia el oeste

[Fachadas.json](Fachadas.json) separa la evidencia de cubierta, pie y paramento frente a las aristas DGC. El filtro de un posible paño intermedio exige proyección a menos de 63 cm del frente, altura sobre rasante superior a 1,08 m y distancia vertical a la referencia de cubierta de más de 1,35 m. La presencia de retornos, sobre todo los de clase 12, requiere además contraste óptico y de sección.

* En los cuerpos 0490 y 0489 se detectan respectivamente un punto de clase 5 y tres de clase 6 en la franja intermedia. Los tejados tienen apoyo más abundante. La sombra del vuelo impide inferir un dibujo de huecos en esa banda.
* En 0291, aristas 4 y 5, se obtienen 139 y 142 posibles ecos de paramento. En 0290, arista 8, aparecen 218. En 0289, arista 0, son 235. Estos 734 retornos son todos de clase 12, en solape. Faltan retornos de clase 2 a menos de 1,10 m frente a esas aristas. Los cuerpos se encuentran fuera del detalle de terreno de 50 cm.
* El cruce de direcciones DGC AD y edificios BU respalda Los Fueros 6 en 0291 y 10 en 0289. El inventario consultado carece del 8 en esta vía. Se mantiene el identificador 0290 sin asignarle ese número. Los números 4 de Los Fueros y 7 del Conde de Sepúlveda comparten el conjunto de 0488–0489. La dirección de 0490 se vincula con Conde de Sepúlveda 5 y la de 0491 con Bajada de San Esteban 4.

## Repetir la comparación

Desde esta carpeta. Las 67 576 observaciones recortadas ya están en Observaciones.npz. Para regenerarlas existe `python datos.py CARPETA_LAZ`. El contraste de las direcciones se ejecuta con `python direcciones.py RUTA_AD_ZIP`. Se indican en el [tramo principal](../LEEME.md) el origen local, las dependencias, los permisos y las atribuciones. Se mantienen los productos derivados del vuelo, los ejes de referencia y los índices locales de los cuerpos. No se incorporan fotografías con permisos restringidos ni datos de titulares.

```sh
python primera.py
python frentes.py
python ajuste_oeste.py
python emitir_oeste.py
blender -b --factory-startup --threads 1 --python-exit-code 1 --python modelo_oeste.py
python control_pie.py
node prueba_oeste.mjs --guardar
```

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Adaptación por recorte, traslado, ajuste y triangulación. Obra derivada de PNOA MA 2023 CC BY 4.0 scne.es y MDT05 CC BY 4.0 ign.es. Huellas y direcciones derivadas de la Dirección General del Catastro, INSPIRE Buildings y AD de 40227, sin carácter oficial. Ejes © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
