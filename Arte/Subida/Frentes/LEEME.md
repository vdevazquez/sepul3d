# La vuelta de la Subida y el hastial frente al Teatro

Comprobación de 14 de diciembre de 2026. Dos lotes de lectura exterior incorporados a la maqueta de detalle. Se conserva la planta de colisión, incluida la esquina noroeste de 0506. No se han alterado las calles, el relieve jugable ni la ruta.

| Hito | Fuente y escena de trabajo | Vista a 1,65 m | Límites |
|---|---|---|---|
| Plaza de Eulogio Horcajo y primer giro | [Blender](../Eulogio_ensayo.blend) · [glTF](../Eulogio_ensayo.glb) · [inventario](../Eulogio_ensayo.json) | [Conjunto](Capturas/Eulogio_Conjunto.png) · [entrada](Capturas/Eulogio_Entrada.png) · [juego a 32 m](Capturas/Marcha_PI16.png) | 0506 y 0507. El catálogo anterior incluía 0507 entre las cubiertas del casco. Se ha retirado esa única parte, 344 triángulos. |
| Hastial sur de Fernán González 5 | [Blender](../Fernan5_ensayo.blend) · [glTF](../Fernan5_ensayo.glb) · [inventario](../Fernan5_ensayo.json) | [Hastial](Capturas/Fernan5_Hastial.png) · [juego a 6 m](Capturas/Marcha_PI03.png) | El ajuste de la cubierta incluye 0527, 0528 y 0529. Solo se han interpretado huecos en la fachada sur de 0527. |

Los dibujos se hicieron en Blender 4.3.2. La superficie gris de las tres lecturas de taller es el soporte topográfico. Las capturas que comienzan por `Marcha` proceden del lienzo WebGL del juego. En Blender, X mira al este, Y al norte y Z hacia arriba. Para recuperar las coordenadas ETRS89 / UTM 30 N, EPSG 25830, se suman 437250, 4572050 y 900 m. La exportación glTF emplea (X, Z, −Y). Una unidad es un metro.

## Qué se pudo identificar

* **F0506-00-005**. En la fachada este, seis huecos organizados en tres niveles. La puerta, ventana enrejada, dos balcones, galería continua, contraventanas y alero de madera se reconocen al comparar los datos de las fichas del catálogo municipal y la consulta de Catastro. La dirección del portal se refiere a la plaza. Su localizador administrativo no precisa el centro del umbral.
* **F0507-00-004 a 006**. La entrada y la contraventana superior se sitúan en el paño retranqueado, junto a dos huecos con contraventanas en el saliente, el inferior enrejado. Entre ambos hay un retorno con cajas y bajante. La ficha histórica de Eulogio Horcajo 7 y el punto de dirección vigente de Subida 3 difieren en nomenclatura. La continuidad del balcón de la casa contigua y del muro de piedra identifica el lugar. La consulta de la galería municipal confirma la vista desde la Subida. El localizador catastral de dirección cae a 2,001 m del paño 004. Se ha situado la puerta en 006 por la lectura conjunta. No se dibujan portales adicionales.
* **F0527-00-002 y 003**. La fachada del hastial muestra dos balcones con macetas, dos huecos bajos enrejados, puerta junto a la junta de las dos aristas, cableado, antena y caja exterior. La abertura pequeña de la parte alta queda cortada en una toma y se ha indicado como posible respiradero. El alzado de Subida 4 repite la esquina occidental del hastial. El catálogo municipal vincula este frente con la dirección secundaria Subida 2. La imagen de la ficha histórica muestra la cara opuesta y no sirve para trasladar balcones o ventanas de un lado al otro.
* **Caras hacia el norte y el oeste**. Las cotas del faldón proceden del vuelo. El corredor norte de 0506 y 0507 se mantiene sin huecos añadidos. Falta comprobar las paredes y el lado de la plaza tras la vegetación. La falta de huecos en la maqueta no certifica que las fachadas sean ciegas. El sendero lateral, los peldaños, la fuente, el pretil y los drenajes no se han deducido de estas fotos.

Las dimensiones exactas de cada puerta, contraventana, balcón, vuelo, reja o elemento moderno no constan en las fuentes. Los valores del inventario son hipótesis de modelado, incluidos colores y estado de conservación. No se han reproducido inscripciones, anuncios ni otros datos particulares. Las aperturas se representan en relieve sobre una envolvente cerrada y no dan acceso al interior.

## Contraste de alturas

La huella y las alturas se examinan por separado. [Ajuste.json](Ajuste.json) conserva los coeficientes, las máscaras de selección, la comprobación sobre la malla triangular y los resultados sin retirar segundos retornos y franjas contiguas. Los primeros retornos de clase 6 se seleccionan 9,5 cm dentro de cada contorno. Los mínimos de los planos de cubierta y una corrección local limitada a 22 cm aproximan la superficie. La validación espacial reserva sucesivamente cinco grupos de cuadrados de 1,30 m. Es un control del mismo vuelo y no una comprobación independiente en campo.

