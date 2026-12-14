# Calle de la Barbacana · Borde de poniente

[Abrir el visor interactivo](Visor.html) · [Planta y ortofoto](Barbacana.png) · [Tres secciones](Secciones.png) · [Líneas 3D](roturas.json) · [Validación de la malla](Validacion_integracion.json)

**La diferencia de cota es real.** En los 21 m centrales estudiados, la plataforma de poniente está de 10,03 a 10,18 m por encima del eje de la calle. El vuelo muestra una cara muy próxima a un plano vertical. La geometría es compatible con un muro sobre una base irregular. El material, la función estructural, la forma del pie y la naturaleza de la banda superior quedan pendientes de inspección terrestre.

La incidencia se detectó en juego. Las capturas [desde la calle](../../../Pruebas/Web/Barbacana.jpg) y [frente al borde](../../../Pruebas/Web/Barbacana_frente.jpg) permiten revisar el resultado provisional. Una malla regular de medio metro llevaba parte del desnivel hacia la calle. La prueba de integración conserva la calzada y sustituye una franja de 105 m² por una superficie triangulada con aristas explícitas.

## Cómo leer el visor

[Visor.html](Visor.html) funciona sin servidor y contiene la ortofoto, 1.907 retornos de la franja, 29 secciones y dos superficies. Usar el deslizador o las flechas de teclado. La línea blanca transversal se mueve sobre la planta. Las casillas muestran u ocultan las clases de la nube, la malla regular, la superficie con el parche y los intervalos de inspección. El cursor sobre los puntos indica la cota y su posición. La línea blanca discontinua sigue la calle y la trama naranja señala el área de conflicto catastral. En la sección se mira hacia el norte, con poniente a la izquierda.

Las 22 primeras secciones delimitan la propuesta. Las siete últimas permiten estudiar la continuación aparente hacia el norte, donde la presencia de Parte_0585 impide interpretar la geometría con la misma confianza. Las curvas del visor se muestrean cada centímetro transversal. Ese paso sirve para dibujar la malla y carece de valor como precisión topográfica.

## Datos observados

- [PNOA MA del IGN](../../Referencias/IGN/PNOA_2023_07_25cm.jpg), paso de 0,25 m. La [consulta en el centro de la Barbacana](https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetFeatureInfo&LAYERS=OI.MosaicElement&QUERY_LAYERS=OI.MosaicElement&STYLES=&CRS=EPSG:25830&BBOX=436500,4571300,438000,4572800&WIDTH=3000&HEIGHT=3000&FORMAT=image/png&INFO_FORMAT=application/json&I=1536&J=1422) devolvió [julio de 2023](PNOA_ficha.json). Se distingue una franja clara al oeste de una calzada en sombra. Hay una copa de árbol junto al extremo norte. La vista cenital deja oculta la cara vertical.
- [LiDAR 2025, tesela 437-4573](../Teselas_2025.json), pasada 7531, 13 de septiembre de 2025. En el recorte de [Observaciones.csv](Observaciones.csv), el ángulo de escaneo varía entre 13,31° y 14,50°. Se consultó una sola pasada. La geometría oculta al sensor y los cambios de los dos años posteriores a la ortofoto limitan la inferencia.
- La [clasificación automática inicial NPC01](../LEEME.md) asigna al frente 9 retornos sin clasificar, 6 de suelo y 82 de vegetación de los 97 evaluados. En la cara, la mediana de (infrarrojo próximo − rojo) / (infrarrojo próximo + rojo) es 0,226. En 115 retornos de copa de referencia es 0,521. Se usaron los canales de color del LAS. La diferencia y la estrecha alineación geométrica aconsejan revisar la etiqueta de vegetación. Un índice espectral por sí solo tampoco identifica piedra, mampostería, roca, revoco o vegetación en sombra.
- El plano alto aporta 241 puntos, 143 de clase suelo. La banda superior concentra 75 puntos de clases 4 y 5 sobre una línea a cota 987,72–988,11 m. En la propuesta queda entre 1,61 y 1,99 m sobre la plataforma. Una barandilla, un remate macizo y otros objetos producirían geometrías distintas. Se conserva solo la referencia.
- [Eje OSM 32451172](../../../BaseOriginal/Base_Sepulveda/Calles_OSM.json) y [huellas INSPIRE 40227 de Catastro](../../../BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json). El eje representa la calle en planta, con posición aproximada. Los anillos de la parte norte requieren verificar el contacto entre muro y edificio.

