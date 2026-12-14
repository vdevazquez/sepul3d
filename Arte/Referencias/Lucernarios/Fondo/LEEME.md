# Doce tejados sobre la ladera sur

**[Comparar once vistas en Blender](Comparar.html)** · [Modelo incorporado](../../Fondo_ensayo.blend) · [Medidas de la malla](Control.json) · [Visibilidad de cada paño](Alcance.json) · [Direcciones cotejadas](Calles.csv)

El cambio se aprecia desde el torreón sur y, de forma mucho más limitada, desde la abertura de la esquina entre las dos plazas. En el recorrido peatonal el pretil de Los Fueros tapa casi toda la ladera. **Las doce piezas conservan su huella. La altura, la forma de cada tejado y la pared que lo sostiene se han ajustado. Faltan los huecos y acabados de fachada.**

## Qué se ve desde el recorrido

Los resultados corresponden al montaje de control con el pretil de Los Fueros. Las vistas anteriores y actuales de cada pareja comparten el mismo suelo, posición e iluminación. Las cifras provienen de los triángulos opacos de Blender, sin personaje, interfaz, transparencias ni posproceso. La aproximación no incluye la oclusión temporal de la vegetación o los vehículos.

| Control | Resultado |
|---|---|
| 514 vistas de ida y vuelta, seis trayectos, una posición cada 2 m y en los extremos | Sólo diez vistas reciben algún píxel de estas piezas, todas en la vuelta del Enlace. En ningún caso aparecen las fachadas de Sancho García 21, 27 o San Gil 1T. De 0732 se ve un máximo de 22 píxeles de tejado en EV108. De 0280 se ven partes de la fábrica en EV122 y EV128. |
| 257 giros desde las mismas posiciones | Con el encuadre centrado en 0726, 0727, 0732 y 0781 sólo seis posiciones dejan pasar una pequeña franja de teja de 0732. El giro interviene en el encuadre, sin mover la posición del observador. |
| 87 cámaras de perspectiva centrada de la escena 03 | Sólo C29 permite ver parte de San Gil. La pared de 0779/2 ocupa 1.406 píxeles, la de 0744/4 ocupa 234 y la de 0781/2 ocupa 35. Se excluyen C17 y C48 por su proyección diferente. |
| Cámara sobre el torreón sur | Las doce piezas pasan de 47.634 a 45.072 píxeles, entre ellos 15.734 de teja. La vista alcanza 0732/2 y /3, así como 0781/2 y /3. De 0726 y 0727 se ven las cubiertas. No se presupone acceso público al punto de observación. |
| Cámara aérea sobre el Trigo | De 24.267 a 36.981 píxeles. Incluye 7.503 píxeles de 0726/0 y 11.597 de 0727/0. |
| 22 controles de posición y cruce | Ninguna cámara a menos de 25 cm de la nueva malla en su campo visual. Se incluyeron miradas tangentes a los ejes de San Gil y Sancho García y comprobaciones laterales y en altura. |

En [Alcance.json](Alcance.json) el prefijo F identifica una arista de pared y T identifica cubierta y canto. La prueba de ruta usa 640 × 360, apertura vertical de 56° y alcance de 3.500 m. Se leen las poses de [Sectores_camaras.csv](../../../Geometria/Presencia/Sectores_camaras.csv). Las vistas de giro, de estudio y de [Oclusiones.json](Oclusiones.json) usan 1280 × 720. EV114 muestra dos píxeles de teja a la primera resolución y ocho a la segunda. Se cuentan incluso los impactos submétricos. El resultado no implica que puedan distinguirse detalles a simple vista. La primera inspección, anterior al pretil, daba mucha más visibilidad a las casas. Se repitió con el cierre montado.

## Control sobre la malla exportada

La comparación usa el [GLB de estudio](Cubiertas.glb). El [registro de integración](Integracion.json) comprueba que el bloque binario, la traslación de los nodos y las dos primitivas coinciden con [Fondo_ensayo.glb](../../Fondo_ensayo.glb). En total son 1.280 triángulos. Se conservan los sólidos originales para colisión. No se añaden obstáculos ni se abren portales.

Hay **849 observaciones de reserva** fuera del ajuste. La mediana del error vertical absoluto baja de 87,3 a 2,1 cm y el percentil 95, de 6,316 m a 8,6 cm. En una pasada superpuesta, **5.817 observaciones** dan 5,3 y 14,9 cm respectivamente sobre la malla nueva. Los máximos son 9,59 y 10,59 m. Las fachadas, objetos próximos y retornos bajos se conservan en la estadística. No es una estimación del error horizontal de Catastro ni de la precisión de los accesos.