| Parte | Ecos antes de separar retornos y contactos | En ajuste | Percentil 95 de reserva aleatoria | Percentil 95 espacial | Percentil 95 en bruto |
|---|---:|---:|---:|---:|---:|
| 0506 | 1.002 | 916 | 12,03 cm | 15,70 cm | 35,87 cm |
| 0507 | 312 | 274 | 6,65 cm | 7,74 cm | 107,44 cm |
| 0527 | 223 | 176 | 11,19 cm | 14,43 cm | 312,40 cm |
| 0528 | 253 | 217 | 9,65 cm | 11,36 cm | 345,56 cm |
| 0529 | 419 | 403 | 6,70 cm | 10,09 cm | 11,67 cm |

El mayor desacuerdo espacial reservado de 0507 alcanza 2,032 m. Las cifras grandes de 0527 y 0528 se concentran al pie de la cubierta superior de 0530, en la franja de 1,20 m donde se solapan los retornos. La solución separa esas bandas. La forma física de las juntas y de los posibles vuelos entre casas sigue abierta.

En [Sensibilidad.json](Sensibilidad.json) se comparan dos alternativas en 0506 y ocho anchuras del encuentro sur de 0507.

* **0506**. La cuerda entre los retranqueos (−36,90, 21,39) y (−36,32, 25,31) deja 3,773 m² junto a la parte vecina. En ellos hay 23 ecos únicos de suelo de los 25 situados dentro de la huella. Sus cotas son 1001,402 a 1001,746 m. Una hipotética cubierta completa prolongaría el tejado de 1,764 a 2,493 m por encima de dichos ecos. También hay cinco primeros retornos altos en el borde y cerca de la vecina. Si la cuerda se mueve 10 cm al oeste, se conservan 19 de suelo y uno alto en el saliente. El límite en planta es aproximado. El recorte de la malla se restringe a la representación visual. Se conserva el bloqueo de la huella completa.
* **0507**. Los 312 ecos comprenden 14 segundos retornos, 24 primeros del encuentro sur y 274 de ajuste. Once segundos tienen pareja dentro del recorte depurado, tres carecen de su primer retorno en él. Seis segundos caen más de medio metro por debajo del ajuste. Diecinueve primeros del encuentro superan en más de 30 cm el faldón de 0507, y quince de los 24 se ajustan a menos de 20 cm de la prolongación de 0506. El ancho usado es de 82 cm. Al ensayar 60, 72, 95 y 110 cm, la diferencia del percentil 95 de los nodos comunes no supera 2,66 cm.

## Comprobaciones de movimiento y visualización

