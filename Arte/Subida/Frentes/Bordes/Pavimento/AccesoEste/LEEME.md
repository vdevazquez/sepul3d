# La entrada oriental de El Salvador

**Revisión del 14 de diciembre de 2026 · plano de guardado 8.** [Abrir el cotejo de las capturas](Cotejo.html) y mover la división entre los dos estados. Las tres primeras parejas mantienen la postura de la cámara entre versiones. La cuarta muestra el mismo cuerpo de Blender con colores de estudio y con el material de la iglesia.

[![Vista diagonal de los seis frentes junto al ábside](Vistas/Diagonal_integrado.png)](Cotejo.html)

Se han integrado los seis frentes que se distinguen en la aproximación al pórtico, el apoyo exterior, el volumen de colisión y la recuperación de las partidas anteriores. La iglesia permanece cerrada. El pie de la reja y el interior de la galería requieren una medición local. La diferencia de 41 cm entre el último canto y el arranque del hierro en el modelo actual **no es una medida del lugar**. El [diagnóstico de la reja](Reja.md) queda separado.

Este acceso es distinto del tramo ancho que llega a la explanada y del empedrado curvo con canal central. Las seis piezas no representan la escalera completa de la Subida.

## Archivos y estado

| Archivo | Función |
|---|---|
| [Malla de piedra](../../../../Levante_ensayo.glb) y [ficha de control](../../../../Levante_ensayo.json) | Lote activo sobre las partes 0394 y 0396, sin sustituir ninguna de ellas. Blender 4.3.2. 40 vértices de construcción, 152 en glTF por las costuras de normales, UV y color, 76 triángulos, una primitiva y 11.240 bytes. El error de posición tras reimportar es nulo en la precisión de la malla. |
| [Rasante](Rasante_estudio.json) y [encaje bajo el primer canto](Encaje_estudio.json) | Dos fragmentos del terreno activos a pesar del nombre de estudio. Ocupan 138 y 3 celdas de 0,5 m de lado. Se conservan las coordenadas y cotas de borde. |
| [Seis prismas](Prismas_estudio.json) | Obstáculos del plano activo, con cota local inferior y superior por pieza. No se habilita tránsito hasta la reja. |
| [Reserva](Reserva_estudio.json) y [lugares de recuperación](Sitios_levante.json) | Volumen excluido al abrir planos viejos y candidatos a recuperar posiciones. No se dibujan. |
| [Blender](Apoyo_levante.blend), [glTF de contraste](Apoyo_levante.glb) y [montaje](Montaje.json) | Prueba aislada. Las superficies azules permiten ver cómo se unieron los perfiles sin medir el fondo de cada huella. En el montaje aislado se pasa de 40.672 a 40.700 triángulos de terreno. Se conservan las 576 aristas de su perímetro. |
| [Óptica](../OpticaPuertas/ESTUDIO.md) y [visor original](../OpticaPuertas/Visor.html) | Hito previo a la activación. La puerta de poniente y el estudio de ambas rejas continúan fuera del catálogo de juego. |

La orientación de la arista de la fachada y las plantas proceden de INSPIRE Edificios. Para calcular coordenadas ETRS89 / UTM 30N, EPSG 25830, se suman 437.250 a X y 4.572.050 a Y. La altitud se obtiene sumando 900 a Z. Todas las distancias son metros. El origen del portal oriental coincide con el centro de referencia de la fachada antigua, aproximadamente X −76,195 e Y 42,700. El eje s recorre el vano hacia el norte en dirección (0,16520, 0,98626), y e sale de la fachada hacia el este en dirección (0,98626, −0,16520). Ambas medidas son locales al portal e independientes de la distancia recorrida por la calle.

## Por qué aparecía una cuña gris

Se prolongaron dos rayos de las capturas originales hasta la superficie. En la zona sin ecos LiDAR próximos, el algoritmo anterior recurría al MDT05. La interpolación de esa cuadrícula de 5 m llegaba al borde de la iglesia, donde se mezclaban cotas de apoyos distintos.

