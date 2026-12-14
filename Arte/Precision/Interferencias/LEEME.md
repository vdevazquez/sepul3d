# Subida El Salvador y Plaza del Trigo · Suelo junto a las fachadas

**Hay una muesca en el suelo del juego junto a Parte_0530.** Queda a 3,47 m del eje de la Subida. Elvira completó el ascenso y el descenso. Al correr muy cerca de la fachada se detuvo en 7 de 14 ensayos. A pie pasó en los 14. La zona revisada de la Plaza del Trigo carece de una anomalía comparable. Sí falta apoyo LiDAR junto a Parte_0542, en la salida de la plaza.

[Ver la esquina de 0530](Contacto_0530.png) · [Localizar zonas sin apoyo](Apoyo.png) · [Examinar las mediciones](Control.json) · [Abrir el registro de movimiento](Prueba_web.json)

Este control deja intactos el terreno y las colisiones. La prioridad de medición es el encuentro del pavimento con la esquina 0530. El LiDAR recoge dos niveles y la malla de medio metro interpola entre ellos. Para distinguir un quiebro real, una diferencia de alineación y un artefacto de clasificación hacen falta secciones terrestres a ambos lados de la esquina.

## El contacto en 0530

La [arista catastral](../../Geometria/Tramos_DGC.csv) F0530-00-000 parte de X −1,96, Y 15,69 y termina en X −4,42, Y 20,33. La distancia `d` se mide desde el primer extremo hacia el norte. Las [cinco líneas de perfil](Contacto_0530.csv) se sitúan en la propia fachada y a 5, 10, 27,5 y 50 cm hacia el exterior.

- A **d = 4,70 m**, en X −4,1615, Y 19,8425, la malla da cota 992,808 m en la fachada y 993,814 m a medio metro. La diferencia es de 1,006 m. La proyección al eje de la subida cae a 31,929 m del arranque.
- El vértice de malla X −4, Y 20 queda 21,65 cm dentro de la huella y a cota 992,330 m. En los triángulos que llegan al vértice hay dos retornos de clase 2 a 991,395 y 991,530 m. En el exterior hay retornos a 993,810 y 993,849 m. La clasificación inicial y la proyección catastral admiten incertidumbre en ambos grupos.
- Los dos únicos residuos verticales superiores a 30 cm se dan en X −4,652, Y 20,856 y X −4,896, Y 20,759. La malla pasa 0,968 y 0,304 m por debajo de los retornos de clase 2. Son discrepancias entre la malla y sus observaciones de origen. Se desconoce la exactitud absoluta de estas cotas.
- Las 22 inversiones locales de pendiente de más de 10 cm se concentran entre X −5,9 y −3,9 e Y 19,1 y 21,8. La mayor alcanza 27,4 cm. Las aristas vecinas F0530-00-001 y F0530-00-007 también superan el umbral de revisión longitudinal. Cerca del inicio de la subida, F0534-00-000 presenta una diferencia transversal de −28,5 cm a 27,5 cm de la cara en X 18,99, Y 6,48. Su origen físico sigue pendiente de medición.

### Efecto al caminar y al correr

La [prueba de movimiento](verificar.mjs) utiliza el [motor del juego](../../../PrototipoWeb/motor.js) a 60 Hz en la capa de ensayo, con árboles y vehículos activados. Arranca en reposo a d = 3,00 m o 5,25 m, con la dirección paralela a F0530-00-000. Se aplica avance continuo hasta llegar al otro extremo o permanecer 15 pasos sin avanzar. La distancia al muro se mide desde el centro de Elvira. Su radio de colisión es de 27,5 cm.

| Distancia al muro | A pie | Carrera hacia el norte | Carrera hacia el sur |
|---|---|---|---|
| 27,51, 30 y 35 cm | Pasa en ambos sentidos | Se detiene a d = 4,495 m | Se detiene a d = 4,578 m |
| 40 cm | Pasa en ambos sentidos | Pasa | Se detiene a d = 4,578 m |
| 45, 50 y 75 cm | Pasa en ambos sentidos | Pasa | Pasa |

En los siete casos bloqueados, el avance habría supuesto un salto de cota de 11,54 a 17,17 cm en un paso de simulación. El [control de movimiento](../../../PrototipoWeb/geo.js) limita a 9 cm esos pasos. La comprobación de planta descartó muros y obstáculos en el punto de destino. El bloqueo depende de la velocidad, el intervalo de actualización y el punto de arranque. Los ensayos acotan el comportamiento del juego. La anchura y transitabilidad reales están por medir.

