# Subida El Salvador y Plaza del Trigo · Suelo junto a las fachadas

**Elvira completa los 28 recorridos frente a Parte_0530 y los 160 ensayos con el rumbo inicial de la linde hasta 9 m.** Con el primer ajuste aún se detenía en 13 de las 20 carreras junto al tramo de 2,20 m. El ajuste ampliado resuelve esas detenciones. La subida y la bajada por el eje mantienen los mismos tiempos. Hay un límite más al norte, junto al cambio de dirección de la parcela, a unos seis metros del eje de la Subida.

[![Perfiles de fachada y puntos donde se detenía Elvira en el primer ajuste](Comparacion_0530.png)](Comparacion_0530.png)

[Referencia regular](Control.json) · [Antecedente A](Control_antecedente.json) · [Ensayo B integrado](Control_integrado.json) · [Movimiento en las tres superficies](Prueba_web.json) · [Zonas sin apoyo](Apoyo.png)

## Qué se ha integrado

El vuelo PNOA de 2025 recoge dos niveles a ambos lados de la esquina. La pieza B distingue el nivel de la calle del patio más bajo. Reemplaza 104 celdas de la malla de medio metro en una superficie de 26 m². Las mismas caras alimentan la [consulta de altura](../../../PrototipoWeb/borde.js) y la [representación de la superficie](../../../PrototipoWeb/talud.js).

| Superficie de control | Celdas reemplazadas en 0530 | Apoyos de la pieza | Vértices / triángulos | Uso |
|---|---:|---:|---|---|
| [Malla regular](../../Nube/suelo2025.json) | 0 | — | — | Referencia de 2025 anterior al ajuste. El [MDT05 original](../../../BaseOriginal/Base_Sepulveda/MDT05.json) es otra superficie. |
| [Primer ajuste A](../../Subida/Pie0530.json) | 25 | 15 | 59 / 96 | Antecedente conservado para comparación. |
| [Ampliación B](../../Subida/Pie0530B.json) | 104 | 55 | 211 / 350 | Pieza activa en el juego. Sustituye por completo a A. |

Los [apoyos y planos de la pieza B](../../Subida/control_0530b.json) y la [separación por parcela](../../Subida/contraste_0530.json) permiten tratar la muesca como una mezcla de alturas en la interpolación. El resultado depende del vuelo, de la clasificación inicial y de la proyección catastral. Faltan medidas terrestres del encuentro con el pavimento, de la cara entre ambos niveles y de su continuidad al norte. Esta comprobación solo escribe los resultados de esta carpeta.

## El contacto en 0530

### Referencia regular

La [arista catastral](../../Geometria/Tramos_DGC.csv) F0530-00-000 parte de X −1,96, Y 15,69 y termina en X −4,42, Y 20,33. La distancia `d` se mide desde el primer extremo hacia el norte. Las [cinco líneas de perfil](Contacto_0530.csv) se sitúan en la propia fachada y a 5, 10, 27,5 y 50 cm hacia el exterior.

- A **d = 4,70 m**, en X −4,1615, Y 19,8425, la malla da cota 992,808 m en la fachada y 993,814 m a medio metro. La diferencia es de 1,006 m. La proyección al eje de la subida cae a 31,929 m del arranque.
- El vértice de malla X −4, Y 20 queda 21,65 cm dentro de la huella y a cota 992,330 m. En los triángulos que llegan al vértice hay dos retornos de clase 2 a 991,395 y 991,530 m. En el exterior hay retornos a 993,810 y 993,849 m. La clasificación inicial y la proyección catastral admiten incertidumbre en ambos grupos.
- Los dos únicos residuos verticales superiores a 30 cm se dan en X −4,652, Y 20,856 y X −4,896, Y 20,759. La malla pasa 0,968 y 0,304 m por debajo de los retornos de clase 2. Son discrepancias entre la malla y sus observaciones de origen. Se desconoce la exactitud absoluta de estas cotas.
- Las 22 inversiones locales de pendiente de más de 10 cm se concentran entre X −5,9 y −3,9 e Y 19,1 y 21,8. La mayor alcanza 27,4 cm. Las aristas vecinas F0530-00-001 y F0530-00-007 también superan el umbral de revisión longitudinal. Cerca del inicio de la subida, F0534-00-000 presenta una diferencia transversal de −28,5 cm a 27,5 cm de la cara en X 18,99, Y 6,48. Su origen físico sigue pendiente de medición.

