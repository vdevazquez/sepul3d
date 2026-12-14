# El Salvador · empedrado, ladera y pórtico

Comprobación del 14 de diciembre de 2026. La máscara de acabado ES01 y el tratamiento de la canaleta están activos en el prototipo web. El paño de la terraza y los dos estudios de las puertas se mantienen en archivos de contraste independientes. Todos los estudios conservan el suelo de producción. Las hipótesis de contención y acceso quedan fuera del tránsito.

## Material que se ve al subir

| Vista de juego en primera persona | Control |
|---|---|
| [PI26](Capturas/PI26_nativo.png) | Empieza a leerse la banda de piedra entre los paños laterales. |
| [PI36](Capturas/PI36_nativo.png) | La canaleta se desvía respecto al recorrido y el despiece sigue la pendiente. |
| [PI40](Capturas/PI40_nativo.png) y [PI42](Capturas/PI42_nativo.png) | El acabado se desvanece antes de perder los apoyos. |
| [PI44](Capturas/PI44_nativo.png), [PI46](Capturas/PI46_nativo.png) y [PI47](Capturas/PI47_nativo.png) | Desembarco, ábside y transición a la explanada. Las aristas sin medir siguen pendientes. |
| [PV45](Capturas/PV45_nativo.png), [PV42](Capturas/PV42_nativo.png) y [PV40](Capturas/PV40_nativo.png) | Comprobación en sentido descendente. |

Se capturaron diez vistas de la copia de juego AN3, 1024 × 576, cámara a 1,65 m y vegetación activa. [Prueba de Three.js](Prueba_Three_nativo.json) incluye el SHA-256 de la copia reproducida, las poses y el estado de sus 40 modelos. [Ensayo previo](Prueba_Three_estudio.json) conserva las siete poses de prueba con la primera transición. Estos fotogramas se calcularon en Chromium con SwiftShader. Su función es contrastar posiciones y cobertura. Los tiempos de este equipo sin GPU de juego no permiten predecir el rendimiento del ejecutable final.

[Secciones.png](Secciones.png) resume los perfiles de la calle. La progresiva S en metros parte del inicio del eje de la vía 292662915 de OpenStreetMap. Los desplazamientos transversales positivos van a la izquierda según se asciende. Las coordenadas locales restan 437250 m a la coordenada este, 4572050 m al norte y 900 m a la cota. Sistema ETRS89 / UTM zona 30N, EPSG 25830. La progresiva horizontal no acumula la longitud inclinada.

### Qué respalda la posición de la canaleta

El vuelo PNOA del 13/9/2025 aporta un recorte de 106.321 ecos en la pasada 7531. Para el perfil se emplean puntos de clase 2 con intensidad de al menos 5200 y diferencia de altura de hasta 40 cm respecto a la cota del eje. Las pendientes se ajustan a ambos lados de un mínimo que puede cambiar de posición. El ajuste longitudinal usa interpolación cúbica. Los umbrales de selección y las ventanas se eligieron tras explorar los datos. Son criterios de esta prueba.

| Ventana | Ecos | Pendiente a derecha e izquierda | Mediana del desplazamiento a la izquierda | Mediana del error absoluto con V | Con plano transversal | Con parábola |
|---|---:|---:|---:|---:|---:|---:|
| A · 52 a 69 m | 353 | 11,25 % y 10,75 % | 0,608 m | 2,08 cm | 5,33 cm | 2,22 cm |
| B · 75 a 87 m | 230 | 11,09 % y 10,81 % | 1,233 m | 2,29 cm | 5,30 cm | 2,09 cm |

La curva parabólica también explica buena parte de las cotas. Su mínimo se separa de la V hasta 7,63 cm en A y 6,70 cm en B. El vuelo sustenta una depresión central. El canto preciso y la sección de cada pieza de desagüe requieren medición a pie. La [comparación de modelos](Canal.json), los [límites laterales](Bandas.json) y las [comprobaciones de sensibilidad](Robustez.json) registran los casos completos.

- Retirando los 38 cm a cada lado del centro, el mínimo cambia hasta 3,88 cm en A y 3,40 cm en B. Al retirar cualquier metro longitudinal, se desplaza hasta 21,9 y 19,5 cm.
- La omisión de una banda transversal de 40 cm llega a cambiar el centro 40,6 y 11,4 cm. Retirar un brazo entero más allá de 80 cm afecta mucho más. Por eso la canaleta se limita a las secciones con apoyo y se difumina hacia dentro de su intervalo.
- Al permitir dos cambios suaves en la sección, el ancho central alcanza 2,90 m en A y 2,77 m en B. Al omitir un metro se obtiene 2,89–2,92 y 2,72–2,97 m respectivamente. Al retirar bandas laterales la variabilidad aumenta, especialmente en B. Los cambios de 4 a 7 cm de este modelo son parámetros estadísticos. No se transforman en escalones.