| Parte | Cubierta | Cota local mínima a máxima en m | Reserva | P95 en m | Pasada superpuesta | P95 en m |
|---|---|---:|---:|---:|---:|---:|
| 0280 | 2 planos | 59,99 a 61,59 | 36 | 0,086 | 203 | 0,183 |
| 0442 | 2 planos | 47,32 a 48,71 | 73 | 0,066 | 428 | 0,189 |
| 0444 | 1 plano | 46,39 a 47,14 | 30 | 0,061 | 155 | 0,144 |
| 0479 | 2 planos | 60,59 a 62,19 | 35 | 0,175 | 203 | 0,088 |
| 0480 | 2 planos | 58,78 a 60,10 | 29 | 0,077 | 185 | 0,081 |
| 0487 | 2 planos | 53,94 a 55,44 | 91 | 0,052 | 799 | 0,121 |
| 0726 | 2 planos | 63,25 a 65,18 | 59 | 0,064 | 526 | 0,127 |
| 0727 | 3 planos | 63,19 a 65,14 | 111 | 0,063 | 1.112 | 0,155 |
| 0732 | 4 planos | 70,26 a 72,42 | 255 | 0,056 | 1.914 | 0,116 |
| 0744 | 2 planos | 69,97 a 71,73 | 83 | 3,757 | 292 | 0,105 |
| 0779 | Superficie local | 70,49 a 72,68 | 34 | 0,133 | Sin datos | — |
| 0781 | 1 plano | 68,71 a 70,30 | 13 | 0,073 | Sin datos | — |

- **0744 conserva un desacuerdo importante.** En el conjunto de ajuste y reserva hay 31 retornos situados más de 1 m por debajo de los faldones. Todos están a menos de 86 cm del borde. El P95 en el interior a más de 1 m del límite es 9 cm. La otra pasada confirma la pendiente. Sigue pendiente medir la entrega de fachada y cubierta en ese margen.
- **0779 exige más comprobaciones.** La cubierta está clasificada en parte como vegetación. Se ensayó la continuidad de la superficie con los ecos de las clases 5 y 6. Los remates locales y el encuentro con el edificio contiguo siguen sin verificar. En 0781 la reserva es pequeña.
- **Bordes y paso.** Se verificaron 7.780 puntos de contacto a intervalos máximos de 5 cm, 2 mm por dentro del perímetro. Cada arista de ambos sólidos pertenece a dos caras. La diferencia simétrica de huella es menor de 0,001 m² por pieza. La suma de solapes con vecinos por redondeo de la exportación es 0,000126 m².
- **Calzada.** Se midieron 190 ejes sin túnel y 4.872 posiciones próximas al conjunto cada 20 cm sobre el eje y a 40 cm a cada lado. La distancia horizontal mínima al eje es 0,829 m y en las muestras laterales, 0,432 m. Ninguna de esas muestras invade la banda de 30 cm. El contorno de 0732 queda a 12,4 cm en planta del eje subterráneo más próximo. No se deduce de ello el gálibo del túnel.
- **Fuera del lote.** 0731 se mantuvo intacta por el cruce de la proyección del túnel. También se excluyeron 0733 por discontinuidades de cubierta, 0702 y 0703 por dudas sobre los niveles y la pasada de contraste, y 0705 por el encuentro con el suelo. [Propuestas.json](Propuestas.json) conserva alternativas de estudio. Los doce números del [manifiesto](../../Fondo_ensayo.json) son la referencia de integración.

## Alzados observados y límites

Se contrastaron los contornos DGC con las direcciones de los inmuebles. La distancia de un punto de dirección a una línea sirve para localizar el inmueble. El umbral requiere evidencia aparte. Las observaciones que siguen se hicieron sobre vistas exteriores de la consulta institucional de Catastro con fecha de toma **13/04/2015**. No se distribuyen los documentos, fragmentos ni sus direcciones de consulta.

| Dirección | Observación de la época | Qué queda por verificar |
|---|---|---|
| Sancho García 27, 0726 y 0727 | Gran portón con tres luces superiores, acceso peatonal, bajante y huecos en dos niveles. Fábrica clara de piedra. | Deslinde de los ejes entre ambas partes y nivel del escalón. La foto no documenta el retorno 0727/3. Cruce catastral parcial del inmueble. |
| Sancho García 21, 0732 | Cinco ejes en dos niveles con entrada central, líneas de instalaciones, farol y acceso con baranda tras el pretil. | La dirección se separa 7,71 m de la línea. El edificio tiene un tercer nivel según Catastro. El frente del este y el testero contiguo que se ve a la izquierda no acreditan el reverso oeste ni el extremo norte. |
| San Gil 1T, 0781 | Entrada junto al extremo alto de la pendiente y ventana en el retorno. Tejado a una vertiente. | La imagen muestra trabajos y andamios. El contorno y la caída concuerdan con 2025, pero el estado final y los niveles interiores son inciertos. |
| San Gil 5, 0779 | Puerta, dos ventanas con antepechos de metal, zócalo irregular y cableado en un lado. Un fragmento del otro muestra farol, bajante y balcón. | El paño visto desde C29 está casi de perfil en la consulta. No se extrapola el resto de la fachada. |
| San Gil 8, 0744 | Acceso, ventanas con persianas, bajante y cableado. El catálogo municipal registra un hastial con vuelo y ménsulas. | El cotejo no resuelve la correspondencia de todos los lados ni las alturas. Comprobar las aperturas actuales en ambos extremos. |
| Plaza de la Virgen de las Pucherillas 3, 0480 | Puerta, ventana, farol y rampa con baranda. | La foto orientada al portal no cubre la arista que antes se veía por la izquierda de IV326. |