[Ver la muesca antes del ajuste](Contacto_0530.png)

### Ensayo integrado

Las [cinco líneas de A](Contacto_0530_antecedente.csv) coinciden con las [cinco de B](Contacto_0530_integrado.csv) en las 2.635 cotas publicadas de esta arista. En la misma posición de la fachada a d = 4,70 m, la cota sube 1,003 m. La diferencia entre la fachada y la paralela a 50 cm pasa de 100,60 a 3,80 cm. La tabla expresa cotas absolutas del modelo en metros. Se conservan decimales para poder comprobar la interpolación.

| Superficie | Fachada | A 5 cm | A 10 cm | A 27,5 cm | A 50 cm |
|---|---:|---:|---:|---:|---:|
| Malla regular | 992,8082 | 992,9389 | 993,0697 | 993,5273 | 993,8141 |
| Ensayos A y B | 993,8109 | 993,8147 | 993,8185 | 993,8318 | 993,8489 |

En el conjunto de F0530-00-000, tras el ajuste, la mayor diferencia a medio metro se da a d = 0,35 m, donde el perfil exterior queda **23,52 cm por debajo** de la fachada. Ocurre fuera de la pieza y ya estaba en la malla regular. A 27,5 cm el máximo absoluto pasa de 78,27 a 11,85 cm. F0530-00-000 y F0530-00-001 quedan por debajo de los umbrales de revisión. F0530-00-007 y F0534-00-000 siguen pendientes. Véanse los [frentes de referencia](Frentes.csv) y los [frentes integrados](Frentes_integrado.csv).

En la retícula de 10 cm quedaron siete inversiones de más de 10 cm tras el primer ajuste A. Seis están en Y ≥ 21,5 m, junto al límite norte o fuera de la pieza. Ya existían con los mismos valores. En A apareció una inversión local de 12,25 cm en X −4,9, Y 20,9, a 34,56 cm de la linde hacia la calle. **En B desaparecen las siete**. La mayor inversión encontrada en las 68.977 posiciones de la Subida es de 9,6 cm en X −17, Y 24. La prueba de movimiento comprueba por separado si el relieve influye en el paso de Elvira.

### Los 28 recorridos frente a la fachada

La [prueba de movimiento](verificar.mjs) utiliza el [motor del juego](../../../PrototipoWeb/motor.js) a 60 Hz en la capa de ensayo, con árboles y vehículos activados. Arranca en reposo a d = 3,00 m o 5,25 m, con la dirección paralela a F0530-00-000. Se aplica avance continuo hasta llegar al otro extremo o permanecer 15 pasos sin avanzar. La distancia al muro se mide desde el centro de Elvira. Su radio de colisión es de 27,5 cm.

| Distancia al muro | Carrera al norte en la referencia | Carrera al sur en la referencia | Carrera en A y B |
|---|---|---|---|
| 27,51, 30 y 35 cm | Se detiene a d = 4,495 m | Se detiene a d = 4,578 m | Pasa en ambos sentidos |
| 40 cm | Pasa | Se detiene a d = 4,578 m | Pasa en ambos sentidos |
| 45, 50 y 75 cm | Pasa | Pasa | Pasa en ambos sentidos |

**A pie pasan las 14 pruebas en cada superficie.** En los siete casos bloqueados antes del ajuste, el avance habría supuesto un salto de cota de 11,54 a 17,17 cm en un paso de simulación. El [control de movimiento](../../../PrototipoWeb/geo.js) limita a 9 cm esos pasos. La comprobación de planta descartó muros y obstáculos en el punto de destino. El cambio vertical máximo aceptado en las 28 pruebas baja de 8,81 cm a 0,87 cm. El bloqueo depende de la velocidad, el intervalo de actualización y el punto de arranque.

### Los recorridos junto a la linde

La primera recta de parcela parte de X −4,238 e Y 20,411 y se dirige al noroeste. La distancia `s` se mide desde ese extremo. A los 7,138 m la linde cambia de dirección en X −7,6675 e Y 26,671. Se tomaron diez separaciones perpendiculares hacia la calle, de 27,51, 30, 35, 40, 45, 50, 75, 90, 100 y 110 cm. Se recorrió cada paralela en ambos sentidos, a pie y en carrera, desde el reposo. La linde catastral no acredita la posición exacta del muro ni la existencia de paso público.

