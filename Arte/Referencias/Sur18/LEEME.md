# Plaza de España 18 · El bajo hacia el 19

[Comparar las dos versiones en Blender](Comparar.html) · [Entrar en el soportal](Vistas/Galeria_B.jpg) · [Ver el escaparate de cerca](Vistas/Ajuste_B.jpg) · [Revisar el encuentro con el suelo](Vistas/Boca_B.jpg)

El cierre de madera y vidrio se sitúa de forma **provisional en la boca occidental**, la de la derecha mirando desde la plaza. Se conservan la calle, la huella catastral, las dos plantas superiores, el esgrafiado de interpretación propia y los apoyos. El local carece de acceso interior. La otra mitad de la planta baja sigue pendiente.

En el comparador se puede mover la línea de separación con el dedo o el teclado. El botón **Medidas** acerca la cámara y muestra las 26 marcas del marco, las siete testas de madera y los doce montantes de la derecha. Las dos capas son renders del proyecto. La foto de consulta queda fuera de las descargas.

La [prueba del comparador](Movil.json) recorrió las tres vistas en Chromium, con entrada táctil simulada a 320 × 640 y 390 × 844 px y teclado a 1280 × 920 px. En las seis pasadas, con los archivos del proyecto y con la descarga autónoma, se comprobó la alineación de las dos capas y se mostraron las 45 marcas. El archivo autónomo de 1.191.301 bytes abrió las seis vistas sin solicitar imágenes adicionales. Queda por probar el gesto en teléfonos físicos.

## Por qué se eligió este hueco