La vista de San Gil 3 tampoco despeja el lateral del 5. En el [catálogo de protección de Sepúlveda](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83416) se revisaron, entre otras, las páginas 311, 313 y 345. El fichero de 2015 no fecha individualmente sus fotografías. Por respeto a la discrepancia entre frentes y entre fechas se mantienen los paramentos sencillos y sin vanos.

Para levantar las caras pendientes, usar desde la vía pública sendas vistas frontales y oblicuas de las aristas /2 y /3 de 0732, /3 de 0727 y /2 de 0779. Registrar fecha, ejes de huecos, altura entre suelo y alero en ambos extremos, quiebros del pretil, vuelos y anchura de paso. Mantener fuera de cuadro interiores, personas, rótulos y matrículas. Incorporar imágenes únicamente con autorización de reutilización.

## Reproducción

Se emplea ETRS89 / UTM 30N. Las coordenadas locales de Blender son E − 437250, N − 4572050, H − 900, en metros. El GLB exporta X, Z, −Y con estas traslaciones ya incorporadas en los nodos.

El [censo de partida](Campo.json) corresponde a la maqueta de control previa a sustituir las piezas. Se estudiaron 25 partes con al menos 1.000 píxeles en alguna de las dos cámaras altas. [campo.py](campo.py) conserva ese censo y escribe un fichero diferente al abrir un montaje posterior. La [selección de planos](Planos.json) parte del interior erosionado 40 cm y aparta uno de cada cinco retornos después de una permutación reproducible. Se comparan combinaciones de hasta cuatro planos con penalización por complejidad. El perímetro se corta en planta y se comprueban por separado los [apoyos](Apoyos.json) y las reservas. El diagnóstico de los casos con retorno extremo participa en la selección de las doce piezas.

Desde esta carpeta con Python 3, NumPy 2, SciPy, Shapely 2.1, laspy, lazrs, Blender 4.3.2, compilador C++17, Chromium y Playwright. Los ficheros pequeños ya permiten construir los dos modelos sin descargar la nube. Para repetir el ajuste desde datos brutos, obtener los ZIP públicos de direcciones y edificios de la edición 40227 y la [tesela 437-4572](../../../Precision/Teselas_2025.json) con los hashes comprobados en los programas.

```sh
python nube.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4572_NPC01.laz /tmp/sur.npy
python direcciones.py /ruta/dir.zip /ruta/bu.zip ../../../../BaseOriginal
python planos.py /tmp/sur.npy
python diagnostico.py /tmp/sur.npy
python preparar.py /tmp/sur.npy
blender -b --factory-startup -t 1 --python-exit-code 1 --python modelo.py
blender -b --factory-startup -t 1 --python-exit-code 1 --python ../../modelo_fondo.py
python control.py /tmp/sur.npy
python comprobar.py
python camaras.py
blender -b ../../../Geometria/Estudio_Sepulveda.blend -t 1 --python-exit-code 1 --python comparar.py
blender -b ../../../Geometria/Estudio_Sepulveda.blend -t 1 --python-exit-code 1 --python alcance.py
HILOS=1 MUESTRAS=4 PORCENTAJE=65 blender -b ../../../Geometria/Estudio_Sepulveda.blend -t 1 --python-exit-code 1 --python vistas.py -- Torre Aerea C29 EV114 IV326 Lateral SG1 SC21 SC27 Paso27 PasoGil
python lamina.py
python probar_comparador.py
```

La lectura principal de alcance se hizo con la escena 03 del archivo de hash iniciado por 5b608110, la geometría de 0551 y las doce cubiertas. Las tomas del sector más bajo y C29 se prepararon antes de montar el pretil y se comprobó que las caras y recuentos visibles de las doce piezas coincidían entre ambos estados. Se repitieron las dos tomas de la ruta y las de las cámaras altas una vez instalado el pretil. Un montaje posterior puede modificar las máscaras por oclusión ajena al lote. Los renders son de inspección, con muestras bajas y grano visible.

## Fuentes y licencias

- Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. [Metadatos y condiciones](../../../Precision/LEEME.md).
- Dirección General del Catastro, AD y BU de Sepúlveda 40227. Elaboración propia sin carácter oficial. Se conservan sólo los nombres públicos de vía y portal. No se han empleado datos CTU.
- © Colaboradores de OpenStreetMap. [ODbL](https://www.openstreetmap.org/copyright). Las referencias de los ejes y las direcciones administrativas pueden diferir.
- La Casa Consistorial se representa según [la fotografía de Rastrojo del 11/10/2025](https://commons.wikimedia.org/wiki/File:Casa_consistorial_de_Sep%C3%BAlveda.jpg), CC BY-SA 4.0. Las interpretaciones y capturas de Blender se ofrecen bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Créditos del entorno](../../../../Docs/Fuentes.md).