## Cómo usar las líneas de rotura

[roturas.json](roturas.json) conserva las 29 secciones y [Secciones.csv](Secciones.csv) resume sus cotas. En JSON cada punto es [X,Y,Z] de Blender en metros, con origen E 437250, N 4572050 y cota 900 m en EPSG 25830. Para Three.js se transforma a [X,Z,−Y]. El CSV de secciones usa cotas absolutas. Las coordenadas de las observaciones y del control usan Z local.

La variable `s` mide desde el primer vértice de Calle de la Barbacana en dirección al Azogue. `s_inicio` acumula también Plaza del Trigo y Plaza de España. La referencia auxiliar es O = (23,75, 26,75) y el vector unitario T apunta hacia (9,50, 51,75). N = (−Ty, Tx) apunta al plano alto. En planta, P = O + u·T + W·N. El valor de `u` aumenta de sur a norte en pasos de 1 m. Las secciones cortan el eje en oblicuo y por eso sus intervalos en `s` difieren ligeramente del metro.

| Línea | Cotas absolutas en las 22 secciones | Cómo se obtuvo | Confianza local |
|---|---:|---|---|
| `eje` | 975,881–976,176 m | Mediana de suelo a ±0,75 m del centro de la calle en la sección | Referencia de calzada |
| `pie` | 975,927–976,509 m | Tres apoyos bajos de clase suelo más cercanos al frente, dentro de 0,44 m de desnivel del eje | 11 medias y 11 bajas |
| `arranque` | 978,043–980,384 m | Mediana de hasta tres de los retornos bajos próximos al plano de la cara. Puede faltar apoyo bajo ellos | 22 bajas |
| `coronacion` | 986,023–986,235 m | Proyección de la mediana de plataforma sobre el plano ajustado | 21 altas y 1 media |
| `banda` | 987,841–988,044 m | Mediana de la banda elevada en posición y cota. Se omite en la malla | 22 medias para la posición aproximada |

