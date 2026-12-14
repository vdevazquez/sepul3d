# La reja oriental de El Salvador

**Diagnóstico óptico independiente del 14 de diciembre de 2026.** El borde visible admite una comprobación. La profundidad real de la reja, la sección del umbral y la unión con el interior siguen pendientes. Se conserva la solución provisional de la iglesia. El control no añade geometría ni cambia las colisiones.

## Dónde desaparecen las bandas verticales

Se analiza la porción central que deja ver el hueco. En las fotografías originales se mide la luminosidad por filas, compensando la convergencia de las verticales. Se restan dos filtros horizontales para aislar el contraste fino. Se obtiene una plantilla de las líneas verticales próximas al remate y se busca el punto en que dejan de correlacionarse durante al menos seis muestras consecutivas. Se prueban tres filtros, tres alturas de la plantilla y tres umbrales. Las 27 mediciones de cada toma son variaciones del método sobre la misma imagen. No son 27 observaciones independientes.

| Foto | Desaparición sobre el sexto canto, px a 960 px de ancho | Extremos de 27 lecturas | Mínimos de brillo en la banda de referencia |
|---|---:|---:|---:|
| 25, 9 de septiembre de 2012 | 4,42 | 4,32–4,51 | 17 |
| 28, 9 de septiembre de 2012 | 3,06 | 2,98–3,13 | 8 en la porción de la derecha |
| 41, 8 de octubre de 2017 | 3,70 | 3,61–3,83 | 7, con bajo contraste y sin recuento fiable |

En la foto 25 coinciden 15 mínimos en las nueve plantillas. El recuento varía entre 15 y 18. En la 28, los ocho últimos mínimos de la 25 tienen correspondencias a menos de 20 mm en la solución óptica de referencia. La separación mediana aparente es 113 y 112 mm respectivamente. Pueden intervenir sombras, juntas, marcos de hojas o la interrupción central. Es insuficiente para asignar a cada mínimo un barrote o extrapolar el total.

## Qué permite el par de 2012

Se resuelve el desplazamiento respecto al canto del sexto frente. El ajuste utiliza en la misma imagen la diferencia entre las dos proyecciones, de modo que la discordancia absoluta de una cámara no se trata como cambio de nivel. La foto 41 queda fuera de la resolución de ese desplazamiento. Algunas de las cámaras de 2012 se calibraron en conjunto con ella. Las variantes que prescinden de 2017 se conservan aparte en el [cálculo de cámaras](../OpticaPuertas/Ajustes.json).

| Control | Resultado |
|---|---|
| Diferencia de altura con el sexto canto | +79 a +92 mm en 14 ajustes |
| Diferencia en sentido horizontal hacia la reja | 142 a 191 mm en los mismos ajustes |
| Solución común para el límite del contraste | e = 0,403 m, Z = 109,944 m |
| Envolvente al cambiar óptica y umbral | e de 0,307 a 0,753 m, Z de 109,861 a 109,993 m |
| Error relativo de la toma de 2017 | −0,17 a +0,47 px |
| Residuo al usar el pie actual de las barras | 7,99 a 20,57 px en valor absoluto |

Las coordenadas se dan en el [marco local del portal](LEEME.md). El sexto canto del modelo se encuentra en e = 0,587 y Z = 109,856 m. El pie de las barras se dibuja hoy en e = −0,320 y Z = 110,265 m. La diferencia de 409 mm entre ambas alturas pertenece al **modelo actual**. Es imposible determinar con estas medidas cuántos elementos hay detrás del sexto canto.

## Pruebas que limitan la interpretación

* Si se fija el plano actual de la reja y solo se ajusta la altura, el peor residuo por variante cae a 0,99–2,05 px. Con el plano de la fachada queda en 0,55–1,41 px. Las ópticas, las deformaciones de la fábrica y la profundidad del vano pueden explicar parte de estos márgenes.
* El cruce horizontal de las ocho líneas de ambas fotos, prescindiendo del canto, tiene una mediana de apertura de 0,58°. Las pequeñas variaciones de orientación dejan profundidades entre −6,63 y +1,64 m. Se descarta ese procedimiento.
* Al mezclar las tres tomas como coordenadas absolutas de una misma línea, la profundidad queda entre −0,65 y +1,68 m. Es posible que lo que tapa las barras sea una traviesa ancha, el labio de una pieza anterior o una sombra. La posición de su imagen no determina la posición del hierro.
* El [control LiDAR de 2018](../../../../../Referencias/Entrada/Segunda/Contraste.json) encuentra dos ecos de clase 6 entre 0,25 y 0,75 m al exterior cerca del eje, con mediana Z = 109,90 m. Son indicios en el entorno del canto. En la ventana de la galería 111 parejas próximas de clase 2 entre vuelos dan una diferencia de altura de −9 cm de mediana, con extremos P5 y P95 de −22,5 y −1,5 cm. El [ajuste local por pendientes](../../../../../Referencias/Entrada/Segunda/Registro0396.json), con 142 pares del 13 de septiembre de 2018 y 2025 agrupados en 55 celdas a menos de 25 m, da −9,26 cm. No se aplica un desplazamiento uniforme a ecos aislados ni se toman los de clase 6 como suelo.

Para despejar la duda sirven una vista a ras por el lado abierto de la explanada, una frontal y una oblicua desde el lado contrario. Deben verse el canto superior, la línea inferior de la reja y el pie de las dos jambas. La distancia desde el labio del último escalón a la cara del hierro y el desnivel entre ambos, medidos sin traspasar la verja, son los dos datos prioritarios. Una cinta apoyada junto al canto y visible en las tres tomas facilitaría la escala.

## Reproducción y derechos

Los ficheros originales se identifican por [URL, autor y SHA-256](../OpticaPuertas/Fuentes.csv). Se guardan, sin cambios, como `25_url.jpg`, `28_url.jpg` y `41_url.jpg` en una carpeta de trabajo local. La orden `python -B reja.py /ruta/commons --guardar` comprueba sus huellas antes de calcular [Reja_estudio.json](Reja_estudio.json). El resumen emplea mínimo, mediana y máximo. Las alternativas no constituyen intervalos estadísticos de confianza.

La adaptación numérica y este diagnóstico se distribuyen bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Fotografías de Rowanwindwhistler (2012, CC BY-SA 3.0) y Borjaanimal (2017, CC BY-SA 4.0). Véanse los [créditos, fichas y condiciones de uso](../OpticaPuertas/LICENCIAS.md). Para el contraste de alturas se usa una obra derivada de LiDAR-PNOA-cob2 2017 CC-BY 4.0 scne.es, vuelo de septiembre de 2018, y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. [Descarga CNIG de la segunda cobertura, hoja 436-4574](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10302473). No se suministran originales fotográficos ni puntos de nube en este directorio.