Los cuatro recorridos automáticos de control terminaron sin atasco, con la cámara por encima del terreno en todos los pasos. La simulación se ejecutó en Node, sin renderizado. Los tiempos son de juego.

| Trayecto | Desde y hasta en el eje | Duración | Cambio vertical máximo por paso |
|---|---|---:|---:|
| Subida a pie | 0,00 a 92,73 m | 80,68 s | 1,39 cm |
| Descenso a pie | 92,53 a 0,10 m | 68,12 s | 1,64 cm |
| Trigo con ramal | 2,16 a 32,06 m | 18,30 s | 0,17 cm |
| Trigo a pie en sentido inverso | 31,86 a 0,10 m | 19,43 s | 0,17 cm |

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
- Se retiraron del recuento en planta las huellas catastrales, el [mobiliario modelado del Trigo](../../Referencias/mobiliario_trigo.json) y la banda de 2,25 m junto al [frente ya estudiado de la cárcel](../../Geometria/control_pie_carcel.json).
- La retícula de 10 cm mide apoyo, huecos y cambios locales de pendiente. Una inversión se registra si el centro supera a los dos vecinos en una dirección o queda por debajo de ambos. Se toma la menor de las dos diferencias absolutas y el máximo entre los dos ejes y las dos diagonales. Los grupos de celdas sin apoyo se conectan por lados.
- Los [29 fragmentos de fachada](Frentes.csv) suman 7.047 muestras longitudinales cada centímetro. Se conservan series de al menos diez muestras con espacio exterior a 5 y 275 mm. Se revisan saltos de más de 2 cm por centímetro de avance o diferencias de más de 25 cm entre fachada y paralela a 27,5 cm. La diferencia firmada es cota exterior menos cota en la fachada. Estos umbrales sirven para encontrar casos de estudio.
- La verificación en JavaScript reconstruye los perfiles desde los anillos originales, comprueba los identificadores, las 2.635 cotas del contacto y las estadísticas de los frentes. En 4.362 comparaciones numéricas, la diferencia máxima con los resultados Python quedó por debajo de 0,051 mm, compatible con el redondeo de los archivos. Este acuerdo solo comprueba la implementación.

| Área cubierta | Puntos en retícula | Retornos de suelo exterior | Residuo absoluto mediano / p95 | Máximo | Máximo a 1,40 m o menos del eje |
|---|---:|---:|---:|---:|---:|
| Subida, 689,74 m² | 68.977 | 2.485 | 1,78 / 5,63 cm | 96,78 cm | 16,44 cm |
| Trigo, 379,30 m² | 37.932 | 1.841 | 1,36 / 4,44 cm | 14,35 cm | 6,15 cm |

En Trigo, la mayor diferencia transversal de fachada fue de 6,01 cm y la inversión máxima de la retícula fue de 3,4 cm. Queda fuera del control la franja de la cárcel ya mencionada. El muestreo discretizado puede omitir anomalías estrechas. Un residuo pequeño tampoco acredita la fidelidad de una zona sin retornos.

## Reproducción y fuentes

La prueba se hizo sobre [suelo2025.json](../../Nube/suelo2025.json), SHA-256 `2854263d525eae95228fce7cd4819b48023db3e054a1a74e736ae111c94ab9d7`. Los controles JSON incluyen los identificadores de los datos. Desde esta carpeta, en una copia de trabajo, usar Python 3.11 o posterior con NumPy, SciPy, Shapely 2, laspy[lazrs] y Matplotlib. Se probó Node 24. Las [teselas de 2025](../Teselas_2025.json) 437-4573 y 437-4572 se recuperan según las [instrucciones de descarga](../LEEME.md). El dibujo y la prueba de movimiento funcionan con los archivos entregados, sin los LAZ originales.

```bash
sha256sum --check SHA256SUMS
python examinar.py ../originales
python laminas.py
node verificar.mjs
```

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Vuelo del 13 de septiembre de 2025, clasificación inicial NPC01. Consulta de la [ortofoto PNOA MA 2023](../../Referencias/IGN/PNOA_2023_07_25cm.jpg), CC BY 4.0 scne.es. Huellas de la Dirección General del Catastro, INSPIRE Buildings 40227, sin carácter oficial. Ejes © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. [Fuentes y condiciones de uso](../../../Docs/Fuentes.md).
