# Azogue · El pie de los pabellones

**El montículo oscuro de la izquierda procede del terreno interpolado.** Al combinar la altura de la calle con el MDT de 5 m en una zona sin ecos de suelo, la malla subía hasta tapar 95 cm del encuentro de 0583 y 0584. Se ha ensayado una rasante que sigue el lado bajo de la calle. La prueba web conserva la pendiente longitudinal, todos los ecos de suelo y el eje. Falta medir el pie real del muro.

[Comparar el Azogue](PieAzogue.png) · [Distinguir las superficies de Barbacana](Barbacana.png) · [Examinar el desnivel de Alfonso VI](Alfonso.png) · [Ver las comprobaciones](Verificacion.json)

| Vista | Toma de la ruta Z1 | Repetición Z1 | Cambio aislado | Integración AH |
|---|---|---|---|---|
| Barbacana, paso 2.700 | [1350](f001350.jpg) | [35 modelos](Referencia1350.jpg) | [35 modelos](Ensayo1350.jpg) | [39 modelos](Integrado1350.jpg) |
| Puerta del Azogue, paso 5.200 | [2600](f002600.jpg) | [35 modelos](Referencia2600.jpg) | [35 modelos](Ensayo2600.jpg) | [39 modelos](Integrado2600.jpg) |

Control del 14/12/2026. En los registros del motor, `actual` corresponde a la superficie de partida sin el recorte 0583 y `ensayo` al ajuste ya integrado en AH. Los dos nombres se mantienen para poder repetir la comparación. Las tomas históricas son independientes de las versiones posteriores del juego.

## Qué ve la cámara

En los JPEG de 1.280 × 720, U crece hacia la derecha y V hacia abajo. Se lanzaron 31 rayos en Barbacana y 44 en el Azogue sobre la primera malla visible al atravesar cada píxel de prueba. Se anotan la normal geométrica, el triángulo, el primer objeto y las coincidencias a menos de 0,1 mm en [Referencia](Referencia.json), [Ensayo](Ensayo.json), [Integrado](Integrado.json) y la [tabla común](Rayos.csv). Las texturas y la transparencia del material podrían afectar a la percepción del píxel.

| Fotograma y píxel | Primer impacto en la referencia | Interpretación y contraste |
|---|---|---|
| 2600 · 205, 316 | Suelo en X 3,207 e Y 66,849, Z 77,061 | La pendiente del triángulo es del 158,5 %. En la misma planta el ensayo da Z 76,318. El rayo llega al paramento de 0584. El grupo de modelos lleva el identificador de 0532. |
| 2600 · 210, 325 y 240, 327 | Suelo del montículo | El ensayo deja a la vista la pared de 0583. |
| 2600 · 405, 337 | Suelo y acabado de losa A05 a Z 76,696 | El punto permanece. El paño claro es una capa de pavimento independiente. |
| 2600 · 1100, 330 y 1140, 395 | Suelo en Z 76,619 y 75,721 | Los dos niveles junto al portal de Alfonso VI 1 permanecen. |
| 1350 · 150, 440 y 315, 447 | Pared vertical en F0537-00-003 | El segundo montaje identifica el modelo Ala537. Las normales de ambos montajes tienen componente vertical nula. |
| 1350 · 650, 178 | Suelo en Z 76,381 | Pavimento antes del talud. |
| 1350 · 755, 124 | Cara del talud de Barbacana | La [rotura de pendiente](../Barbacana/LEEME.md) limita la vía por el oeste. |
| 1350 · 766, 126 y 774, 100 | Piedra y teja de Remate, parte 0585 | La forma clara de la esquina de fondo combina pared y cubierta inclinada. No se ha tocado en este ajuste. |

La cámara de la toma 2600 está en (15,772, 67,591, 78,040), con Elvira a 153,24 m del inicio del eje. La repetición Z1 es idéntica en bytes a la toma original. El cambio aislado es idéntico en bytes a AH. En 1350, la repetición dibuja solo las dos vistas de control y difiere de la toma continua en la figura del peatón. Los 1.382 píxeles que varían en más de cinco niveles de canal quedan en U 720–767 y V 190–286. El cambio aislado varía como máximo en un nivel de canal respecto a la repetición. AH añade detalle a la pared izquierda de 0537. Los **75 impactos** del cambio aislado y AH coinciden en posición al redondear a 0,00001 m. [Contraste numérico](Contraste.json).

## Datos y grado de certeza