| Cámara y píxel de la copia inicial | Coordenadas XY | Distancia al eco de suelo más próximo | Peso interpolado del MDT05 | Z inicial → ajustada |
|---|---:|---:|---:|---:|
| Fin de la Subida · PI47 (478, 273) | −75,114 · 45,649 | 3,26 m | 95,56 % | 109,592 → 108,899 m |
| Explanada · Levante (650, 461) | −75,440 · 45,569 | 3,44 m | 99,80 % | 109,614 → 108,914 m |

El [control de rasante](Control_levante.json) usa el vuelo de 13/9/2025, pasada 7531 del bloque 437-4573. El plano exterior proviene de una regresión robusta de 62 ecos de clase 2, entre ellos 51 de retorno simple. Se tomaron en s de −1,8 a 2,5 y e de 2,4 a 5,5 m. En esa banda Z = 108,812824 − 0,076481 × (e − 2,4). El error absoluto mediano es 2,4 cm y el percentil 95, 6,6 cm.

Detrás del borde exterior se extrapola una pendiente de −4,74 % leída sobre siete ecos del costado sur, enlazada a la cota de la banda anterior. Se interpola gradualmente hasta las celdas de apoyo y se limita la transición bajo la iglesia. El ajuste solo baja nodos donde el terreno anterior sobresale de la estimación. De 168 vértices en la primera zona, cambian 110. El nodo cambiado más próximo a un eco de clase 2 queda a 1,66 m. No se modifica ninguna celda que contenga un retorno de suelo.

En una cuadrícula de comprobación de 2,5 cm se delimitaron 6,345 m² exteriores con cambio de altura y espacio para el cuerpo de Elvira. La pendiente mediana de esa superficie pasa de 23,94° a 4,37° y el P95 de 34,56° a 20,55°. La variación conserva la inclinación medida ante los frentes. La zona posterior carece de apoyos directos y es una estimación. El pavimento de la explanada sigue siendo un material de prueba.

### Sensibilidad y contraste independiente

* En siete estaciones, repetir el ajuste solo con retornos simples altera las alturas hasta 9,9 mm. Al quitar los cuatro ecos más próximos al pie, el máximo es 4,7 mm. Si se omite cada una de las seis bandas, el máximo sube a 15,0 mm.
* La elección de cómo prolongar el terreno en la parte oculta influye mucho más. Prescindir de la pendiente posterior cambia hasta 10,1 cm. Extender la pendiente de la banda principal en toda la profundidad cambia hasta 6,2 cm. Estos márgenes reflejan la sensibilidad del método.
* El contacto aparente con el costado se comprueba en las fotografías 25 y 28, con 16 referencias de borde leídas en cada una. En 31 estaciones y 14 variantes de cámara mejoran 842 de 868 comparaciones. Son mediciones correlacionadas. Al tomar la mediana de los errores medianos por variante, la diferencia en la foto 25 pasa de 20,63 a 3,67 px y en la 28 de 16,75 a 2,70 px. Ambas se normalizan a 960 px de ancho. En la óptica común los errores medianos de altura estimada pasan de 37 a 9 cm y de 38 a 8 cm. La foto de 2010 aporta un límite de oclusión. El suelo original sobrepasaba ese límite en 235 de las 235 muestras proyectadas de 12 variantes. El suelo ajustado no lo sobrepasa en ninguna.
* El [segundo encaje](Control_encaje.json) elimina un afloramiento local de 0,0472 m² de terreno sobre la primera huella. Se toman 213.527 muestras separadas 3 mm. El máximo cambia de 25,0 mm de intrusión a 2,0 mm por debajo del plano de apoyo. Este fragmento se limita a tres celdas sin ecos de suelo y disjuntas de la rasante principal.

## Límites del modelo de piedra