Cada ventana longitudinal abarca ±1,10 m y comparte observaciones con las vecinas. Los recuentos por sección indican el apoyo en la ventana. Los campos `intervalos` dan márgenes de inspección en W y Z local. Combinan dispersión o espacio oculto con márgenes operativos de 0,25 m y 0,10 m. Estos últimos se inspiran en las [especificaciones de la nube](https://pnoa.ign.es/web/portal/pnoa-lidar/especificaciones-tecnicas). No constituyen intervalos de confianza estadísticos, límites garantizados ni una verificación de exactitud local.

El plano de trabajo usa todos los puntos entre cotas 980,40 y 985,80 m a menos de 1,50 m de la referencia transversal. Se ajustó W por mínimos cuadrados con pérdida robusta, independientemente de la clase. La [ficha de control](Control.json) ofrece los coeficientes para la expresión W = a + b·(u − 11,25) + c·(Z local − 83,2). En la zona previa al primer cruce con Parte_0585, 94 de 97 retornos quedan a 0,25 m o menos en W. Los datos no permiten resolver con fiabilidad una inclinación pequeña de la cara.

## Comparación con el parche del juego

El [parche Borde.json](../../Nube/Borde.json) sustituye 420 celdas de la malla de [suelo de 2025](../../Nube/suelo2025.json). Solo se conectan pares consecutivos con `integrar=true`, desde u=0,50 a 21,50 m. El enlace superior se toma en W=2,40 m. El inferior queda a 0,25 m hacia la calle respecto al pie observado. La sustitución mantiene 1,20 m de separación mínima respecto al eje. El contorno de celdas queda a 0,27 m de Parte_0585 y la franja central hasta la banda a 1,065 m.

**Revisión del arranque.** La primera versión de 358 caras tenía una única transición desde el pie al frente superior. Se mantiene en [Borde_referencia.json](../../Geometria/Barbacana/Borde_referencia.json). La segunda, de 598 caras, añade secciones a distinta altura y regulariza la variación longitudinal con los retornos bajos del mismo vuelo. Permanecen idénticos los 274 triángulos de calzada y enlace. Entre los 61 retornos del contacto inferior, el p95 de distancia a la malla baja de 23,9 cm a 18,1 cm y el de la inclinación longitudinal del arranque desciende de 24,56° a 11,60°. Al reservar siete bandas se obtienen 24,8 cm de p95 sobre la porción ajustada. Es sensibilidad al ajuste. Falta medir a pie de calle disposición y material. [Coeficientes y restricciones](../../Geometria/Barbacana/control_arranque.json).

La tabla recoge distancia espacial absoluta al triángulo más cercano en metros. Se contrastaron tanto el parche como la malla exterior que se conserva. Los grupos inferiores se seleccionaron por posición, altura y clase. La cota del plano alto se seleccionó por altura y posición. La cara se seleccionó solo por geometría.

| Grupo | Retornos | Malla original, mediana / p95 | Malla integrada, mediana / p95 | Cambios a peor de más de 10 cm |
|---|---:|---:|---:|---:|
| Cara central | 95 | 0,317 / 1,061 | 0,074 / 0,186 | 1 |
| Suelo de calle | 502 | 0,015 / 0,048 | 0,015 / 0,048 | 2 |
| Plataforma alta | 232 | 0,014 / 0,273 | 0,012 / 0,042 | 0 |
| Contacto inferior, clases 1 y 2 | 61 | 0,100 / 0,270 | 0,063 / 0,181 | 5 |
| Extremos de la cara | 2 | 0,310 / 0,385 | 0,184 / 0,217 | 0 |

Los 95 retornos de la cara central proceden del mismo vuelo que el ajuste. En una segunda prueba se excluyeron sucesivamente siete franjas de 3 m, se estimó el plano con los puntos restantes y se midió cada franja reservada. La mediana resultante fue 0,075 m y el p95 de 0,188 m. Las tablas de [distancia por punto](Distancias.csv) y [contraste interno](Contraste.json) conservan el resultado. La prueba permite detectar ajustes inestables. La exactitud absoluta requiere otro levantamiento.

### Extremos, control de continuidad y juego

1. **Interior.** Se verificaron 421 cortes a intervalos de 5 cm, desde el lado de la calzada hacia el plano alto. En los 5,50 m de ancho analizados, la mayor bajada acumulada desde un máximo previo fue 0,102 m en el modelo integrado. La malla regular alcanzaba 0,248 m y presentaba retrocesos mayores de 0,15 m en 15 cortes. En el modelo integrado todos quedaron por debajo del umbral. Esta prueba evalúa picos transversales. La irregularidad longitudinal del pie sigue siendo provisional.
2. **Empalmes.** Dentro del contorno del parche, el mayor desvío transversal respecto al plano de trabajo en las cotas 980,60, 983,20 y 985,60 m alcanza 0,183 m al sur y 0,415 m al norte. Hacia el norte, el desvío a cota 983,20 m puede alcanzar 0,649 m una vez fuera del parche. Solo hay un retorno de cara en cada extremo. Se mantiene la transición a la malla regular y se reserva el tramo de Parte_0585 para campo. Las once caras de enlace con inclinación superior a 45° están en los extremos. Conviene tratarlas visualmente por pendiente para evitar bandas de textura de suelo en caras casi verticales.
3. **Topología.** [Validación de integración](Validacion_integracion.json). Los 598 triángulos tienen proyección horizontal positiva. La unión cubre 105 m², con 140 aristas exteriores coincidentes en altura y sin aristas interiores abiertas, duplicados ni cruce catastral.
4. **Movimiento.** [Prueba del código web](Prueba_web.json). En Node se ejecutaron los módulos de terreno y movimiento del prototipo. Se verificaron 67.452 posiciones baricéntricas y 43.173 consultas interiores a celdas para los tres empalmes de la malla, incluido el pie de 0584 y el recorte de 0530B. La mayor discrepancia vertical por precisión de coma flotante fue de 0,0037 mm. No se hallaron huecos. Para Elvira y para la mula hubo 902 intentos transversales por cuerpo, sin pasar de un plano a otro, y 920 avances sobre el eje por cuerpo, sin bloqueo. Se probaron ambos sentidos. Esta comprobación geométrica es independiente de las capturas del juego y del rendimiento de renderizado.
5. **Visor de medición.** [Prueba en Chromium](Prueba_visor.json). Se recorrieron las 29 secciones en anchuras de 1.440 y 390 píxeles, incluidos teclado, filtros y márgenes de inspección. La navegación a rutas locales estaba restringida en la máquina de prueba. Se cargó el HTML autocontenido en memoria, con el navegador sin conexión.

### Comprobación adicional fuera del parche

En la línea de fachada de Parte_0585 se localizó otro pico, a 1,31 m del vértice (9,32, 55,09) en dirección al (13,42, 47,34). El eje de calle queda separado de la incidencia. En la matriz de referencia con SHA-256 `b2fa9439…`, el vértice interior a la huella X=9,50 Y=53,50, de Z local 83,41 m, participaba en un triángulo que asomaba al exterior. El [control de fachada](Control_0585.json) conserva tres lecturas de la malla, la de referencia, la variación calculada y la versión encontrada al ejecutar la prueba.

Se probó en memoria variar únicamente el vértice interior, que queda 0,584 m dentro de la huella. La alternativa de Z local 75,98 m promedia los dos vecinos bajos, 76,02 y 75,94 m. En 878 muestras de la arista cada centímetro incluyendo ambos extremos, el máximo pasa de 76,973 a 76,027 m. A 5 cm hacia la calle, pasa de 76,385 a 76,013 m. En las trazas a 10, 20, 30 y 50 cm se conserva cada una de las muestras. La versión integrada del suelo, con SHA-256 `2854263d…`, incorpora esta corrección en el encuentro de la malla con una extrusión. Se volvió a comprobar la geometría y los controles de movimiento. El visor conserva exactamente los mismos perfiles. La cota real bajo el edificio queda sin medir.

## Reproducción

Ejecutar en una copia de esta carpeta y conservar las rutas relativas de los datos. Se necesitan Python 3.11 o posterior, numpy, scipy, shapely 2, laspy con lazrs, matplotlib y Pillow. La prueba del visor emplea Playwright y Chromium. La prueba de movimiento emplea Node 24. Los programas regeneran sus informes dentro de esta carpeta. El fichero LAZ se recupera mediante [las instrucciones del área de precisión](../LEEME.md).

```bash
python medir_borde.py ../originales/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz
python contraste.py
python ../../Nube/borde.py
python comprobar_borde.py
python fachada_0585.py
python laminas.py
python visor.py
python prueba_visor.py
node prueba_web.mjs
```

La reconstrucción del parche la realiza [borde.py](../../Nube/borde.py) en el proyecto principal. Las pruebas de esta carpeta leen el parche exportado. Los informes identifican las versiones de sus entradas por SHA-256. Los datos de observaciones se redondean a milímetros para facilitar su intercambio.

## Procedencia

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es y PNOA MA 2023 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Adaptaciones mediante filtrado, cambio de sistema local, ajuste de planos, perfiles, recorte de visualización y malla. Huellas derivadas de la Dirección General del Catastro, INSPIRE Buildings 40227, sin carácter oficial. Eje © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Ver las [condiciones de uso de la nube](../LEEME.md) y [fuentes del proyecto](../../../Docs/Fuentes.md) antes de redistribuir o explotar comercialmente.