Cada fila indica las **detenciones a pie y en carrera** en 20 pruebas de cada modo. Las tres superficies se evaluaron con el mismo código del motor.

| Límites medidos en el primer rumbo | Malla regular | Primer ajuste A | B integrado |
|---|---:|---:|---:|
| De 0,45 a 1,10 m y vuelta | 0 / 6 | 0 / 0 | 0 / 0 |
| De 0,45 a 2,20 m y vuelta | 0 / 15 | 0 / 13 | 0 / 0 |
| De 0,45 a 7,13 m y vuelta | 0 / 18 | 0 / 18 | 0 / 0 |
| De 0,45 a 9,00 m y vuelta, prolongando la recta tras el giro | 20 / 20 | 20 / 20 | 0 / 0 |

Al probar hasta 2,20 m en A, ocho carreras se detenían hacia el norte junto a Y 21,5 m. Al volver al sur, dos se detenían más allá del recorte de A y tres dentro de él. Estas tres últimas, a 27,51, 30 y 35 cm de la linde, proponían pasos verticales de 15 cm en X −4,94 a −4,91 m e Y 20,92 a 21,12 m. En B se completan los 160 recorridos de la tabla.

### Dónde vuelve a detenerse Elvira

[![Planta de la ampliación, apoyos y límite norte de las pruebas](Linde_0530.png)](Linde_0530.png)

Se hicieron tres pruebas adicionales, cada una con 20 recorridos a pie y 20 en carrera. La primera mantiene el rumbo de la recta inicial incluso después del giro. En las otras dos se toma la dirección del segundo segmento de la parcela y se vuelve a contar la distancia desde el giro. Los puntos de arranque están libres según las colisiones en planta del juego.

| Diagnóstico del límite de la pieza | Malla regular | Primer ajuste A | B integrado |
|---|---:|---:|---:|
| Prolongar el primer rumbo desde 0,45 hasta 9,50 m y volver | 20 / 20 | 20 / 20 | 9 / 9 |
| Seguir el segundo segmento desde 0,10 hasta 2,20 m y volver | 18 / 18 | 18 / 18 | 0 / 0 |
| Seguir el segundo segmento desde 0,10 hasta 3,00 m y volver | 18 / 18 | 18 / 18 | 11 / 11 |

En B las detenciones de estos tres grupos se sitúan a entre 5,91 y 6,24 m del eje de la calle. Quedan fuera de la franja de 4 m utilizada en la estadística general de la Subida. El plano señala únicamente los casos a pie. El registro `diagnostico_giro` de [Prueba_web.json](Prueba_web.json) incluye también los de carrera, la posición de cada detención y el salto propuesto. La causa inmediata en el motor es el cambio vertical superior al permitido. Queda por medir el contacto con la calle y la continuidad del nivel alto en el extremo norte.

### Tránsito por los ejes

Los cuatro recorridos automáticos de control terminaron sin atasco, con la cámara por encima del terreno en todos los pasos. Se obtuvieron los mismos resultados en las tres superficies. La simulación se ejecutó en Node, sin renderizado. Los tiempos son de juego.

| Trayecto | Desde y hasta en el eje | Duración | Cambio vertical máximo por paso |
|---|---|---:|---:|
| Subida a pie | 0,00 a 92,73 m | 80,68 s | 1,39 cm |
| Descenso a pie | 92,53 a 0,10 m | 68,05 s | 1,64 cm |
| Trigo con ramal | 2,16 a 32,06 m | 18,30 s | 0,17 cm |
| Trigo a pie en sentido inverso | 31,86 a 0,10 m | 19,53 s | 0,19 cm |

La primera prueba, con el controlador anterior, registró 80,68 s, 68,12 s, 18,30 s y 19,43 s, respectivamente. Cambió la guía de movimiento. La comparación de la tabla mantiene esa guía idéntica en las tres superficies.

## Dónde falta apoyo