Las seis tabicas se apoyan en el [cálculo de los frentes visibles](../OpticaPuertas/Geometria.json). La profundidad y los extremos se reconstruyen a partir de fotografías de 2012, con contraste de 2010 y 2017. El giro y el tamaño de la planta dependen de cómo se identifiquen las jambas de la envolvente catastral. La suma de alturas no intervino en el recuento. El ancho, los fondos ocultos, el color y el desgaste requieren comprobación sobre el terreno.

Los prismas ocupan 8,268 m². El fondo no llega al muro y quedan 23,1 cm de separación en la proyección de la parte posterior. El estrechamiento lateral más relevante mide 41,4 cm, por debajo de los 55 cm de diámetro de la cápsula del personaje. Se ha identificado una bolsa de 2,013 m² entre pared y escalera. Dentro de ella 0,407 m² podrían admitir el centro de Elvira, pero están aislados. La envolvente de recuperación abarca 10,282 m² para evitar iniciar allí una partida antigua. No se ha añadido piedra a esa franja.

## Marcha, cámara y visibilidad

Se utilizaron el eje de la [Subida](https://www.openstreetmap.org/way/292662915) y la porción contigua del [acceso exterior](https://www.openstreetmap.org/way/222653974). La [serie de marcha](Marcha.json) compara cuatro montajes, con y sin la intervención de la rasante y con y sin el cuerpo de piedra. Para cada uno se ensayaron los dos sentidos de ambos recorridos y tres opciones de cámara. Son 48 recorridos con 139.596 pasos de simulación en total. La [repetición con el código activo](Marcha_activa.json) añade 12 recorridos sin sustituciones en memoria e idénticos a la variante aprobada.

Todas las marchas llegaron al final. La traza de posición del jugador coincide en los cuatro montajes. Solo cambia el encuadre de tercera persona al acercarse al pórtico. En las posiciones de cámara muestreadas la separación máxima entre versiones es 25,7 cm hacia la iglesia y 18,3 cm de regreso. El punto más cercano del eje de marcha al volumen nuevo queda a 45,2 cm del borde, con radio de colisión de 27,5 cm.

También se intentó atravesar la pieza desde 480 posiciones de arranque válidas en la prueba. Sin los obstáculos, 317 intentos penetraban en el volumen futuro y 10 llegaban a la bolsa trasera. Con el cierre activo ninguno de los 480 llega a uno u otro sitio. Se mantiene la salida a la explanada.

El [control de visibilidad](Visibilidad.json) representa a profundidad mínima el terreno, el templo, el pretil y la escalera en 17 posiciones. En la última zancada aparecen 5.592 de los 5.809 píxeles potenciales de las caras verticales. El suelo oculta los 217 restantes de la primera. Ni el hastial ni el pretil tapan esas caras. El área gris del sector de prueba pasa de 5.799 a 1.840 píxeles. Esta comprobación geométrica excluye a los transeúntes y a la vegetación. Las capturas de navegador tienen la vegetación activada.

### Vistas del prototipo a 1,65 m

[Control de Three.js](Vistas_integrado.json). Chromium con WebGL mediante SwiftShader. El juego cargó 45 modelos. La malla de levante presenta sus 152 valores de oclusión. Las capturas tienen 1024 × 576 píxeles y 56° de campo vertical.

| Vista completa | Llamadas de dibujo | Triángulos visibles enviados | Tiempo de ese dibujo |
|---|---:|---:|---:|
| [Última zancada](Vistas/PI47_integrado.png) | 142 | 135.773 | 907 ms |
| [Explanada](Vistas/Levante_integrado.png) | 94 | 59.963 | 1.123 ms |
| [Reja](Vistas/Reja_E_integrado.png) | 87 | 59.623 | 161 ms |
| [Diagonal](Vistas/Diagonal_integrado.png) | 114 | 61.799 | 456 ms |
| [Tangente](Vistas/Tangente_integrado.png) | 75 | 29.227 | 480 ms |

Es una medición puntual por vista, con `gl.finish()` y renderizado por CPU en un servidor compartido. Puede incluir calentamiento y compilación. No estima la cadencia estable en una GPU de juego ni mide el rendimiento de Unreal.

El [visor enlazado](Cotejo.html) y la copia autónoma `Levante.html` pasaron [32 controles](Control_visor.json) en Chromium. Se ensayaron cuatro comparaciones en cada formato y cuatro anchos entre 320 y 1320 píxeles. Se comprobó la resolución de los PNG, la respuesta del deslizador, las teclas de flecha, los botones y la ausencia de desbordamiento horizontal. La prueba entrega los archivos en memoria, con cero solicitudes exteriores. El navegador de pruebas deshabilita el protocolo `file`. Queda pendiente verificar la apertura por doble clic en el navegador de destino.

## Continuidad de Los dos sacos

El [módulo de recuperación](../../../../../../PrototipoWeb/recuperarLevante.js) respeta el estado narrativo al abrir un laboratorio de un plano antiguo. Prueba lugares fuera de la fábrica y separados de los escalones hasta dar con una combinación válida. Hay 148 candidatos para Elvira y 141 para la mula. Cada candidato se ha comprobado con 48 cm de salida hacia el exterior. Se ensaya también la orientación del animal. La longitud de cuerda entre centros se limita a 1,84–3,10 m, y la separación mínima de dos centros sueltos durante el rescate es de 0,845 m. Se acepta 0,000000001 m de tolerancia numérica en esos tres límites para que la conversión a centímetros no cambie la decisión.

| Prueba | Casos | Resultado |
|---|---:|---|
| [Guardados junto al pórtico](Reanudacion.json) | 21.899 con corrección y 4.564 sin ella | Sin fallos de ajuste. 119 se reabrieron además con la clase World. |
| [Guardados con ambos actores sobre obstáculos nuevos en distintos lugares](Mixtas.json) | 11.336 con corrección | Cero fallos. Cero discrepancias en el destino de la posición remota frente al tratamiento individual. |
| [Estados de la misión](Reapertura.json) | 976 migraciones y 976 relecturas | Se conservan el diario, el estado completo del relato, las dos ubicaciones de los sacos, el rastro y los efectos sobre el pueblo. La segunda apertura no cambia otra vez la posición de los actores. |

En el primer ensayo de mezclas se encontraron 1.780 casos fallidos y 3.608 diferencias frente a la posición remota calculada por separado. La versión activa resuelve primero el obstáculo lejano con el tratamiento de su lugar cuando la mula está suelta y la distancia supera 8 m. Se añadió el caso del animal con el cuerpo libre y el hocico sobre la geometría nueva. La serie de mezcla incluye posiciones en el cierre de la Subida, Los Fueros, jambas, mobiliario y España 19. Son casos sintéticos con ubicaciones forzadas para verificar el rescate. No autorizan a conducir la mula por las escaleras.

En la tercera prueba se utilizaron las [nueve partidas de prueba de la misión](../../../../../../Pruebas/Mision/Partidas) y dos cargas dobles obtenidas ejecutando las acciones de los personajes. Se cambian las posiciones en memoria para reproducir los problemas del plano, sin leer partidas personales. Se incluyen 448 mezclas en dos lugares, 488 rastros de llegada, 96 estados con un saco a lomos y 160 con dos. Los resultados cubren 640 estados abiertos y 112 de cada resolución, pública, privada y silencio. Esta verificación complementaria no se suma a la anterior como casos independientes.

En el [HTML H05](Menu_web.json) se ejercitaron los controles reales del mapa y de Ajustes en un perfil desechable. Se admitió el cambio de capa en un lugar libre y se rechazó en seis casos. Se probaron el centro en el volumen, una posición en la bolsa, el hocico con el cuerpo libre, la cuerda con ambos centros libres, la mula cargada y el par mixto. En los siete casos se recuperó una copia manual antigua, se verificó el autoguardado y se volvió a guardar y recuperar la copia manual. Las coordenadas y el giro coinciden con los del control de Node. La importación JSON por el selector del navegador conservó un saco en el horno y otro en la mula, con el ramal tomado. La prueba se realizó en el modo de control determinista del prototipo con respuesta en memoria, sin servidor ni navegación exterior.

El lote de intercambio para Unreal expresa planta en orden norte, este y en centímetros. Contiene 15.411 pares de posiciones y 96 mezclas seleccionadas de las series principales. Las pruebas de código compartido y geometría no equivalen a ejecutar una versión jugable de Unreal Engine.

## Reproducción

Trabajar sobre una copia del proyecto, desde este directorio. Se usan Python 3.12, NumPy, SciPy, Shapely 2, laspy con descompresor LAZ, Pillow, Playwright con Chromium, un compilador C++17, Node 24 y Blender 4.3.2. Los controles de visor y misión funcionan con las capturas y las partidas de referencia incluidas. Para recalcular el ajuste completo se requiere el bloque LAZ original. La opción `--guardar` de los generadores de malla y apoyos escribe archivos que consume el juego.

```sh
python -B ../extraer_ampliado.py /ruta/437-4573.laz /ruta/nube.npy
python -B retal.py /ruta/nube.npy --guardar
python -B encaje.py /ruta/nube.npy --guardar
python -B barrera.py /ruta/nube.npy --guardar
python -B sitios.py --guardar
python -B evaluar.py /ruta/nube.npy --guardar
blender -b --factory-startup -t 1 --python-exit-code 1 --python montaje.py
blender -b --factory-startup -t 1 --python-exit-code 1 --python lote.py
node marcha.mjs --contrastar
node reanudacion.mjs --guardar --ue /ruta/levante.txt
node mixtas.mjs --guardar --ue /ruta/levante_mixto.txt
node reapertura.mjs --guardar
python -B visibilidad.py --guardar
python -B camara.py --modo integrado
python -B menu_web.py /ruta/JuegoH05.html --guardar
python -B portatil.py /ruta/Levante.html
python -B ver_visor.py /ruta/Levante.html --guardar
```

La primera orden de Blender abre una copia de la [prueba previa](../OpticaPuertas/Levante_seis.blend). La segunda escribe la variante `Levante_estudio` en esta carpeta. Para producir el lote exterior activo se empleó `-- --activar` al final de la segunda orden. La exportación no modifica la malla de la iglesia ni las dos rejas. Si se cambian las mallas activas hay que regenerar el catálogo, la iluminación y el ensamblado web del proyecto antes de contrastar las capturas. Las huellas corresponden a los archivos medidos en este hito.

## Fuentes y licencias

La geometría deriva de medidas de las fotos 25 y 28 de Rowanwindwhistler, de 2012, y de los contrastes con la 4 de Wamba Wambez, de 2010, ambas autorías bajo CC BY-SA 3.0, y la 41 de Borjaanimal, de 2017, bajo CC BY-SA 4.0. La adaptación numérica y la pieza derivada se ofrecen bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Los [créditos y enlaces originales](../OpticaPuertas/LICENCIAS.md) y la [tabla de procedencia](../OpticaPuertas/Fuentes.csv) identifican cada fotografía. No se han usado fotos privadas, material NC, cartografía CTU ni texturas extraídas de esas fuentes.

Obra derivada de [LiDAR-PNOA-cob3 2022–2025](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462) CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. El MDT05 original se usa para reproducir el estado anterior. Dirección General del Catastro, INSPIRE Edificios, municipio 40227, partes 0394, 0395 y 0396. Ajuste artístico sin valor catastral. Ejes © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Los créditos adicionales de la comprobación de 2018 figuran en [Reja.md](Reja.md).