El [anuncio de un local del número 18](https://elpregonerodesepulveda.es/index.php/92-noticias/11045-se-alquila-un-local-comercial-en-plena-plaza-de-espana-de-sepulveda) se publicó el 17 de junio de 2026. La imagen de 600 × 711 píxeles enseña la puerta, el cierre, el borde del forjado y una franja de pavimento. La fecha de la toma es desconocida. La [ficha 512 del catálogo urbanístico](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83416), página de imagen 329, ayuda a leer la calle y los soportes del conjunto.

La esquina de España 17 se ve reflejada en el cristal. Si el marco es paralelo a la alineación del Catastro, el rayo reflejado llega a la esquina cerca del centro de la imagen al situar la puerta hacia el 19. En el vano oriental la esquina caería muy a la derecha y el espacio reflejado de la plaza quedaría reducido. Una revisión independiente de la planta y la tangencia por el responsable del montaje en Blender favoreció también el lado occidental.

En el [ensayo de reflexión](Espejo.json) se mantuvieron postura y distancia al vidrio para comparar las dos bocas con 552 rayos horizontales. La esquina del 17 se proyecta en x 297,52 px en la occidental. Al desplazar el centro del marco hacia el este, conservando el margen al eje del apoyo derecho, su proyección sale del encuadre hasta x 708,30 px. Los 26 puntos del perímetro se ven directamente en los dos casos. La diferencia procede de lo que se refleja. A la derecha de la esquina, el trazado occidental alcanza las primeras fachadas del otro lado de la plaza desde x 396 px. El ensayo omite el efecto de los barrotes, el tráfico y la luz en el vidrio.

La [lectura geométrica](Cotejo.json) emplea las partes catastrales 0762 y 0802, tres ejes de soporte del modelo y las direcciones aparentes de las vigas. El eje U nace en E 437337,34 y N 4571999,16 m, crece hacia el 19 y recorre 8,923 m. V crece hacia la plaza. Para convertir una posición local al sistema ETRS89 / UTM 30N, EPSG:25830, se suman 437250 m al este y 4572050 m al norte. La altura local está desplazada 900 m.

| Comprobación | Resultado | Alcance |
|---|---|---|
| Contorno con las 26 marcas | Mediana 0,40 px | Rectángulo con óptica libre |
| Marcas alternas reservadas | Mediana 0,59 px y máximo 3,23 px | Se excluye cada turno de marcas al estimar la cámara |
| Ensayos de sensibilidad | 972 combinaciones, 339 con holgura en los dos lados | Se varían la óptica, la altura, la orientación del cristal, la esquina y su lectura en imagen |
| Centro U de las 339 soluciones | 6,54 a 7,46 m | Oscilación de hipótesis, sin interpretación probabilística |
| Cristal paralelo a la fachada | 13 soluciones con holgura, U de 7,28 a 7,45 m | Condición adoptada para el estudio |
| Cámara de Blender | Diferencia máxima de 0,00081 px en cuatro esquinas | Consistencia de la proyección frente a la matriz calculada |

La [opción modelada](Escaparate.json) centra el hueco en U 7,373 m y adopta 2,900 × 2,498 m. El remate lateral de 0,100 m y la separación de 0,112 m al apoyo dependen de la escala y el replanteo. La posición de la esquina reflejada participa en el ajuste. Los 0,033 px de diferencia con esa marca indican el cierre del cálculo. La precisión espacial real requiere escala independiente y medidas de campo.

## Qué se ha modelado

El [archivo de Blender](../Sur18_ensayo.blend) y el [GLB](../Sur18_ensayo.glb) conservan cinco grupos de material. La planta baja incorpora el rebaje, bastidores y cuarterones, tirador, dos bandas de vidrio, guías, cierre plegado a la izquierda y extendido a la derecha, siete viguetas, entablado y cable. Las distancias entre las testas medidas en el modelo van de 0,438 a 0,472 m. La continuación de esas piezas hacia la plaza se deduce de sus direcciones. El fondo del local, anuncios, marcas comerciales y reflejos identificables se han omitido.

El [contraste de mallas](Geometria.json) compara posición, normales, color, UV y orden de cada triángulo. De los 34.272 triángulos anteriores coinciden 34.260. Se retiran los doce del paño liso y se incorporan 4.128, con 38.388 en total. Solo sobresalen del paño anterior piezas de techo por encima de Z local 81,059 m. El archivo de huellas de paso es idéntico. En el [control de cubierta](../Control_plaza.json), la parte 0761 conserva sus 33 ecos con mediana absoluta vertical de 1,1 cm sobre el mismo vuelo de ajuste. La 0762, muy estrecha, carece de observaciones admitidas al aplicar el margen interior de 40 cm.

El cierre derecho tiene doce montantes y cuatro niveles. La [lectura de las diagonales](Tijeras.json) prueba un paso de 0,237 alturas de marco. Al ajustar las barras pares se distinguen trazos más oscuros que su entorno en 62 de 88 líneas parciales. En la familia complementaria se observan 60 de 88 sin recalibrar. La malla incorpora las dos familias de barras entrelazadas y las medias tijeras de ambos extremos. La posición exacta de cada unión sigue pendiente de comprobación. En el [contraste con la primera interpretación](TijerasGLB.json) coinciden 36.276 triángulos. La revisión reemplaza 1.056 por 2.112 en el metal y deja intactos los otros cuatro materiales.

La [comprobación de perfiles](Perfiles.json) lee las caras conexas del GLB y proyecta sus posiciones con la cámara ya elegida. Se distinguen 48 diagonales en cada sentido y 48 remaches. La separación máxima del centro de un remache al eje de su montante es de 0,009 mm en la malla. La tabla mide el acuerdo del modelo con las marcas utilizadas en la construcción. El retranqueo de la madera respecto de la reja y la elección de una misma cota para las siete testas influyen en las diferencias.

| Elemento en la malla | Marcas | Diferencia mediana en la proyección | Mayor diferencia |
|---|---:|---:|---:|
| Contorno de las guías | 26 | 0,40 px | 2,77 px |
| Ejes de los montantes de la reja | 12 | Menos de 0,001 px | Menos de 0,001 px |
| Ejes de los bastidores de madera | 6 | 1,39 px | 3,18 px |
| Panel inferior | 4 | 2,27 px | 6,27 px |
| Travesaño superior | 4 | 3,13 px | 3,56 px |
| Testas de las viguetas | 7 | 1,53 px | 4,59 px |

## Pavimento y nivelación

El vuelo carece de suelo clasificado en la inmediación del frente. El primer eco de clase 2 del sector medido aparece a 1,534 m. En la proyección del ensayo, ocho puntos del encuentro con las lajas sugieren un ascenso del 3,26 % hacia el 19. El centro del remate inferior se ha colocado a Z local 78,355 m, tomando como referencia una banda de suelo a 1,25 m del frente. Una sola toma deja indeterminada la cota absoluta.

La [superficie de apoyo](Pie0762.json) conserva el perímetro y las diagonales de 62 celdas de medio metro. Sustituye 124 triángulos por 528 sobre 15,50 m². El ajuste efectivo abarca 11,375 m². En los 53 ecos próximos, la diferencia máxima entre ambas interpolaciones es inferior a 0,003 mm. En los apoyos de los pilares queda por debajo de 0,002 mm. Esas cifras comprueban continuidad numérica respecto de la malla anterior.

| Cotejo del suelo | Antes | Ensayo |
|---|---:|---:|
| Diferencia máxima con las ocho marcas en la proyección elegida | 39,85 cm | 1,06 cm |
| Máximo incremento de Z de Elvira entre lecturas de marcha | 7,78 cm | 5,28 cm |
| Cambio de cota en la posición de Elvira respecto del estado previo | — | Hasta 22,86 cm |
| Cambio de cota en la posición de la mula respecto del estado previo | — | Hasta 3,02 cm |

Los [resultados de la nivelación](Cotas.json) distinguen el encuentro con el umbral del resto de la galería. Las pendientes fuertes de la interpolación próxima a la medianera siguen sujetas a revisión. Seis cuerdas de piedra en la foto miden entre 19,8 y 46,4 cm en la proyección elegida. Solo se ve una franja de unos 47 a 102 cm desde el marco. Un material generado en Blender ensaya su continuidad solo en la boca hacia el 19, entre los ejes de los apoyos y el frente de madera. El juego comparte la rasante. El dibujo de las lajas solo está en el archivo de trabajo de Blender.

## Paso y cámara

Las mediciones de esta sección corresponden al controlador de inclinación ensayado sobre P8, motor 3f02a7f61fae y viraje d4ffb2cf1d74. El prototipo ha seguido evolucionando. Las huellas de los archivos medidos se conservan en cada informe.

Se han probado diez ejes con el movimiento del prototipo a 30, 60 y 120 Hz, en primera y tercera persona. Los siete ejes peatonales incluyen ida y vuelta andando y corriendo. El ramal se ensaya recorriendo la galería en ambos sentidos, entrando y saliendo. Se toma la separación inicial y el estado de carga de la partida de control [cargarS1](../../../Pruebas/Porte/Maniobras/cargarS1.json). El [archivo de poses](Poses.json) contiene 54 instantes de esa maniobra a 60 Hz para el cotejo entre motores.

| Geometría y cámara | Marchas completadas | Lecturas | Brazos que cortan una casa entre 13.749 |
|---|---:|---:|---:|
| Anterior y sin control de galería | 192 de 192 | 27.498 | 62 |
| Anterior y con ajuste | 192 de 192 | 27.498 | 0 |
| Nueva y sin control de galería | 192 de 192 | 27.498 | 247 |
| Nueva y con ajuste | 192 de 192 | 27.498 | 0 |

Las [trazas de marcha](Marchas.json) coinciden en posición XY, rumbos y tiempos de Elvira y de la mula en las cuatro combinaciones. Dentro de cada variante de suelo, la corrección conserva todas las lecturas en primera persona. Se controlaron los cuerpos, el hocico, la grupa, el flanco, el ramal, la lente y los centros verticales a 1,84 m de altura. Las [intersecciones con las casas](Visibilidad.json) se miden por triángulos en España 17, 18 y 19. En la geometría nueva, con la cámara general de la calle, se registran 44 con el forjado del 18 y 203 con las viguetas del 18. En esas marchas se registran cero primeros contactos con los dinteles exteriores y los pilares.

La [corrección local](techo.js) estima la cota libre a lo largo del brazo, repite el barrido de obstáculos al reducir la inclinación y anticipa el encuentro con los pilares y la esquina del 17. El [barrido extremo](Giros.json) mantiene fija la pareja en diez poses y cruza tres inclinaciones con tres longitudes. Cada giro completo avanza tres grados por muestra a 60 Hz, equivalentes a 180°/s.

| Giro forzado | Sin control de galería | Con ajuste |
|---|---:|---:|
| Cortes con los GLB en 10.890 lecturas | 3.528 | 0 |
| Saltos de lente mayores de 1 m en 10.800 cambios | 13 | 0 |
| Saltos de lente mayores de 40 cm | 61 | 23 |
| Mayor desplazamiento entre lecturas | 2,812 m | 0,451 m |
| Mayor desplazamiento vertical | 1,912 m | 0,371 m |
| Distancia mediana entre apoyo y lente | 2,66 m | 2,45 m |

En las marchas con desplazamiento se observan 20 intervalos en los que la lente avanza más de 40 cm. Todos se producen a 30 Hz. El máximo a esa frecuencia es de 0,573 m. A 60 Hz queda en 0,286 m y a 120 Hz en 0,144 m. En estas marchas se conduce a Elvira por ejes definidos.

Una [prueba aparte con WASD, arrastre de ratón y rueda](Recorridos/LEEME.md) reúne 130 perfiles libres y 576 cruces del límite de la galería. En 41.796 lecturas se mantienen libres el brazo y el rectángulo de recorte. El mayor cambio de inclinación al descontar el giro pedido baja de 11,60° a 2,22° en los perfiles de marcha a 30 Hz. En giros fuertes siguen apareciendo desplazamientos de lente de hasta 75,66 cm entre dos lecturas.

El [control del plano de recorte](Recorte.json) toma de la cámara de Three.js el campo vertical de 56° y la distancia cercana de 52 mm. Mediante ejes separadores se contrasta el rectángulo de cada fotograma con los triángulos de los números 16, 17, 18, 19, del lote del 20 al 24 y de Casco. Los dos brazos se prueban sobre la casa y el suelo nuevos.

| Formato de pantalla | Contactos en marcha sin y con ajuste | Contactos en giro sin y con ajuste |
|---|---:|---:|
| 9 por 16, vertical | 82 → 0 | 537 → 0 |
| 16 por 9 | 86 → 0 | 706 → 0 |
| 20 por 9 | 87 → 0 | 758 → 0 |
| 32 por 9 | 94 → 0 | 902 → 0 |

Al unir los centros de lente de dos cuadros consecutivos por un segmento recto, los intervalos que cortan una casa bajan de 24 a cero en marcha y de 730 a cero en giro. Esta aproximación deja fuera los cambios de orientación dentro del intervalo.

Siete mediciones del cálculo de altura y retirada en Node dan una mediana de 6,33 µs de CPU y 28,48 µs de tiempo transcurrido por llamada en el entorno compartido. Se excluyen el segundo barrido de paredes y el dibujo del fotograma. El ensayo geométrico se limita a las mallas citadas y deja fuera a los personajes, el mobiliario móvil, la vegetación y el terreno. Falta confirmar el resultado gráfico y el rendimiento en los dispositivos de destino y en Unreal Engine.

## Fuentes y comprobaciones pendientes

Información obtenida de la web de la Asociación Cultural «Arco de la Villa» de Sepúlveda. El Pregonero de Sepúlveda, consulta del 14/12/2026. Referencia 11045 y huella de imagen en la [cronología](../Pavimentos/Cronologia.csv). [Aviso legal](https://elpregonerodesepulveda.es/index.php/aviso-legal). Las imágenes de control de terceros quedan fuera del proyecto.

Dirección General del Catastro, INSPIRE Buildings y Direcciones 40227. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Los créditos de los alzados previos y las condiciones de uso constan en la [ficha de modelo](../Sur18_ensayo.json) y el [registro de fuentes](../../../Docs/Fuentes.md).

Los puntos P6 y P7 de la [ficha de campo](../Tomas_plazas.csv) recogen las medidas pendientes. Es prioritario ver las dos bocas completas en un mismo encuadre, medir la separación de jambas y pilares y nivelar las dos jambas y el centro del umbral hacia la plaza.

## Repetir el estudio

Se ha usado Blender 4.3.2, Node con soporte para `registerHooks`, Python con NumPy, SciPy y Shapely. El análisis opcional de diagonales necesita Pillow y la imagen de consulta exacta. La prueba de interfaz utiliza Playwright y Chromium. Desde esta carpeta, en una copia de trabajo, las siguientes órdenes regeneran los datos e informes del estudio. Los archivos temporales se guardan en la ruta creada con `mktemp`.

```sh
set -eu
LABORATORIO=$(mktemp -d)
python medir.py
python rasante.py
python espejo.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python ../modelo_sur18.py -- ../../../BaseOriginal --estado-anterior18 "$LABORATORIO/Base"
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python ../modelo_sur18.py -- ../../../BaseOriginal --estudio-local18 "$LABORATORIO/Variante"
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python ../modelo_sur18.py -- ../../../BaseOriginal --estudio-local18 "$LABORATORIO/Unica" --tijeras-simples18
python verificar.py "$LABORATORIO/Variante" --base "$LABORATORIO/Base"
python verificar.py "$LABORATORIO/Variante" --base "$LABORATORIO/Unica" --solo-tijeras
python perfiles.py --modelo "$LABORATORIO/Variante"
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python fachadas.py -- "$LABORATORIO/Exteriores"
SUR18_BASE="$LABORATORIO/Base" MUESTRAS=4 blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python vistas.py -- "$LABORATORIO/Variante" "$LABORATORIO/Vistas" BA Ajuste Galeria Boca
for modo in anterior camaraBase ensayo camara
do
  node caminar.mjs "$modo" "$LABORATORIO/$modo.json" "$LABORATORIO/$modo.gz"
done
python visibilidad.py "$LABORATORIO" "$LABORATORIO/Variante" --camara --base "$LABORATORIO/Base"
cp "$LABORATORIO/camara_poses.json" Poses.json
node barrido.mjs "$LABORATORIO"
python series.py "$LABORATORIO" "$LABORATORIO/Variante"
python recorte.py "$LABORATORIO" --variante "$LABORATORIO/Variante"
cp "$LABORATORIO/Vistas/"*.jpg "$LABORATORIO/Vistas/Miradas.json" Vistas/
node comparar.mjs
node comparar.mjs . "$LABORATORIO/Soportal18.html"
python probar_movil.py "$LABORATORIO/Soportal18.html"
python Recorridos/ejecutar.py "$LABORATORIO/Mandos" --comparar
```

El cálculo adicional de la segunda serie de tijeras se repite con `python reja.py "$FOTO_11045"` si se dispone de la imagen de consulta. La huella debe coincidir con la registrada. La reproducción de las dos escenas de Blender y de las marchas solo requiere el registro numérico.

Los montajes de `camara.mjs` y `suelo.mjs` operan en memoria en un proceso de Node para cada variante. En el directorio principal `modelo_sur18.py` genera directamente la casa en estudio cuando se omiten las banderas de comparación. Con `--estado-anterior18` se regeneró y cotejó el GLB previo de 3.205.272 bytes. La suma SHA-256 coincide con la de la copia anterior. [Regresar al inventario de referencias](../LEEME.md).
