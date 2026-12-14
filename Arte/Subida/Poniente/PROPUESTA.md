# Poniente · Medida provisional del cierre de la galería

Estudio preliminar del 14 de diciembre de 2026. La comparación y la selección posteriores se recogen en [LEEME.md](LEEME.md).

## Conclusión para el taller

La pareja de 2012 respalda una barrera de hierro de cabeza horizontal **por debajo del arranque del arco**. La forma anterior de 0396 prolonga las barras por el semicírculo, incluso en el primer ensayo separado de corrección de vano. Esa prolongación carece de respaldo óptico. Hay tres bandas transversales inferiores con longitudes visibles desiguales. La delimitación del travesaño superior y la ubicación del plano de hierro se distinguen mejor que las fijaciones laterales o el pie del metal.

Se han contado trece máximos de brillo interiores en el frontal y nueve en la diagonal. No se debe confundir una marca de brillo con una barra individual. La marca central puede ser una junta de hojas. La franja norte junto a la jamba, las aristas de marco, los pasadores y el número exacto de elementos metálicos requieren una toma local. La coincidencia de dos retornos LiDAR en el plano lateral de la jamba sur permite contrastar la planta, pero no distingue herrajes.

## Convención y evidencias

* Ejes del control óptico de poniente del proyecto. Origen local (−96,36052, 55,84681), eje s hacia el sur (−0,179643, −0,983732), e exterior hacia el oeste (−0,983732, 0,179643). EPSG 25830 y cotas locales más 900 m.
* Tomas de Rowanwindwhistler en Wikimedia Commons [17, 9/9/2012, 19:15:13](https://commons.wikimedia.org/wiki/File:IglesiaDeElSalvador20120909191513SAM_1070.jpg) y [19, 9/9/2012, 19:16:14](https://commons.wikimedia.org/wiki/File:IglesiaDeElSalvador20120909191614SAM_1073.jpg), CC BY-SA 3.0. Adaptación numérica bajo CC BY-SA 4.0. Lectura sobre originales de 3648 × 2736 comprobados por SHA-256. Valores expresados como en un fotograma de 960 × 720 para reutilizar la calibración. Sin cambios sobre las fotos originales.
* Control con vuelo de 13/9/2025, [bloque 437-4573 del CNIG](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462), obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. Contraste con vuelo de 13/9/2018, [bloque 436-4574 del CNIG](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10302473), obra derivada de LiDAR-PNOA-cob2 2017 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Planta de INSPIRE Edificios, Dirección General del Catastro, municipio 40227.
* Las posiciones de la fábrica proceden de las 14 variantes del cálculo fotogramétrico de OpticaPuertas/Ajustes.json. Las barras no fueron controles de la calibración. Se identificaron las jambas y las bandas con posterioridad.

## Lectura vertical

La imagen se muestrea sobre las verticales proyectadas por la calibración, incluyendo el término de distorsión radial. La componente de alta frecuencia horizontal se obtiene por diferencia de dos filtros gaussianos. Se estima la deriva residual que maximiza la coherencia de la trama por encima de las traviesas inferiores. La mejor corrección en la frontal es de 0,002 px horizontales por px de altura. En la toma diagonal alcanza 0,028 px/px, que conviene considerar como fuente de incertidumbre.

| Foto | Coherencia de la plantilla sobre el límite alto | Bajo el límite | Intervalo de observación |
|---|---:|---:|---|
| 17 | −0,171 | 0,849 | x de 206 a 215,5, y de 419 a 431 y de 439 a 463 |
| 19 | 0,032 | 0,976 | x de 464 a 507, y de 521 a 546 y de 552 a 590 |

La primera cifra de cada toma corresponde a una región libre de la arquivolta. Mide la similitud con una plantilla tomada en la parte de barras. La diferencia de amplitudes y la presencia de una línea clara a todo el ancho apoyan un remate recto y una abertura superior. La sombra de la bóveda impide certificar la ausencia de cualquier otro elemento más oscuro.

Los trece máximos frontales de trabajo en y 592 son 445,50, 451,125, 456,00, 461,625, 468,00, 473,125, 479,375, 484,25, 489,25, 494,50, 499,75, 504,875 y 512,625. Las primeras señales de la izquierda tienen contraste bajo. Los nueve máximos diagonales de y 470 son 201,125, 203,125, 205,25, 207,375, 210,25, 212,375, 214,00, 217,00 y 219,125.

## Posición de la reja

Para cada vertical se cruzan en planta las direcciones de ambas cámaras, sin asignar una altura al metal. Se ensayan las primeras nueve señales frontales y los tres desplazamientos siguientes de la correspondencia. La diferencia relativa de profundidad se expresa con respecto al punto medio entre los dos contactos de jamba con el umbral. La dispersión y los intervalos de la tabla se calculan variando la calibración. No representan precisión topográfica.

| Desfase | Retranqueo mediano | x de la marca central en la diagonal | Dispersión de profundidad en la variante común |
|---:|---:|---:|---:|
| 0 | 0,252 m | 214,41–214,88 | 10,9 mm |
| 1 | 0,178 m | 212,23–212,57 | 11,8 mm |
| 2 | 0,107 m | 210,18–210,33 | 11,9 mm |
| 3 | 0,040 m | 208,02–208,25 | 15,1 mm |

La dispersión por sí sola no discrimina el emparejamiento. Se ha tenido en cuenta la señal de mayor contraste del frente central de la trama, el hueco correspondiente en dos bandas inferiores y el comienzo del paño respecto a la jamba visible en diagonal. La marca central x 214 y 479,375 cruza a s 0,907 en la solución común, frente al eje de vano independiente s 0,910. El despeje por detrás de la línea inferior de fachada queda en 0,226–0,270 m con el primer emparejamiento. La coordenada absoluta e de la reja fluctúa entre −0,555 y −0,423 m. El valor de la solución común es e −0,476 m. Por tanto, trasladar automáticamente ese número al frente exterior del volumen de Catastro, en e 0, mezclaría dos referencias distintas.

## Líneas horizontales y altura

Se buscan máximos del contraste vertical sobre la banda, se ajusta una recta robusta y se corta en un plano común de profundidad. La altura se mide respecto a la señal de sombra inferior visible. La línea baja no localiza necesariamente el contacto de las barras con el suelo.

| Señal | Ordenada en 17 cerca de x 210 | Ordenada en 19 cerca de x 478 | Altura relativa mediana en las 14 calibraciones | Mínimo–máximo |
|---|---:|---:|---:|---:|
| Coronación | 435,74 | 549,34 | 1,965 m | 1,956–2,003 m |
| Superior de la zona central | 471,65 | 596,90 | 0,882 m | 0,877–0,899 m |
| Media | 475,38 | 601,51 | 0,773 m | 0,769–0,788 m |
| Baja | 479,49 | 606,81 | 0,653 m | 0,650–0,666 m |

En la toma frontal la segunda señal es muy clara aproximadamente entre columnas 465 y 496. Solo se ven unos 0,74 m de ese tramo. Las dos inferiores pierden legibilidad hacia la izquierda. Un elemento horizontal interior visto detrás del hierro podría dar una señal similar. No cabe prolongar estos tramos como piezas iguales hasta los dos muros sin revisar sus interrupciones.

## Controles de cota

Los siete apoyos de suelo retrasados del control original, seis de clase 2 y uno de clase 1, permanecen entre 111,439 y 111,484 m. La mediana es 111,478 m. El ajuste óptico de sombra inferior en la solución común da Z 111,382 y 111,430 en las dos tomas sobre el plano de profundidad deducida. La dispersión absoluta de la mediana de ambas tomas llega de 111,250 a 111,479 al variar las cámaras. La escala relativa es más estable. No se deduce una contrahuella.

Dos segundos ecos de clase 6, en s 1,748 y 1,759 m, quedan próximos al testero sur de la abertura observada. El primero aparece en e −0,534 y Z 112,017. El otro en e −0,262 y Z 112,765. La restitución óptica de la arista sur daba s 1,792 y e −0,257 en el apoyo. Su coincidencia en s y diferencia de e son compatibles con pared y retorno lateral de un hueco. El pulso del primer eco pasó antes por el alero. La prolongación recta entre sus dos señales a e −0,24 m cae en s 1,238 y Z 114,272, todavía dentro del recorte óptico del arco. Este indicio solo sirve de comprobación.

Se comprobaron los retornos de 2018 alrededor del hueco sin localizar un apoyo en la propia verja. En la ventana s entre −1,5 y 3,3 m, e entre −1 y 1,2 m y Z 110,8 a 114,9, los más próximos al eje de la reja son dos de clase 11 a más de 84 cm por delante. No hay evidencia independiente para colocar una bisagra o un anclaje de hierro a una altura concreta.