El [plano](Apoyo.png) señala las celdas que distan más de 1,50 m del retorno de clase 2 más cercano exterior a las huellas. Los [grupos](Lagunas.csv) de al menos cinco celdas se numeran por superficie decreciente en cada zona. Cada posición corresponde al punto de mayor distancia del grupo. La última columna cuenta **todos** los retornos en un radio de 1,50 m de ese punto. Una etiqueta de vegetación o edificio puede ser errónea.

| Marca | X, Y locales en m | Área estimada | Suelo más próximo | Indicios en la nube |
|---|---|---:|---:|---|
| S1 · Parte_0531 | −22,2 / 33,7 | 3,69 m² | 2,71 m | 43 de vegetación |
| S2 · Parte_0527 | 10,1 / 10,6 | 1,15 m² | 1,97 m | 28 de edificio |
| S3 · margen alto | −53,8 / 41,4 | 0,37 m² | 1,85 m | 54 de vegetación |
| S4 · Parte_0530 | 7,2 / 11,0 | 0,12 m² | 1,63 m | 19 de edificio |
| T1 · Parte_0542 | 35,4 / −31,5 | 5,47 m² | 2,99 m | 18 de edificio y 2 de vegetación |

El total, incluidos los grupos menores, es de [5,41 m² en la Subida](Subida_sin_apoyo.csv) y [5,47 m² en el Trigo](Trigo_sin_apoyo.csv). En el perfil situado a 5 mm de F0542-00-030 la distancia máxima al suelo observado llega a 3,03 m. En estas zonas falta medir el contacto con el pavimento. La ausencia de observaciones puede corresponder a oclusión o clasificación. El vuelo deja sin resolver la presencia de escalones, huecos o cambios de rasante.

## Alcance y método de control

Las [máscaras del análisis](Mascaras.json) están en coordenadas locales del proyecto. X = E − 437250, Y = N − 4572050, Z = cota − 900, metros, ETRS89 / UTM 30N, EPSG 25830. Los perfiles de fachada emplean cota absoluta. [Observaciones.csv](Observaciones.csv) contiene XYZ local, clase y un indicador de suelo exterior. Se incluye un margen de 35 cm y una ampliación de 1,60 m alrededor de X −4,5, Y 20. Para buscar el retorno de suelo más próximo se usaron recortes más amplios de los LAZ.

- La Subida sigue los 92,83 m del eje OSM 292662915 en sentido ascendente con 4 m a cada lado. El Trigo sigue el eje 292739224 de 32,16 m. Su perímetro de examen enlaza frentes catastrales y corta la salida hacia Plaza de España por el extremo del eje. El límite occidental está en X 7,66. Son límites de estudio.
- Se retiraron del recuento en planta las huellas catastrales, el [mobiliario modelado del Trigo](../../Referencias/mobiliario_trigo.json) y la banda de 2,25 m junto al [frente ya estudiado de la cárcel](Exclusion_carcel.json).
- La retícula de 10 cm mide apoyo, huecos y cambios locales de pendiente. Una inversión se registra si el centro supera a los dos vecinos en una dirección o queda por debajo de ambos. Se toma la menor de las dos diferencias absolutas y el máximo entre los dos ejes y las dos diagonales. Los grupos de celdas sin apoyo se conectan por lados.
- Los [29 fragmentos de fachada](Frentes.csv) suman 7.047 muestras longitudinales cada centímetro. Se conservan series de al menos diez muestras con espacio exterior a 5 y 275 mm. Se revisan saltos de más de 2 cm por centímetro de avance o diferencias de más de 25 cm entre fachada y paralela a 27,5 cm. La diferencia firmada es cota exterior menos cota en la fachada. Estos umbrales sirven para encontrar casos de estudio.
- La verificación en JavaScript reconstruye los perfiles desde los anillos originales, comprueba los identificadores, las 2.635 cotas del contacto y las estadísticas de los frentes. En 4.362 comparaciones numéricas por superficie, la diferencia máxima con los resultados Python quedó por debajo de 0,051 mm, compatible con el redondeo de los archivos. Este acuerdo solo comprueba la implementación.

