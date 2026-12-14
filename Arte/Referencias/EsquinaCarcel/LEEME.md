# La esquina de la Cárcel

[Comparar en el navegador](Contraste.html) · [Fechas, fuentes y discrepancias](Cotejo.md) · [Vista exterior publicada](Vistas/Oblicua_H.png) · [Lateral desde la calle](Vistas/Lateral_H.png)

**Alcance del montaje H.** La parte catastral 0542 enlaza la fachada principal de la antigua Cárcel del Concejo con la plaza de España. El modelo añade la cubierta baja, el reloj de sol restaurado en 2026 y el equipamiento de pared en la esquina. La circunferencia de los torreones y la cubierta vecina 0541 se conservan. Se mantienen los tres contornos de edificios y las colisiones existentes. El ensayo carece de accesos interiores. La fiabilidad del alzado y las zonas traseras varía con la cobertura fotográfica y el vuelo.

| Pieza de uso en el montaje | Triángulos | Alcance |
|---|---:|---|
| [Encuentro](../Encuentro_ensayo.glb) · [Blender](../Encuentro_ensayo.blend) · [Manifiesto](../Encuentro_ensayo.json) | 21.866 | 0542/30, cubierta de 0542 y testero de Trigo 8 en 0747 y 0748. Seis primitivas, 1.960.696 bytes. |
| [Cárcel](../../Geometria/Carcel_ensayo.glb) | 34.964 | Paños 31 a 33 y 0541. Los primeros conservan canalones y reciben la misma piedra del lateral. |
| [Castillo](../../Geometria/Castillo_ensayo.glb) | 56.732 | Frente 29, ventanas, cables, torreones y Casa del Regidor. Conserva su propia caliza en los elementos altos. |

Los [tres GLB finales](Publicado.json) suman 113.562 triángulos. La primera solución sumaba 123.564. El lote Encuentro cambió de 25.028 a 21.866. Se conservaron los **10.996 triángulos del testero de Trigo 8** con el mismo orden dentro de cada cara. En el giro se sustituye el fondo modular por un paño continuo con coordenadas UV en metros. Las hileras de las variantes de ensayo quedan archivadas y no se montan por duplicado.

## Usar el comparador