El [control óptico](Optica.json) compara la mediana de brillo de una ventana central de 36 cm con las dos franjas laterales a igual estación. El centro resulta más claro en 33/34 estaciones en 2014, 30/34 en 2017, 27/34 en 2020, 22/34 en 2023 y 18/34 en 2025. La intensidad de los ecos de suelo da 25/33 y la de los simples 22/32. Hay sombreado, cambios de geometría de observación y oclusiones. Es una pista complementaria. El brillo no identifica por sí solo el tipo o el ancho de la piedra.

La [foto de Pelayo2 del 21/8/2002](https://commons.wikimedia.org/wiki/File:SepIglSalvador_21.8.2002.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), deja ver la rejilla, la inflexión de las hiladas y el distinto material de los laterales. La fotografía F-54 del [anexo de 2003](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83415), página 25 del PDF, la [galería de turismo municipal](https://www.turismosepulveda.es/iglesia-de-el-salvador) y la [revisión del planeamiento](../../../Planeamiento/Fuentes_publicas.md) corroboran la disposición general. Las consultas municipales solo verifican hechos visibles. No se reproducen ni miden píxeles de esas fotos.

### Qué se ha adaptado

[Bandas_estudio.json](Bandas_estudio.json) reúne 83 secciones entre S 53,2 y 85,8 m. La distancia acumulada sobre el centro del acabado mide 32,814 m. La sección intermedia de S 69 a 75 m enlaza las zonas A y B mediante el [análisis de orientación](Orientacion.json) y un suavizado limitado. Es una zona de menor certeza. El centro de la vía de OSM conserva su posición.

El paño entre bordes mide 2,735–2,905 m. Los 65 cm a la derecha y los 76 cm a la izquierda añadidos a ese ancho son soporte provisional de acabado. La canaleta de 35,5 cm y las piezas de 14,5 cm representan el orden de magnitud visible. Las dimensiones exactas de juntas, piedras y piezas quedan pendientes. Se conserva la vegetación junto al primer corte sin inventar el lateral que tapa. [Control de la máscara](Control_mascara.json) indica qué franjas tienen observaciones. El último 1,70 m de la banda transita de manera gradual sobre el soporte interior. No se prolonga la línea más allá de su alcance.

[Firme_estudio.json](Firme_estudio.json) conserva el perímetro previo al plano 10. En la [máscara activa](../../../firme.json) el acabado de la rampa alcanza el eje del nuevo [murete del margen derecho](../../../Ladera/LEEME.md). Las dos versiones conservan la misma rasante. [Firme_anterior.json](Firme_anterior.json) conserva el contorno previo. [canaleta.js](canaleta.js) implementa el acabado actual. La versión inicial de comparación queda en [canaleta_inicial.js](canaleta_inicial.js).

| Control de la geometría de acabado en Three.js | Resultado |
|---|---:|
| Superficie proyectada del soporte ES01 | 331,739 m², antes 281,181 m² |
| Cobertura nueva y retirada | +55,820 y −5,263 m² |
| Triángulos y vértices | 13.036 y 7.150 |
| Triángulos invertidos, colineales o verticales | 0 |
| Error máximo de cota en los baricentros respecto al motor | 0,0000044 m |
| Muestras en el canal y dos bordes | 249 comprobadas, 0 vacíos |
| Desvío máximo del atributo de posición al rasterizar | 4,62 mm en el centro, 6,68 y 4,93 mm a los lados |
| Comprobación centimétrica de las pisadas sobre el eje | 9.284 muestras, 0 cambios |

Los errores anteriores son de cálculo sobre el soporte del juego. No miden la precisión de las referencias geográficas. La clasificación del material sí puede variar fuera del eje en el contorno nuevo. [Control completo de la malla](Control_motor.json).

El intercambio con Blender y Unreal incluye [RGB.png](RGB.png) en sRGB y [Altura.png](Altura.png) lineal. Los dos mapas tienen 4096 × 1024 px y paso de 23 × 16 mm, con proyección a 294°. [Texturas.json](Texturas.json) contiene ambas convenciones UV, firma de cada imagen y origen. El relieve de 18 mm alimenta únicamente la normal o el sombreado. No debe introducirse como desplazamiento de la rasante. En el plano 10 se regeneraron el color y el relieve y se verificaron los datos decodificados y las dos proyecciones en 210 puntos. La comprobación anterior abarcó 175 puntos. La prueba de Blender anterior registró un error máximo de proyección de 0,000125 píxeles sobre 14.094 esquinas UV. El lector de Unreal confirmó la lectura de los PNG anteriores. No se ha ejecutado el juego final de Unreal como parte de esta prueba.

## La lengua gris al lado del ábside

[Terraza.png](Terraza.png) muestra los dos niveles y sus huecos de apoyo. El cero de la distancia en este estudio cambia al vértice de parcela P = (−56,868, 42,0015). La referencia recorre Q = (−65,528, 64,862) y llega a R = (−78,748, 84,062). Longitud total de 47,757 m. El lado positivo sale hacia la ladera. P cae aproximadamente a 90,8 m del inicio de la Subida y 3,27 m a la derecha del eje.

Antes de P el desnivel mediano entre las dos bandas de apoyo aumenta de 0,35 m a 0,86 m, con un metro intermedio mal cubierto. En el primer metro tras P alcanza 1,49 m. Más adelante el desnivel llega a superar 4 m. La banda superior se ajusta con 184 ecos de suelo. Su residuo absoluto mediano es 1,16 cm. La inferior tiene tres segmentos con 70, 87 y 64 apoyos.

El [análisis de pantalla](Vistas.json) y el [contraste contra la parcela](Terraza.json) sitúan la mancha de PI26 en la distancia 13,118 m y 2,184 m hacia el exterior. La de PI22 cae en 13,456 y 2,498 m. Ambas quedan sobre la ladera interpolada, con pendientes próximas a 80–84°, en el hueco de observación de 6,83 m bajo la copa. No hay base para pintar allí una pared recta ni para disimular la forma con un plano.

Se ensayó [un paño independiente en Blender](Pano_oriental.blend) y [glTF](Pano_oriental.glb) a distancia 24,958–31,307 m, lejos del hueco. En esos 6,35 m hay 14 retornos simples de clases 3 a 5 que pueden corresponder a vegetación. La cara ajustada se separa unos 5,5° de la vertical. Su altura resulta de 5,39 a 5,48 m. Hay 44 contactos en la hipótesis de remate. [Contención](Contencion.json) recoge alternativas con uno y dos cambios de nivel. La incertidumbre sobre el material, el ancho, los empalmes y las curvas de remate impide activarla.

El [control Blender](Control_blender.json) verifica 480 vértices, 874 triángulos y 84 bordes abiertos previstos. Tras reimportar, el error máximo de posición es 0,00000381 m. La mediana de distancia a los [14 apoyos](Apoyos.csv) es 3,36 cm, con máximo de 8,97 cm. Son los mismos puntos del ajuste, por lo que esta comprobación evalúa la construcción de la malla. No es una validación independiente de la hipótesis.

## Entradas de la galería

La puerta occidental se encuentra en el frente largo. La oriental está al lado del ábside. La llegada por la Subida y la escalinata de esa entrada son tramos distintos. Los [perfiles de las puertas](Portales.json), [rayos sobre el suelo](Rayos_portico.json) y [vistas locales](Vistas_portico.json) miden las discrepancias con el edificio y el suelo de producción. Las capturas [oeste](Capturas/Poniente_nativo.png) y [este](Capturas/Levante_nativo.png) muestran el estado previo.

El [estudio fotogramétrico de los accesos](OpticaPuertas/ESTUDIO.md) documenta dos pares de 2012 y el contraste de 2010 y 2017. El [visor de comparación](OpticaPuertas/Visor.html) permite inspeccionar la prueba de adaptación en Blender. Ese visor conserva la primera prueba. La [revisión de levante](AccesoEste/LEEME.md) incorporó después los seis frentes de piedra, un ajuste de rasante y la protección de partidas. Las dos rejas se mantienen en su posición provisional. El [contraste de la reja oriental](AccesoEste/Reja.md) sigue fuera del juego.

## Reproducción

Se usaron Python 3 con NumPy, SciPy, Shapely, laspy, lazrs, Pillow, Matplotlib y Playwright, Node.js 24, Blender 4.3.2, un compilador C++17 y Chromium. Los comandos se ejecutan en esta carpeta en una copia de trabajo. La opción de guardar renueva resultados locales. La prueba de pantalla requiere una copia compatible del prototipo con las interfaces QA disponibles.

```bash
export OPENBLAS_NUM_THREADS=1
python -B extraer_ampliado.py /ruta/PNOA_2025_437_4573.laz /ruta/nube.npy
for estudio in canal bordes robustez orientacion mascaras sitio
do
    python -B "$estudio.py" /ruta/nube.npy --guardar
done
python -B terraza.py /ruta/nube.npy /ruta/cp.zip --guardar
python -B contencion.py --guardar
python -B optica.py /ruta/nube.npy --guardar
python -B portales.py /ruta/nube.npy --guardar
python -B rayo_puertas.py /ruta/nube.npy --guardar
python -B graficas.py /ruta/nube.npy
blender -b --factory-startup -t 1 --python-exit-code 1 --python pano_blender.py
node validar.mjs --guardar
node intercambio.mjs --guardar
python -B verificar_texturas.py
python -B prueba_web.py --modo nativo --html /ruta/Juego.html --vistas PI26 PI36 PI40 PI42 PI44 PI46 PI47 PV45 PV42 PV40
python -B vista_puertas.py --html /ruta/Juego.html
```

Los originales requeridos son el [LiDAR de 2025, bloque 437-4573](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462) y las parcelas INSPIRE CP del municipio 40227 de la Dirección General del Catastro, edición de 21/8/2026. La [procedencia de las ortofotos](../../../Planeamiento/Procedencia.json) incluye fechas y huellas. Se usa el producto numérico derivado del vuelo, sin extraer texturas de otras fuentes. Los datos de la parcela se usan como referencia geométrica y el ajuste carece de valor catastral.

Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Eje de la [vía 292662915](https://www.openstreetmap.org/way/292662915) © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Los derechos de las fotografías de referencia se detallan en [OpticaPuertas/LICENCIAS.md](OpticaPuertas/LICENCIAS.md).