| Área cubierta | Puntos en retícula | Retornos de suelo exterior | Residuo absoluto mediano / p95 | Máximo | Máximo a 1,40 m o menos del eje |
|---|---:|---:|---:|---:|---:|
| Subida en la referencia, 689,74 m² | 68.977 | 2.485 | 1,78 / 5,63 cm | 96,78 cm | 16,44 cm |
| Subida en A y B, 689,74 m² | 68.977 | 2.485 | 1,77 / 5,61 cm | 16,44 cm | 16,44 cm |
| Trigo en las tres superficies, 379,30 m² | 37.932 | 1.841 | 1,36 / 4,44 cm | 14,35 cm | 6,15 cm |

Los dos retornos de la Subida con más de 30 cm de diferencia en la referencia son apoyos de la pieza. En un control separado se cotejaron los [55 apoyos de B](Apoyos_0530.csv) con las coordenadas XYZ de clase 2 en los LAZ originales. Incluyen los 15 de A. Solo 12 de los 55 están dentro de la máscara exterior de la Subida. En esos 55 puntos el residuo máximo es de 96,78 cm en la retícula, 4,59 cm en A y menos de 0,004 mm en B por el redondeo de los vértices. La reducción del residuo mide el ajuste al propio vuelo. Para verificar la posición real de los dos niveles hacen falta observaciones independientes.

En Trigo, la mayor diferencia transversal de fachada fue de 6,01 cm y la inversión máxima de la retícula fue de 3,4 cm. Queda fuera del control la franja de la cárcel ya mencionada. El muestreo discretizado puede omitir anomalías estrechas. Un residuo pequeño tampoco acredita la fidelidad de una zona sin retornos.

## Reproducción y fuentes

[examinar.py](examinar.py) consulta la malla por triángulos y reconstruye independientemente ambas piezas con los vértices en precisión simple. Los archivos con sufijo `_integrado` corresponden a B, los de `_antecedente` a A y sus equivalentes sin sufijo a la referencia. Los archivos de apoyo y máscaras son comunes.

[verificar.mjs](verificar.mjs) ejecuta el mismo código del juego tres veces. La versión integrada carga el motor tal como se entrega con `Pie0530B.json`. La referencia y el antecedente cargan instancias separadas de los mismos módulos en memoria. Solo se sustituye el archivo de la pieza B, por un registro vacío en la referencia y por `Pie0530.json` en A. [Prueba_web.json](Prueba_web.json) registra B en la raíz y los otros controles bajo `referencia` y `antecedente`. Se mantiene en las tres ejecuciones el [frente de la Barbacana](../../Nube/Borde.json) de 598 caras.

En B se consultaron 261.751 puntos cada centímetro en planta. Las 260.000 consultas adscritas a la pieza obtuvieron una cota de sus caras. En las 3.500 posiciones del perímetro la discrepancia máxima con la retícula quedó en 0,0037 mm. En A se comprobaron 63.001 puntos, incluidas 62.500 consultas adscritas a la pieza y 1.000 posiciones de perímetro. Algunos puntos pertenecen a los dos recuentos. La continuidad de la unión y el paso por pendientes cercanas son comprobaciones distintas.

La prueba se hizo sobre [suelo2025.json](../../Nube/suelo2025.json), SHA-256 `6e27eab72dc4c88cae7b9d4fc13fa7200ec1d586fee14f4e99e6b6c73fb74138`. Los controles JSON incluyen los identificadores de los datos. Desde esta carpeta, en una copia de trabajo, usar Python 3.11 o posterior con NumPy, SciPy, Shapely 2, laspy[lazrs] y Matplotlib. Se probó Node 24. Las [teselas de 2025](../Teselas_2025.json) 437-4573 y 437-4572 se recuperan según las [instrucciones de descarga](../LEEME.md). El dibujo y la prueba de movimiento funcionan con los archivos entregados, sin los LAZ originales.

```bash
sha256sum --check SHA256SUMS
python examinar.py ../originales
node verificar.mjs
python laminas.py
```

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Vuelo del 13 de septiembre de 2025, clasificación inicial NPC01. Consulta de la [ortofoto PNOA MA 2023](../../Referencias/IGN/PNOA_2023_07_25cm.jpg), CC BY 4.0 scne.es. Huellas y parcelas de la Dirección General del Catastro, INSPIRE BU y CP 40227, producto derivado sin carácter oficial. Ejes © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. [Fuentes y condiciones de uso](../../../Docs/Fuentes.md).