Coordenadas locales en metros. ETRS89 / UTM 30N, EPSG 25830. E = X + 437250, N = Y + 4572050 y cota ortométrica = Z + 900 m. La esquina catastral de 0584 en (3,07, 66,87) corresponde a E 437253,07 y N 4572116,87. Las distancias PK siguen el eje cartográfico de la misión en planta.

- **Causa reproducida.** La [nube del 13/09/2025](../LEEME.md) aporta [1.106 retornos](Observaciones.csv) en el entorno inmediato, de ellos 595 de clase 2. Dentro de las 24 celdas aparecen 34 de clase 6 y 5 de clase 5, todos en altura. El suelo más próximo al contorno de la pieza dista 1,053 m y a la esquina, 2,091 m. En (3,00, 67,00) la mediana de siete retornos de suelo es Z 76,281 y el MDT05 da 79,09. El peso del MDT05 alcanza el 38,75 % y explica la cota 77,37. En los [13 nudos](Vertices.csv) la fórmula de [superficie.py](../../Nube/superficie.py) reproduce la cota inicial con diferencia inferior a 5,5 mm, incluido el redondeo de la rejilla.
- **Rasante provisional.** En cada Y se ajusta un plano robusto de Cauchy, escala de 2,5 cm, sobre el lado de calle de la línea aproximada de las fachadas. Se toman retornos de clase 2 con Y a menos de 1,9 m, X desde 15 cm detrás de la alineación hasta 8,22 m y Z entre 75,60 y 77 m. Cada ajuste emplea entre 61 y 67 ecos, 123 distintos en total. Se traslada la pendiente en X desde el nudo intacto de X 4,00 de esa misma fila hasta X 3,50 o 3,00. Ese anclaje es una cota previa interpolada. La variación máxima frente al plano sin anclar es 9,51 cm. La esquina pasa de Z 77,275 a 76,324.
- **Prueba de reserva.** Al excluir del ajuste X menor de 6,95 m y estimar 16 muestras con X menor de 5,55 m, la mediana del error absoluto es 3,34 cm y el p95 queda en 10,06 cm. La reserva por franjas enteras de Y de un metro da 78 casos y p95 de 6,07 cm. Las [reservas](Reserva.csv) comparten el mismo vuelo. La precisión al pie de la pared sigue sin medir.
- **Fotografía.** Con la [cámara calibrada](../../Geometria/control_restitucion.json) de la [vista de 2025](../../Referencias/Fotografias/azogue2025.jpg), la esquina se proyecta en U −208, fuera del encuadre. En el extremo de A05 se solapan 0,0521 m² de los 2,2830 m² del paño. La máxima diferencia es 8,91 cm hacia abajo en (3,7325, 68,7704), proyectado en (39, 956). Los ocho [controles de pavimento](../../Geometria/control_umbrales.json) quedan intactos. Conviene verificar el canto de las losas.

## Pieza, cierre y movimiento

[Pie0583.json](Pie0583.json) conserva el sistema de la rejilla de 50 cm y la diagonal original. Geometría de 6 m², 24 celdas, 37 nudos y 48 caras. Se mantienen los 24 del perímetro y se modifican 13 interiores entre −1,320 y −0,194 m. El área exterior a ambas huellas mide 1,996 m². En las 23 caras interiores de tipo 1 se separan las normales para el sombreado. La esquina de 0584 dista 1,44 mm de la arista de 0583. Entre ambas huellas quedan 0,00158 m² de esas caras, íntegramente dentro de la tolerancia de 3 mm del análisis. La separación procede de las huellas suministradas y se conserva.

El mínimo del terreno en el perímetro de 0583, evaluado en todos los cruces con filas, columnas y diagonales, es Z 76,3140. El antiguo apoyo a 76,52 dejaría una abertura de 20,6 cm. [Apoyo0583.json](Apoyo0583.json) baja solo la extensión inferior del zócalo a 76,16, con solape mínimo de 15,4 cm. El arranque del volumen se mantiene a 76,85262 y el apoyo de 0584 queda igual. La comprobación de la malla visible de AH encuentra los nueve apoyos del perímetro y los 37 nudos correctos.

[Motor.json](Motor.json) usa el motor JS real a 60 Hz en memoria, retirando el recorte solo en la variante anterior. En 15.914 consultas interiores, incluidas repeticiones en juntas, no hay huecos. La mayor discrepancia en el contorno es 0,0037 mm. Se contrastaron además **9.600 posiciones** distintas con separación de 25 mm entre el lector de superficies para Blender, `bordeZ` y `height`. El máximo error numérico de las tres lecturas respecto del plano de cada triángulo es 0,00364 mm. Esa cifra mide la coincidencia entre implementaciones.

