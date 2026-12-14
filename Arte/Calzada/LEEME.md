# La calzada de Barbacana

[Secciones](Secciones.csv) · [Cálculo, sensibilidades y firmas](Contraste.json) · [Ensayo de las cámaras](../../Pruebas/Web/Barbacana/AP1/prueba.json) · [Créditos generales](../../Docs/Fuentes.md)

## Qué ha cambiado

La vía 32451172 de OpenStreetMap, con 94,8135 m de eje, consta como asfaltada y sin marcas de carril. Al ir de la plaza al Azogue se aprecia una diferencia de tono en el lado izquierdo. Se han delimitado dos áreas de trabajo con los puntos próximos al suelo de la pasada 7531 del 13 de septiembre de 2025. Las máscaras sólo cambian la apariencia en la superficie que se pisa. Conservan la geometría, las pendientes, la colisión y las puertas.

| Zona | Superficie de ensayo | Observación | Duda abierta |
|---|---:|---|---|
| BA01 | 368,50 m² | Banda de retorno débil, compatible con la etiqueta de asfalto. | Composición del aglomerado, reparaciones, tono en seco y extensión a los extremos. |
| BA02 | 23,27 m² | Franja más clara entre s = 20 y 44 m hacia la muralla. | Material, remates con los portales y posible resalto. |

La luz, la humedad, la sombra, los coches y el ángulo de vuelo influyen en la lectura. No se han dibujado juntas, bordillos, marcas de carril ni escalones a partir de esta clasificación. Las bandas anteriores de las puertas B01, B03, B04 y B08 mantienen sus propios polígonos. BA01 se separa al menos 12,63 cm de las huellas de Catastro y 1,8 cm de los firmes anteriores. Queda un margen deliberado sin clasificación. La banda de fundido es de 58 cm en BA01 y 28 cm en BA02.

## Comprobaciones

Se trabaja en ETRS89 / UTM 30N, EPSG 25830. Para pasar al marco geográfico se suman 437250 m a X, 4572050 a Y y 900 a Z. La abscisa s sigue el orden de la vía desde la plaza. El eje cúbico suavizado sirve exclusivamente para proyectar las secciones de análisis. v positivo indica el lado izquierdo. Se conservan los vértices originales de OSM para caminar. La resolución de ambas ortofotos en el recorte es de 25 cm. Se ha muestreado el gris por interpolación bilineal en el convenio del centro de píxel.

- De los 3.718 retornos a menos de 9 cm de la malla, 3.507 figuran como suelo. Para cada sección de 1 m desde s = 11 hasta s = 92, se usan los clasificados como suelo y un núcleo gaussiano de 1,30 m por 0,39 m. Se prueban offsets cada 10 cm. El peso agregado debe alcanzar 2,65 y la proporción de intensidades por debajo de 5.950 debe llegar al 60 %. El corte es empírico para esta pasada. La región continua parte de una semilla manual registrada, se filtra con una mediana de cinco secciones y se limita la expansión ante dos lagunas.
- La estimación de la banda izquierda se apoya en el percentil 90 de los desplazamientos con retorno alto y suma 8 cm. Cada ventana de 3 m contiene como mínimo ocho observaciones. En **12 de 12** tramos contiguos de 2 m, la franja de contraste a v = 1,9–3,0 m tiene mayor intensidad mediana que el control central a v = −0,2–0,9 m. Las dos ortofotos también la muestran más clara en los doce tramos. En el conjunto, la intensidad pasa de 4.224 a 8.464. El gris de 2023 pasa de 53 a 59 y el de 2025 de 47 a 55.
- Al omitir una de cada cinco secciones en cinco repeticiones, 1.452 de los 1.487 retornos excluidos que caen en el núcleo de cada ajuste siguen por debajo del corte. El cambio absoluto de los extremos de sección presenta mediana de 10 cm y percentil 90 de 20 cm. Es estabilidad interna de una pasada y de sus semillas. Para verificar el borde real hacen falta otro levantamiento o mediciones de campo.
- El umbral de 5.400 produce 337,64 m² y el de 6.500 produce 398,28 m² frente a 368,50 m² de referencia. El intervalo orienta sobre la incertidumbre de superficie. No define la anchura del espacio peatonal o de circulación.
- En el navegador, ocho pares de vistas conservan posición, orientación y luz. Se cotejaron por SHA-256 los texeles del juego y los mapas de Blender. La desviación de coordenadas de textura por redondeo fue inferior a 0,006 mm y el desplazamiento vertical programado fue cero.

## Repetición

En una copia de trabajo con los datos de origen, desde la raíz del proyecto. Python 3.11 o posterior, NumPy, SciPy, Pillow, Shapely 2 y laspy con lazrs. La nube original se obtiene según [el registro de productos](../Precision/LEEME.md).

```sh
python Arte/Calzada/lectura.py /ruta/PNOA_2025_437_4573.laz /tmp/calzada.npz
python Arte/Calzada/estimacion.py /tmp/calzada.npz
node Herramientas/losas.mjs --calzada
node Herramientas/losas.mjs --los-fueros
npm --prefix PrototipoWeb run build
MESA=1 python Pruebas/calzada.py MiEnsayo
```

La textura de árido de 512 × 512 representa 1,82 × 1,82 m. Colores de 8 bits en sRGB y canales de relieve y rugosidad en gris lineal. Relieve aparente de 3,6 mm. El material de BA02 se comparte con [la transición de Los Fueros](../Precision/Fueros/Tono/). Tanto el contraste de color como el tamaño de grano del dibujo son provisionales.

© OpenStreetMap contributors · ODbL 1.0. Dirección General del Catastro · 40227 · producto sin carácter oficial. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · IGN · PNOA MA 2023 y ortofoto expedita 2025 · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.