La vía [292662915](https://www.openstreetmap.org/way/292662915) mide 92,830 m en planta. Las posiciones se miden desde el Teatro hacia el ábside. El frente F0372-00-005 pertenece a la vuelta inicial desde el Trigo, con 2,96007 % de la muestra V02. El contraste con la Subida dio cero píxeles de ese frente en sus 192 poses.

Se midieron **dos series de ocho marchas** a 60 Hz. En cada serie se recorrió la calle en los dos sentidos, en primera y tercera persona, con y sin suavizado. El movimiento de la primera serie omite solo los nuevos contornos. El de la segunda añade 23 prismas, sin escribir en el catálogo compartido. En los 35.696 pasos por serie coinciden las ocho firmas de trayectoria. No hubo contactos de la protagonista ni pérdida del margen mínimo de la cámara sobre el suelo. La distancia libre a los nuevos prismas durante la marcha guiada tuvo un mínimo de 2,599 m en el personaje y 2,494 m en la cámara. Estos resultados no prueban los bordes fuera del eje.

[Serie de referencia](Vistas.json) · [serie de estudio](Vistas_estudio.json) · [lectura de Chromium](Prueba_Three.json) · [reimportación](Reimportacion.json)

| Mirada | Sentido de subida | Sentido de bajada |
|---|---|---|
| A la altura del ojo de 1,65 m | [6 m](Capturas/Marcha_PI03.png) · [32 m](Capturas/Marcha_PI16.png) · [54 m](Capturas/Marcha_PI27.png) | [74 m](Capturas/Marcha_PV37.png) · [16 m](Capturas/Marcha_PV08.png) |
| Seguimiento de hombro | [10 m](Capturas/Marcha_HI05.png) | [60 m](Capturas/Marcha_HV30.png) |

**Rendimiento medido** en una prueba aislada de Chromium 156 y SwiftShader por software. Las siete imágenes de 1024 × 576 tienen entre 117.600 y 617.504 triángulos y de 212 a 851 llamadas de dibujo. El tiempo de dibujo y lectura del PNG varió de 3,656 a 10,326 segundos por imagen, con sincronización de WebGL y carga concurrente. Esta prueba registra el coste de las capturas, sin estimar imágenes por segundo en una GPU convencional. Se comprobaron los dos SHA-256 cargados y las siete poses coincidieron con el registro del motor dentro de 0,00000005 m o radianes. La prueba se hizo con la variante de Casco sin 0507 antes de publicar los lotes. La copia de lectura incluye oclusión local. El sombreado puede cambiar al regenerarlo en el proyecto común.

**Geometría**. Eulogio suma 27.612 triángulos y Fernan5 suma 14.628. Son diez primitivas y 86.650 vértices reimportados sin desplazamiento máximo detectable. La diferencia máxima de longitud de arista entre UV y geometría es 0,239 mm o menos. La actualización de Eulogio redujo los 28.892 triángulos de la primera lectura. Los nombres de material internos conservan `_estudio` para que el GLB entregado sea exactamente el ensayado.

**Presencia en pantalla**. Los archivos [Peso_origen.csv](Peso_origen.csv) y [Peso_estudio.csv](Peso_estudio.csv) se obtienen mediante el proyector estático de [Presencia](../../Geometria/Presencia/ensayo.py), con una profundidad límite de 48 m y 320 × 180 muestras. No incluyen árboles, reparto ni atrezzo dinámico. Los campos `neutral_pct` cuantifican píxeles de muros que aún pertenecen a los volúmenes o la cubierta general. Se excluyen paños de estudio y superficies sin asignación. El valor puede descender incluso en paredes que siguen sin observación frontal. Las [síntesis](Sintesis_estudio.csv) son una herramienta para decidir dónde mirar y no una nota de fidelidad.

## Referencias y derechos

Consultas de 13 y 14 de diciembre de 2026. Conservar los [créditos generales](../../../Docs/Fuentes.md) y el [registro de la Subida](../LEEME.md).

* Dirección General del Catastro, 40227, edición de 21 de agosto de 2026, [edificios](https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/40/40227-SEPULVEDA/A.ES.SDGC.BU.40227.zip), [direcciones](https://www.catastro.hacienda.gob.es/INSPIRE/Addresses/40/40227-SEPULVEDA/A.ES.SDGC.AD.40227.zip) y [licencia INSPIRE](https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf). Producto derivado sin carácter oficial.
* [CNIG, fichero 12911462](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462), 13 de septiembre de 2025, pasada 7531. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Contraste con la [ortofoto expedita](../PNOA_expedita_2025.json).
* Ejes y nodos © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), disponibles con [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Se conservan las obligaciones de las bases de datos derivadas.
* Lectura privada de las vistas exteriores de Catastro, [aviso legal](https://www.catastro.hacienda.gob.es/ayuda/avisolegal.htm). Las capturas de la fuente llevan fecha EXIF de 13 de abril de 2015. Las de Eulogio 6 y Subida 3 se tomaron con catorce segundos de diferencia. Las de Fernán 5 y Subida 4, con quince segundos. Verificación de presencia y posición relativa de elementos visibles. No se incluyen imágenes, coordenadas de sus píxeles, localizadores particulares ni identificadores de parcela.
* Ayuntamiento de Sepúlveda y Junta de Castilla y León, [expediente de planeamiento](https://servicios.jcyl.es/PlanPublica/ldoc_files.do?cDocId=292892), [catálogo de edificios](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83416), pp. 191–194, 217–219. [Galería municipal](https://www.sepulveda.es/galeria-de-imagenes?com_liferay_document_library_web_portlet_IGDisplayPortlet_INSTANCE_6PCr_paramFolderId=1929876), «Sepulveda 020», sin fecha de toma comprobable. Solo lectura de datos observables. Sin originales, calcos, texturas ni copias de planos. Se excluye la CTU.

## Repetición

Los comandos se ejecutan en esta carpeta. Python 3.12 con NumPy, SciPy, Shapely 2.1 o superior, laspy y lazrs, compilador C++17, Node 24, dependencias de PrototipoWeb, Chromium y Playwright. Las verificaciones rehacen la prueba de movimiento y comprueban las firmas previas. En una nueva edición del motor se deben comparar las diferencias antes de reemplazar los registros.

```sh
python -B extraer.py /ruta/PNOA_2025_437_4573.laz datos.npy
python -B cubiertas.py datos.npy --guardar
python -B sensibilidad.py datos.npy --guardar
blender -b --factory-startup --python-exit-code 1 --python alzados.py
blender -b --factory-startup --python-exit-code 1 --python validar_blender.py
node tomar_vistas.mjs --comprobar
node tomar_vistas.mjs --estudio --comprobar
python -B cribar.py
python -B marcha_web.py --ancho 1024
```

[Formas.json](Formas.json) y [Ajuste.json](Ajuste.json) permiten reconstruir las mallas sin volver a obtener la nube. Las variables de entorno `PINTAR=Eulogio_Conjunto,Eulogio_Entrada,Fernan5_Hastial`, `PORCENTAJE=84`, `MUESTRAS=20` solicitan las tres vistas de Blender. Para repetir la comparación histórica exacta de presencia se requiere también la carpeta anterior de Casco con 0507, mediante `--base-con-0507`. Las tablas originales se conservan. Los controles del visor crearon una copia temporal en memoria y bloquearon las demás solicitudes. [promover.py](promover.py) documenta la copia ya autorizada de estos dos GLB por suma de comprobación y preserva los archivos que difieran.