| Prueba | Referencia | Con ajuste |
|---|---:|---:|
| Ruta con cámara, tomar y soltar la mula | 6.447 pasos | 6.447 pasos |
| Maniobras de Elvira junto a la fachada, con aceleración y giro | 32 completas | 32 completas |
| Máxima pendiente absoluta entre pasos, marcha a 1,65 m/s | 46,31 % | 24,10 % |
| Máxima pendiente absoluta entre pasos, carrera a 4,20 m/s | 88,38 % | 27,42 % |
| Recorridos de prueba por segmentos con dos radios | 64 sin rechazos | 64 sin rechazos |
| Acercamientos perpendiculares, 137 por cada radio | 274 contactos | 274 contactos |
| Perfiles transversales con máximo local mayor del 60 % en esta pieza | 25 | 0 |

La ruta completa conserva exactamente la huella SHA-256 de la posición, la altura, Lope y la cámara. No pasa por la zona modificada. Los ensayos laterales añaden de 1 a 90 cm a los radios de 27,5 cm de Elvira y 57 cm de la mula, en ambos sentidos. En el primer guion aparecieron tres detenciones por un bucle producido al enlazar dos líneas paralelas de la propia prueba. Tras recortarlas en su intersección se usó el mismo itinerario en ambas superficies. Hubo 4.961 pasos de Elvira y 10.064 segmentos independientes con los dos radios, sin detenciones ni solapes. La pendiente se calcula como valor absoluto del cambio de altura dividido por el avance horizontal, con un mínimo de 0,5 mm en el denominador. Estas pruebas no miden el rendimiento gráfico ni certifican el juego en Unreal.

## Otras zonas del corredor

Se aplican dos filtros diferentes. El [análisis de caras](Corredor.json) considera una banda de 8 m desde PK 57,303 hasta 187,021, excluye caras de tipo 1 y huellas con margen de 3 mm e informa por separado del área restante al ampliar los obstáculos 27,5 cm. Ese filtro geométrico incluye algunos patios, desniveles y superficies altas. No garantiza acceso ni titularidad. Se agrupan caras separadas hasta 19 cm y se omiten grupos menores de 0,002 m². De [21 agrupaciones](Corredor_actual.csv) con pendiente mayor del 60 %, [quedan 20](Corredor_ensayo.csv). Solo desaparece la de esta esquina, 1,254 m² fuera de las huellas y 0,489 m² tras la exclusión peatonal.

La [segunda comprobación](Banda.csv) toma las dos normales al eje cada 10 cm, hasta 8 m o el primer obstáculo a 25,1 mm, y mide el cambio de altura cada 5 cm. Se conservan las 2.594 normales con al menos un paso válido. De las [247 que superaban el 60 %](Transversales_actual.csv) [quedan 222](Transversales_ensayo.csv). Las cuatro series B05–B08 alcanzan la misma esquina desde distintos PK por la curvatura del eje. El resto de registros permanece idéntico. En [Ecos_corredor.csv](Ecos_corredor.csv) se conservan los retornos a 1,10 m de los máximos por grupo, el suelo más próximo y una ventana adicional de Alfonso VI.

| Series | Evidencia y decisión |
|---|---|
| B01–B02 · PK 105,9–108,7 y 129,3–130,2 | Las normales cortan los extremos del talud. Los saltos entre niveles en pocos centímetros de planta dan pendientes extremas. Revisar la sección del muro en campo. |
| B03–B04 · PK 132,8 y 144,7–145,2 | En 0585 queda un caso aislado. En 0584 la clase 2 cercana mezcla cotas de 76,06 a 84,47 m. Faltan apoyos a ambos lados para continuar el ajuste. |
| B09 · PK 177,4–187 | Lado del jardín al salir del arco. El máximo tiene el suelo más próximo a 1,80 m. Seis ecos de clase 3 entre Z 80,53 y 80,64 y vegetación en altura. Revisar el borde del muro. |
| B10 · PK 70–71 | Encuentro del [murete de la terraza](../Terraza/LEEME.md) con dos niveles. Se mantiene la solución previa. |
| B11 · PK 145,5–152,1 | Descenso a la derecha, 13 retornos de clase 2 en Z 74,51–75,64. El desnivel tiene respaldo. Verificar los bordes. |
| B12 · PK 168,9 | Una sola normal, ante la jamba. Hay 20 ecos de edificación en el entorno y el eco de suelo más próximo dista 1,39 m. Conservar el paso interpolado entre bocas. |

### El portal de madera, a la derecha del carro