Abrir [Contraste.html](Contraste.html) con las carpetas del proyecto. La barra, el arrastre o el toque ajustan la proporción. Se pueden invertir las vistas. El botón [Planta](Contraste.html#Cenital) compara el modelo con dos ortofotos y permite recorrer los 613 puntos mediante el control de selección y las flechas de teclado. El signo del error es la altura del primer impacto en el modelo menos la altura LiDAR. El botón de máxima diferencia localiza una de las tres anomalías del borde trasero. El control de cobertura marca zonas con escaso respaldo horizontal. Las escalas de ambas ortofotos se igualan en planta, sin rectificar manualmente elementos elevados que se proyectan fuera de su huella.

[Captura del comparador](Comparador.png) · [Captura de los puntos](Retornos.png) · [Prueba de navegación](Prueba.json)

| Vista | Qué cambia |
|---|---|
| A | [Primer Encuentro](Anterior/Encuentro.glb) con las [dos piezas contiguas de archivo](../../Geometria/Planeamiento/Control). El volumen catastral quedaba visto en el centro de la cubierta. |
| B | [Primer reloj y bajante revisada](Esquina_actual.blend). Se enlazan los canalones. La teja todavía no cubre toda la pieza. |
| C | [Cubierta continua](Esquina_cubierta.blend) con cinco pendientes. El borde grueso de la franja opaca ocultaba parte de la cornisa. |
| D y E | [Alero fino y material de caliza](Esquina_caliza.blend). El relieve de la junta resulta excesivo. En E el acabado se extiende a los paños de la Cárcel. La sombra en la base de 0542/29 pertenece al frente opuesto de la plaza. |
| F | [Junta enrasada](Esquina_clara.blend). Se atenúan el relieve y la variación de color. La propuesta y el lote de juego tienen igual contenido binario en el GLB. El nombre cambia en la cabecera. |
| G | Se rematan cuatro extremos de cable con 72 triángulos adicionales en el Castillo. Todos los demás se conservan. |
| H | Misma geometría de G. Se ajusta el contraste del material compartido. Las dos vistas H se han generado abriendo las tres piezas de producción con el nuevo mapa de color. |

La prueba se realizó en Blender 4.3.2 con la escena 03 del estudio, Cycles y seis muestras. Las cámaras de un mismo par coinciden. El ruido residual del render y los cambios de textura no indican cambios de volumen. En la vista completa de la fachada puede pasar inadvertido el gnomon. El [detalle del reloj](Contraste.html#Reloj) lo muestra. La forma del escudo, fisuras, juntas de sillería, colores y herrajes son interpretaciones de trabajo.

## Medición de las pendientes

**Marco espacial.** ETRS89 / UTM 30N, EPSG 25830, en metros. X = E − 437250, Y = N − 4572050, Z = H − 900. H es cota ortométrica. El glTF utiliza (X, Z, −Y). No se movieron las huellas de la base ni se sustituyeron elementos de 0541.

La [selección de 2025](Ajuste_542.json) contiene 762 retornos de todas las clases dentro de la parte 0542. Se distinguen 123 altos, a Z local de 90 m o más, y 26 bajos, a 87,49 m o menos. La franja intermedia aporta **613** retornos. Entran en el ajuste también las tres discrepancias más grandes.

El modelo de cinco planos asigna 236, 118, 180, 37 y 42 observaciones a pendientes de 36,73 %, 42,62 %, 25,50 %, 37,08 % y 31,78 %. Se comparó con una variante de cuatro planos. Antes de enlazar el canalón se reservaron en cinco turnos subconjuntos de celdas espaciales del mismo vuelo. Cada punto se coteja con el ajuste que lo excluye. La división en celdas de 2 m dio mediana y percentil 95 de 2,52 y 9,74 cm con cinco planos, frente a 2,62 y 10,65 cm con cuatro. La variante elegida representa el quiebro del extremo oriental, aunque en esa reserva presenta cinco residuos mayores de 25 cm y la de cuatro planos, cuatro. Las pruebas no equivalen a un levantamiento independiente.

La [superficie de producción](Perfiles_542D.json) conserva 484 puntos, 860 triángulos superiores y 106 aristas exteriores. Se añadieron 265 hileras con 392 tramos y cuatro líneas de encuentro. Su modulación es esquemática. Se ha reducido el grosor en el vuelo del alero y se ha recortado el perímetro contra las torres. Los disparos verticales en cuadrícula de 12,5 cm dentro de la huella dan 10.570 impactos, todos sobre el nuevo cuerpo y al menos 3,04 cm por encima de la tapa catastral.

### Calidad y límites

| Prueba | A | F y H |
|---|---:|---:|
| Superficie plana de partida expuesta en los puntos de ajuste | 531 | 0 |
| Mediana del error vertical absoluto | 80,60 cm | 3,39 cm |
| Percentil 95 | 147,66 cm | 10,50 cm |
| Máximo | 197,90 cm | 122,94 cm |
| A 25 cm o menos | 108 de 613 | 610 de 613 |
| A 10 cm o menos | 33 de 613 | 576 de 613 |

El [control de cubierta](Control_F.json) emplea las mallas exportadas, incluidas las piezas altas. [Publicado.json](Publicado.json) repite la medición sobre los tres GLB vigentes. Los tres puntos atípicos están próximos a X 24,47–25,12, Y −22,94 a −22,53 y Z 89,57–89,61 m. La ortofoto y la expedita no permiten distinguir con confianza chimenea, lucernario u otro cuerpo. Se conserva el plano continuo sin añadir un detalle supuesto.

La huella DGC mide 165,3569 m². En una cuadrícula de 10 cm se estiman 148,26 m² expuestos y 17,19 m² bajo el cuerpo alto. La suma difiere de la huella por discretización. En el área expuesta, 132,02 m² quedan a un metro o menos en horizontal de un retorno seleccionado, 11,12 m² entre uno y dos metros y 5,12 m² a más de dos. La separación máxima llega a 3,47 m en la parte visible y 4,80 m bajo el cuerpo alto. Los recortes en sombra se interpolan. La cobertura se calculó con el Castillo de la variante C, cuya parte alta no varía en las revisiones del alzado.

- La arista de contacto con 0541 se comprueba cada centímetro a ambos lados. En 688 pares de cortes se obtuvo mediana de 1,61 cm, percentil 95 de 9,56 cm y máximo de **16,00 cm**. El extremo oeste de la cubierta existente baja hasta Z 87,518 m, por debajo de la tapa base a 87,626 m. Se conserva el desnivel residual y se señala para inspección.
- En la esquina 30 y 29 se seleccionaron 21 retornos de alero por paño. La mediana vertical de 30 pasó de 10,09 cm en 15 impactos a 3,54 cm en 21. La de 29 pasó de 19,74 a 3,98 cm en 21 impactos por variante. La nueva distancia espacial mediana es 1,24 y 3,15 cm respectivamente. El eje del empalme queda aproximadamente en (39,656, −28,448, 87,800).
- El [control bajo los aleros](Uniones.json) lanza 204.799 rayos sobre cinco paños a 0°, 25° y 48°. En A, 8.237 quedan fuera del intervalo de comprobación. En C a G se obtuvieron cero. El criterio admite 21 cm de retranqueo y 46 cm de vuelo y no garantiza estanqueidad.
- El desarrollo de la [piedra enrasada](../../Luz/Caliza/Enrasada.json) usa periodo de 3 m, RGB lineal por 1,12 y 8 mm de relieve de iluminación. La comprobación de los 36 lados del paño recto dio una diferencia máxima de 0,000000367 m entre longitud en UV y en objeto. La pared conserva su geometría lisa. El contraste de H es visible entre las vistas G y H. El [mapa de la propuesta](../../Geometria/Planeamiento/Control/Enrasada.json) y el vigente comparten el relieve.

## Paso y alzado

El [control de perspectiva](Control.json) utiliza 27 apoyos del frente visible a resolución 600 × 301. Mediana 3,66 px, percentil 95 de 10,69 px y máximo 15,21 px. Se excluyó una referencia de suelo tapada, con 19,41 px de diferencia. La observación de 2016, los márgenes de focal y el contraste de la bajante están en el [informe de fuentes](Cotejo.md). Los datos no fijan con exactitud métrica las piezas del reloj ni los paneles.

La envolvente de 0542/30 presenta 74,87 m² de proyección con cobertura en la franja ensayada. Los seis perfiles entre 5 cm bajo el suelo y 2,10 m por encima contienen 351 disparos por altura. El suelo del ensayo sube de 77,190 a 77,861 m. El zócalo llega al menos 31,5 cm bajo esa superficie. El vértice más bajo que vuela más de 25 cm sobre la calle queda a 3,657 m de la rasante. No se ha añadido una colisión al farol ni a los carteles.

En la [prueba de visibilidad](Visibilidad.json) se compararon cinco encuadres con el resto de la escena estática idéntico. En Calle, con campo vertical de 56° y 1440 × 810, el paño del 7 ocupa el 22,88 % en A y el 22,91 % en G. Trigo 8 conserva el 19,97 %. Entre ambas versiones pasan al fondo sin contacto 1 píxel en Calle, 6 en I01 y 8 en V22. Los cambios se localizan en el perfil y salientes a Z superior a 80,94 m. La prueba tiene límite de distancia de 48 m. En 62 posiciones de ida y vuelta el mínimo hasta Encuentro bajó de 3,235 a 3,089 m. Para Cárcel y Castillo se mantienen 3,542 y 1,756 m. Estos muestreos comprueban la cámara estática. La prueba de movimiento continuo corresponde al ensayo jugable.

## Reproducción

Ejecutar en esta carpeta con Python 3, NumPy, SciPy, Shapely con triangulación de Delaunay restringida, laspy, lazrs, compilador C++17 y Blender 4.3.2. Se usan el archivo A guardado en [Anterior](Anterior), las variantes contiguas de [Planeamiento](../../Geometria/Planeamiento), la [malla de techos](../../Geometria/Techos/Casco_2025.glb), el [suelo](../../Nube/suelo2025.json), el [primer alzado](../Trigo7/LEEME.md) y la tesela que figura en [el registro de precisión](../../Precision/Teselas_2025.json).

```sh
norte=/ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz
python faldones.py "$norte"
python faldones.py "$norte" D
blender -t 1 -b --factory-startup --python-exit-code 1 --python modelo_esquina.py
for v in C D F
do
    VARIANTE="$v" blender -t 1 -b --factory-startup --python-exit-code 1 --python modelo_cubierta.py
done
python control.py "$norte"
for v in C D E F
do
    python control_cubierta.py "$norte" "$v"
done
python control_uniones.py
python visibilidad.py
python muestras.py "$norte"
blender -t 1 -b --factory-startup --python-exit-code 1 --python publicar.py
python integrado.py "$norte"
```

El primer control de publicación genera una copia temporal y exige igualdad de datos binarios con la propuesta. Para actualizar deliberadamente Encuentro en la carpeta superior se antepone `PUBLICAR=1` al comando de `publicar.py` y luego se repite `integrado.py`. El script de pendientes respeta el orden previo cuando la triangulación devuelta por GEOS solo permuta los mismos vértices, aristas y caras orientadas. Los [perfiles de C](Perfiles_542.json) y los [de F y H](Perfiles_542D.json) se verificaron de nuevo a partir del LAZ. Los cambios en la escena general o en el compilador pueden alterar las capturas y sus porcentajes de primer impacto.

Para reproducir vistas concretas, pasar los nombres de los PNG de [Vistas](Vistas) sin extensión. El script abre la escena 03 en memoria y la deja intacta en disco. La prueba local de la página requiere Playwright y Chromium.

```sh
MUESTRAS=6 blender -b ../../Geometria/Estudio_Sepulveda.blend -t 1 --python-exit-code 1 --python vistas_esquina.py -- Oblicua_A Oblicua_H Lateral_H
python prueba.py
```

**Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda**. [Condiciones](https://elpregonerodesepulveda.es/index.php/aviso-legal). [Fechas, atribuciones y límites de cada observación](Cotejo.md). Benjamín Núñez González, Wikimedia Commons, 02/07/2016, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Interpretación y comparaciones derivadas bajo la misma licencia. Obra derivada de PNOA MA 2023 CC BY 4.0 scne.es. Obra derivada de PNOA LiDAR, ortoimágenes expeditas, tercera cobertura 2025, CC BY 4.0 scne.es. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © Dirección General del Catastro, producto derivado sin carácter oficial. © OpenStreetMap contributors · ODbL 1.0.
