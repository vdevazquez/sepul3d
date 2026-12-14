# ¿Cómo sube la calzada por delante del portón?

[Comparador de Blender](../Comparar.html#2) · [Plano y perfil](Calzada.png) · [101 secciones de la esquina](../../../Geometria/Portales/Ladera/Perfil.html) · [Volver a las fachadas](../LEEME.md)

**Investigación separada.** El suelo del juego, los archivos de producción y las colisiones existentes se conservan. La franja de entrada a 0490 en Los Fueros tiene una depresión en la superficie interpolada con los datos de 2025. Apenas hay ecos de suelo en la primera banda frente al muro. Un vuelo anterior observa parte de esta franja. Conviene comparar las dos campañas antes de interpretar esa depresión como un accidente real.

![La calzada ante el portón, diferencias y perfil](Calzada.png)

## Qué mide cada año

| Registro | Qué fecha representa |
|---|---|
| SE-17, serie LiDAR-PNOA-cob2 de 2017–2019 | El catálogo identifica los productos de esta hoja con 2017. |
| 15 de agosto de 2018 | Pasada local entre las 11:56:57 y las 11:57:03 UTC. |
| 13 de septiembre de 2018 | Segunda pasada local entre las 11:27:58 y las 11:28:02 UTC. De ella proceden los 39 apoyos bajo estudio. |
| 27 y 28 de noviembre de 2019 | Fechas de creación LAS de los dos ficheros tratados. |
| 13 de septiembre de 2025 | Tercera cobertura de referencia del proyecto. |
| 14 de diciembre de 2026 | Consulta, medición y pruebas locales. |

[Contraste.json](Contraste.json) incluye los nombres, las URL, los tamaños, las firmas SHA-256, los tiempos por tesela y los recuentos. El lector examina el GPS ajustado después de verificar el modo de codificación. Suma mil millones de segundos al campo, usa el origen de GPS del 6 de enero de 1980 y descuenta 18 s para convertir a UTC en 2018. El rectángulo abierto entre X −128 y +128 e Y −146 y +146 contiene 57.590 observaciones de la tesela sur y 128.893 de la norte, una vez excluidos los puntos marcados para omisión. Sistema ETRS89 / UTM 30N, EPSG 25830. El origen local resta 437.250 m al este, 4.572.050 m al norte y 900 m a la cota ortométrica.

## Cómo se compararon las pasadas

[Registro.json](Registro.json) ofrece los resultados. Se buscan vecinos mutuos de clase 2, suelo, con menos de 30 cm de separación horizontal. Para estimar el desnivel a esa distancia se exige un plano local sustentado por al menos ocho puntos de 2025 dentro de 1,28 m y que su envolvente contenga al punto antiguo. Se excluyen pendientes superiores al 25 % y errores cuadráticos medios superiores a 45 mm. Las bandas de calzada comprenden 1,75 m a cada lado del eje de vía, sin equipararlas a un borde de acera. Para reducir el peso de impactos muy próximos se toma la mediana de cada cuadro de 3 m y después la mediana de los cuadros.

| Diferencia de cota de 2025 menos 2018 | Agosto | Septiembre |
|---|---:|---:|
| Vías en 70 m de radio, pares aceptados | 337 | 111 |
| Cuadros de 3 m | 94 | 63 |
| Mediana agrupada | −6,00 cm | −9,69 cm |
| Intervalo central del 95 % de las medianas al remuestrear cuadros | −7,11 a −5,31 cm | −10,58 a −8,22 cm |
| Mediana de vías al excluir una banda de 4 m de Los Fueros | −5,99 cm | −9,65 cm |
| Mediana a menos de 45 m, todas las superficies admitidas | −7,08 cm | −10,78 cm |
| Mediana tras aplicar el posible desplazamiento XY de cubiertas | −5,47 cm | −9,47 cm |

La comprobación por pares próximos comunes a ambas fechas deja 70 pares en 47 cuadros. La diferencia agrupada entre septiembre y agosto en ellos es de +1,09 cm, con dispersión considerable. No se interpreta la diferencia entre las dos medianas generales como una deformación física de la calle. El remuestreo mide dispersión interna. Se desconoce el error topográfico absoluto y si se ha intervenido alguna superficie entre vuelos.

**Contrastes fuera del ajuste.** En la coronación del [pretil occidental](../../../Precision/Fueros/Oeste/LEEME.md), el perfil de 2025 respecto a 18 ecos altos de septiembre de 2018 da −7,50 cm en diez cuadros. Esas observaciones son clases de objeto 6 y 17, con una banda central de 40 cm y tolerancia vertical de 35 cm. Si se comparan directamente los quince vecinos mutuos de la banda, el resultado es −2,37 cm. La forma transversal y el cambio de clasificación añaden incertidumbre. La cresta por sí sola no justifica imponer una cota al paso.

En los planos de los tejados 0488, 0489 y 0490 se estimó el cambio de altura que produciría un sesgo de posición entre pasadas. La mediana de los desplazamientos de septiembre que mejor explican esos residuos es −15,12 cm en X y −4,28 cm en Y. Se recalcularon los apoyos con ese desplazamiento a título de sensibilidad. La mediana de calzada resultó −9,47 cm, y el percentil 95 absoluto de la diferencia de cota sobre los 39 apoyos fue de 1,32 cm. La solución conservada mantiene XY y aplica **−9,69 cm** únicamente a los 39 valores de septiembre seleccionados.

## El ensayo de 229 nodos

[Ensayo.json](Ensayo.json) recoge controles y [Nodos_prueba.json](Nodos_prueba.json) la propuesta local por fila y columna, con altura anterior y de ensayo. La firma del fichero de suelo identifica la versión de partida. No se adjuntan nubes ni puntos brutos de 2018.

1. Se admiten 20 retornos de clase 2 en la arista 6 y 19 en la 5, entre 1,15 y 4,45 m de la fachada. Se excluyen los de la arista 6 a partir de 76,87 m de altura local y los de la arista 5 a partir de 77,45 m. En la nube histórica hay puntos elevados sobre la pared etiquetados como suelo. La clase 7, ruido, queda excluida.
2. Se inmovilizan los cuatro nodos de cada celda con un retorno de suelo o solape de 2025, tanto en el fichero a centímetros como en las observaciones de mayor resolución. Quedan intactos los 673 apoyos de clase 2 en 15 m de radio, el pie del pretil, el contorno de la fachada y 4.772 comprobaciones hasta 22 cm de los dos paños. En ese radio no hay ecos de solape de clase 12.
3. El ajuste combina las 39 cotas corregidas y planos móviles con vecindad ponderada. Se limitan las curvaturas del suelo, la variación de la corrección entre nodos y las nuevas pendientes bruscas junto al eje. Se ensayan solo incrementos de hasta 75 cm para estudiar la hipótesis de una depresión artificial. La malla mantiene su paso de 50 cm y su diagonal suroeste–noreste. Al retirar cada tramo de 2 m se vuelve a calcular el ámbito con los apoyos que quedan.
4. Ningún nodo dista más de 2,70 m de los apoyos. De los 229, 92 caen dentro de la envolvente convexa de 22,64 m². Los otros 137 producen el 41,28 % del volumen añadido. La máxima elevación exterior a esa envolvente, 54,83 cm, está a menos de 25 cm de su perímetro. La máxima por encima de 2 m de distancia al perímetro es de 21,18 cm. La superficie tocada por la transición comprende 283 celdas y 566 triángulos.
5. [Transiciones.json](Transiciones.json) contrasta seis variantes que reducen el incremento de forma gradual hasta anularlo a distancias de 0,85 a 2,20 m de la envolvente. Aunque reducen el volumen externo, en el centro aparecen pequeños tramos con pendiente contraria a la subida y el error absoluto P95 al retirar tramos asciende a 13,61–35,81 cm. Se conserva para el estudio la variante de mayor alcance, con **10,00 cm** en ese mismo control.

| Error absoluto respecto a los 39 ecos de 2018 corregidos | Mediana | P95 |
|---|---:|---:|
| Superficie de partida | 32,77 cm | 62,34 cm |
| Ajuste utilizando los 39 valores | 1,28 cm | 5,19 cm |
| Siete repeticiones con retirada por tramos de 2 m | 2,62 cm | 10,00 cm |
| Cuantización de la propuesta a centímetros | 1,37 cm | 5,02 cm |

Se revisaron también 33 impactos de otras clases a baja cota. Los 13 que caen bajo el cambio tienen una discrepancia absoluta mediana de 17,47 cm en partida y 2,87 cm en la prueba. Su clasificación es incierta y se ha aplicado el mismo tope de altura. No se usaron para ajustar. Los seis apoyos de clase 2 entre 4,45 y 6 m de la cara 5 se conservan sin desplazamiento. La retirada por tramos es una comprobación interna. La selección de parámetros tuvo en cuenta sus resultados.

## Portón y esquina

La [foto V21](../LEEME.md) permite reconocer el vano, incluso su posición respecto al quiebro de fachada. Con la cámara estimada, el dintel aparece en x 669–712, y 730. El borde bajo del dibujo visible llega aproximadamente a y 766. Al proyectar sobre ambos bordes y el eje del pretil de estudio de 2025, el remate se sitúa en y 766–769 y oculta cotas de la fachada hasta Z 76,23–76,44 m. La cota 75,84 m del cierre inferior del modelo sirve para que no se vea bajo la puerta. No se midió la solera. La fotografía de la ficha 335 del PECH de 2015 tampoco muestra el encuentro completo del portón. La DGC enseña la cara opuesta de Conde 5.

En la esquina suroeste, a 1,50 m del origen de la arista 6 y 0,89 m hacia la calle, el punto a cota 75,45 m se proyecta cerca de x 539 e y 778. El pretil lo tapa a partir de y 773 y un vehículo oculta la parte baja. A la izquierda, una tapia irregular alcanza una altura compatible con 79 m locales. Los dos niveles de la esquina, la eventual contención entre ellos y el paso junto al muro requieren medición independiente. El [perfil de 101 secciones](../../../Geometria/Portales/Ladera/Perfil.html) documenta la investigación de geometría.

| Cámara | Terreno de partida | Solo portón, 229 nodos | Con 18 nodos de esquina | Con 6 nodos de esquina |
|---|---|---|---|---|
| C91 · alzado | [Antes](C91_Antes.png) | [Propuesta](C91_Ensayo.png) | [Recorte amplio](C91_Conjunto.png) | — |
| C91P · mismo punto, −9° de inclinación | [Antes](C91P_Antes.png) | [Propuesta](C91P_Ensayo.png) | [Recorte amplio](C91P_Conjunto.png) | [Recorte estrecho](C91P_Estrecha.png) |

Las capturas se hicieron en Blender 4.3.2 sobre una copia del conjunto, cámara en (−55,25, −55,9971, 76,9450), focal de 11,8 mm, sensor de 36 mm y cuatro muestras. [C91](C91.json), [C91 adicional](C91_Conjunto.json), [C91P](C91P.json) y [C91P estrecha](C91P_Estrecha.json) guardan las huellas y poses. La elevación de la franja ante el portón suaviza una sombra alargada en la calzada. Al añadir la hipótesis ancha de la esquina se descubre piedra clara bajo el zócalo con una junta abrupta. Esta hipótesis fue descartada. La estrecha también deja piedra expuesta. Su apariencia por sí sola es insuficiente para validar el cambio.

## Comprobación independiente en El Salvador

[Registro0396.json](Registro0396.json) repite la comparación alrededor del vano oriental. En 25 m de radio se conservan 142 pares de clase 2 de septiembre en 55 cuadros, con mediana agrupada de −9,26 cm. En los primeros 1,60 m frente a la reja solo se observan cinco ecos antiguos de clase 6. A una distancia de 25–75 cm, los dos impactos dan una cota mediana de 109,90 m locales sin corregir. Pueden corresponder a un remate o un elemento anterior. La cota inferior de la reja, la continuidad de la galería y su suelo interior siguen sin confirmar.

## Fuentes y reproducción

Obra derivada de LiDAR-PNOA-cob2 2017 CC-BY 4.0 scne.es. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. DGC 40227, información derivada sin carácter oficial. Trazados © colaboradores de OpenStreetMap, [ODbL 1.0](https://www.openstreetmap.org/copyright). Las observaciones y la interpretación de [Sepúlveda, Segovia.jpg](https://commons.wikimedia.org/wiki/File:Sep%C3%BAlveda,_Segovia.jpg), Michael Jean, conservan [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

[CNIG sur RGB](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10302472) · [norte RGB](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10302473) · [sur IRC](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10308118) · [norte IRC](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10308119) · [distribución RGBIr contrastada](https://ftp.itacyl.es/cartografia/02_Altimetria/023_LIDAR/2017-2021/LAZ_RGBIr/Resto-CYL_LAZ_rgbi/H50_0431/).

La [atribución del catálogo nacional](../../../../Docs/Fuentes.md) corresponde a producto derivado de una coproducción. Las teselas autonómicas de cuatro canales no tienen acreditada identidad binaria con las dos ediciones RGB e IRC. El FTP autonómico conserva también condiciones generales IGCYL-NC de 2012, con remisión de coproducciones a su convenio. Consultar el convenio aplicable antes de distribuir los originales o de una explotación comercial. Solo se ofrecen análisis, código y materiales de estudio. No se ha utilizado CTU.

Ejecutar en esta carpeta sobre una copia completa del proyecto con los dos ficheros RGBIr del [registro](Contraste.json), en orden sur, norte. Se necesitan Python con NumPy, SciPy, Shapely 2.1, laspy, lazrs y Matplotlib, Node 24 para el ensayo de marcha y Blender 4.3.2 para las vistas.

```sh
python lectura.py sur.laz norte.laz
python registro.py sur.laz norte.laz
python reja.py sur.laz norte.laz
python ensayo.py sur.laz norte.laz
python sensibilidades.py sur.laz norte.laz
python perfiles.py sur.laz norte.laz
node marcha.mjs --guardar
blender -b /ruta/a/copia_del_estudio.blend -t 1 --disable-autoexec --python-exit-code 1 --python vista_c91.py
CONJUNTO=1 blender -b /ruta/a/copia_del_estudio.blend -t 1 --disable-autoexec --python-exit-code 1 --python vista_c91.py
OPTICA=C91P blender -b /ruta/a/copia_del_estudio.blend -t 1 --disable-autoexec --python-exit-code 1 --python vista_c91.py
ESTRECHA=1 OPTICA=C91P blender -b /ruta/a/copia_del_estudio.blend -t 1 --disable-autoexec --python-exit-code 1 --python vista_c91.py
```

Los lectores verifican las huellas de entrada. El conjunto para reproducir las capturas es la revisión de Estudio_Sepulveda.blend que empieza por e0d3bbd4. Un montaje posterior puede cambiar la iluminación o las piezas del entorno. La comparación de nodos presupone la misma cuadrícula de origen.

## Marcha, mula y cámara

[Marcha.json](Marcha.json) conserva 480 ensayos, 403.736 pasos de simulación a 60 Hz y las huellas de los archivos examinados. [El programa de prueba](marcha.mjs) carga en memoria la clase World y la función height del prototipo de Three.js. Se utilizaron los estados de la misión con dos sacos mediante las acciones de permiso, comprobación, confesión, pacto, toma del ramal y carga de ambos. Los personajes inician aquí su recorrido en posiciones de prueba. Se activan el modo de laboratorio y los árboles y se excluyen vehículos. Cada partida se descarta al cambiar de caso.

1. Se probaron **216 recorridos principales de unos 36,7 m** sobre Los Fueros, eje OSM 35913295, con desplazamientos a ambos lados de 60 cm y en el propio eje. Se variaron el sentido, cámara normal o primera persona y movimiento a pie a 1,65 m/s, carrera a 4,2 m/s o mula cargada a 1,48 m/s. Se incluyeron seis escenarios, de 36 pruebas cada uno. Los 216 llegaron, sin contactos de muro, penetraciones de cámara ni detenciones. La separación mínima entre cámara y rasante fue de 1,32 m.
2. En la franja central de X −49,60 a −37,25, la mayor diferencia de altura de la jugadora en un paso fue de 1,94 cm en partida y de 1,31 cm con la propuesta. Para la cámara, 4,11 cm y 2,08 cm. El extremo de pendiente instantánea absoluto pasó del 27,70 al 20,86 %. En la unión de poniente, X de −54 a −49,60, persiste un máximo del 33,92 %. En el extremo oriental situado fuera de la intervención, X −28,67 e Y −44,71, permanece un salto de 6,62 cm en carrera hacia el este, con una pendiente local del 94,53 %. Esta discrepancia exige revisar el relieve contiguo a 0491.
3. Se exploró además la línea paralela al frente 0490/6 y su prolongación, a 0,95, 1,25, 1,65, 2,10 y 2,55 m, en cuatro escenarios y con cámara de seguimiento. De 120 intentos, 116 llegaron. Las cuatro carreras a 95 cm hacia poniente se detienen cerca de X −56,86, Y −53,34. Los extremos iniciales varían según el sentido para dejar sitio a la mula.
4. Para eliminar esa diferencia se repitieron **144 recorridos con inicios y finales intercambiados exactamente** sobre la base, propuesta y propuesta con la esquina estrecha y pretil. Los 54 casos del eje y sus laterales llegaron. De las 90 pruebas cercanas a la fachada llegaron 84. Las seis carreras fallidas corresponden a la prolongación a 95 cm en ambos sentidos. En esa celda, al andar, se salva una pendiente del 272 % y el cambio vertical alcanza 7,49 cm por paso. Se repite en el terreno de partida. Debe verificarse si la tapia cierra realmente ese acceso.

El resultado agregado es **470 de 480 trayectos completados**. Los escenarios comparan superficie activa, propuesta de 229 nodos, propuesta redondeada a centímetros, propuesta con el pretil experimental de poniente, ese conjunto con la variante de 18 nodos y ese conjunto con la de seis. El ensayo mide los cálculos del motor de movimiento y cámara a paso fijo. El rendimiento de GPU y la adaptación de las patas a cada punto del suelo se evalúan por otros medios.

Para cerrar el levantamiento hacen falta perfiles transversales nivelados en el quiebro del portón, la esquina suroeste, la tapia al oeste y el encuentro oriental. Se necesita comprobar al mismo tiempo la línea de fachada, el límite lateral del firme y ambas caras del pretil. Una vista rasante en cada sentido, sin transeúntes ni datos de vehículos, permitiría separar los niveles.