[Alfonso VI 1](../../Geometria/Alfonso_ensayo.json), F0556-00-006. Las [siete parejas de clase 2](Alfonso.csv) entre Y 77,25 y 79,85 m dan **78 a 84 cm de desnivel** en 76 a 77 cm horizontales. Cada pareja exige una diferencia de Y de 10 cm o menor. Entre las muestras y a ±10 cm de la Y media de cada sección no hay ningún retorno con Z inferior a 78 m. En el centro del grupo (9,50, 78,38) se encuentran 19 retornos de suelo en 1,10 m con Z entre 75,81 y 76,72. El salto queda bien establecido. La forma del enlace sigue abierta.

El [perfil del umbral](Umbral.csv) toma 137 puntos del recercado a 14,5 cm del frente de [modelo_alfonso.py](../../Geometria/modelo_alfonso.py). Frente al Z provisional 75,48 del hueco, la malla cubre 1,04 m en la jamba izquierda, 0,57 m en el centro y 0,18 m a la derecha. El eco de suelo más próximo a cada punto se separa entre 0,64 y 0,97 m. La ficha de la consulta de 2015 advierte de la ocultación de este pie. El recorte 0583 no modifica ninguno de estos puntos. **Pendiente de toma terrestre** con cota en ambas jambas, eje de acceso, nivel superior, nivel inferior y borde de encuentro antes de atribuir peldaños, rampa o murete.

## Reproducción

Ejecutar desde esta carpeta en el árbol completo, con Python 3.12, NumPy, SciPy, Shapely 2, Pillow, Matplotlib y Node 24. Los dos primeros comandos de control no reescriben los informes.

```bash
python -B verificar.py
python -B verificar.py --vivo
node validar.mjs
```

Para regenerar los ensayos, usar una copia de trabajo. El primer script vuelve a escribir los dos JSON usados por la escena a partir de las observaciones guardadas. Se comprueba su integridad con los SHA-256 del [registro de ajuste](Control.json).

```bash
python -B proponer.py
node validar.mjs --guardar
python -B corredor.py
python -B soporte.py
python -B laminas.py
python -B verificar.py --vivo --guardar
```

Para extraer de nuevo los retornos, obtener las teselas 437-4572 y 437-4573 de la [ficha de fuentes](../Teselas_2025.json), instalar laspy y lazrs y utilizar `python -B recortar.py carpeta_de_teselas`. El corredor usa el NPZ obtenido con [Nube/recortar.py](../../Nube/recortar.py) en orden sur y norte. Pasarlo como argumento a `python -B soporte.py ruta/nube.npz` para regenerar el recorte de 710 ecos.

Las tres mediciones visuales corresponden a copias temporales identificadas por SHA-256 en los registros. No se duplican los HTML históricos. La comparación aislada exige la compilación original Z1 con su estructura de datos. El script `ensayo.py` valida la pieza de partida, añade la nueva en memoria y modifica únicamente el apoyo 0583 en una copia. La verificación de una compilación actual puede hacerse con el último comando, sin la copia inicial. Requiere las dependencias de PrototipoWeb, Playwright, Chromium y el entorno de [browser.py](../../../Pruebas/browser.py). Crear previamente la carpeta de salida. Se usa Mesa llvmpipe y un núcleo de CPU. La carga auxiliar del lanzador de rayos puede generar un aviso por segunda instancia de Three.js.

```bash
python -B escanear.py ruta/Z1.html Referencia salida
python -B ensayo.py ruta/Z1.html salida
python -B escanear.py salida/PieAzogue_*.html Ensayo salida
python -B escanear.py ruta/Jugar.html Integrado salida
```

[reproducir.js](../../../Pruebas/reproducir.js) avanza la simulación 1/60 s por paso. Se dibujan las dos muestras correspondientes a una numeración de fotogramas de 30 por segundo. El resultado representa tiempos de simulación, sin afirmaciones de velocidad de ejecución.

## Atribuciones

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Adaptada por recorte, traslado, ajuste y triangulación. Obra derivada de MDT05 CC BY 4.0 ign.es. Huellas derivadas de la Dirección General del Catastro, INSPIRE Buildings 40227, sin carácter oficial. Ejes © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. [Condiciones](../LEEME.md#créditos-y-condiciones).

Fotografía de [Jl FilpoC, 18/02/2025](https://commons.wikimedia.org/wiki/File:Puerta_del_Azogue,_Sep%C3%BAlveda.jpg), CC BY-SA 4.0, usada mediante la calibración local. No se redistribuyen fotografías de consulta catastral. [Fuentes y condiciones del proyecto](../../../Docs/Fuentes.md).
