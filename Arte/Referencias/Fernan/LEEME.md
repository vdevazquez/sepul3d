# Dos niveles en Fernán González 12

[Abrir el comparador](Comparar.html) · [Captura de revisión](Vistas/Ficha.png) · [Malla de Blender](../Fernan12_ensayo.blend) · [Cubierta](../../Geometria/Cubierta571_ensayo.blend) · [Manifiesto](../Fernan12_ensayo.json)

Elvira y la mula podían quedar a 1,396 m de distancia en planta y 2,837 m de diferencia de nivel junto al testero de la parte 0571. Un pretil separa la calle alta del recinto de la casa y la vía inferior. El encuentro transitable queda al sureste, al final del muro. Se conserva la referencia cartográfica de ambas vías.

La [escena de comparación](Camaras.json) reúne los dos componentes arquitectónicos y el suelo de prueba. En las vistas anteriores se retiran pretil y recinto y se muestra la rejilla previa con el mismo tejado y paño para aislar el cambio de rasante. La vista elevada es un punto de inspección. El piloto de render contiene unas pocas casas. El borde dentado al oeste, la pared opuesta y los edificios fuera del recorte requieren levantamiento propio.

## Qué se ha podido acreditar

- La consulta exterior de la DGC, del 13 de abril de 2015, y la segunda fotografía del [catálogo municipal del conjunto histórico](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83416), ficha 390, pp. 257–258, muestran la misma puerta baja, hueco menor, dos ventanas, dos balconeras, cierres verdes y frente con alero de madera. La fecha de la toma del catálogo sigue por determinar. No se conservan imágenes de consulta ni fotos pegadas al modelo.
- El [paño](../Fernan12_ensayo.glb) desarrolla conjuntamente los tramos F0571-00-006 y F0571-00-005 en 5,565 m. La puerta tiene un umbral indicativo. Los dos vuelos de las barandillas son diferentes. Nueve soportes estimados sostienen el alero. [Cubierta571](../../Geometria/Cubierta571_ensayo.json) contiene la teja y sustituye el cuerpo de la parte. Los dos lotes se usan juntos, con una sola huella catastral.
- La foto exterior permite reconocer un pretil de piedra y una pequeña cancela. La parcela INSPIRE CP de la DGC, edición de 21 de agosto de 2026, confirma el quiebro del recinto. En 2025 las medianas de los retornos seleccionados en los dos tramos de cerramiento son 87,57 y 87,55 m locales. También hay retornos elevados en las pasadas de 2018. Se han escogido muestras compatibles con la forma observada. La clasificación incluye vegetación y no acredita el material de cada retorno. **El espesor, la forma y la posición de la cancela, su altura, las carpinterías, los colores y el estado actual del portal son provisionales.** La casa y la cancela permanecen cerradas. Solo se representa el exterior. No se deduce una escalera ni se añade un paso por la finca.
- La ordenación de los retornos del 13 de septiembre de 2025 concuerda con las ortofotos PNOA de julio de 2023 y 2025. Junto al extremo sureste se distinguen la línea del muro hasta unos 14,3 m y la unión de niveles a partir de aproximadamente 14,6 m. La planta y la coronación interpolan ocho secciones. La anchura nominal de 50 cm y la coronación de los primeros 1,5 m requieren medición. La cota 85,13 m cierra los sólidos por debajo del terreno. No describe una cimentación observada.

## Ajuste del suelo

[Ajuste](Ajuste.json) · [Superficie](Pie0571.json) · [Errores y controles](Contraste.json) · [Pretil](Contorno.json) · [Parcela](Puerta.json)

Metros ETRS89 / UTM 30N, EPSG 25830. Para recuperar las coordenadas reales se suman 437.250 m al este, 4.572.050 m al norte y 900 m de altitud. El origen del perfil es la esquina local (−30,55, +75,90). La dirección u prolonga la fachada occidental hacia el sureste y v apunta hacia la calle baja. La geometría sustituye 382 celdas de medio metro, 95,50 m² en planta, por 1.908 triángulos de 1.018 vértices. Reproduce las 126 aristas del perímetro sin huecos y usa las mismas caras en el dibujo y el apoyo físico.

Se ajustó la calzada superior a 90 retornos clasificados como suelo en 2025 con una superficie cuadrática robusta. En varios metros de esa calle la clasificación emplea vegetación baja. Se reservaron los 56 retornos de esa clase para contraste. En el costado inferior se preserva la rejilla preexistente junto a la mayor parte del pie del muro. En el primer metro y medio de la finca se aproxima el apoyo entre los indicios de 2018 y los primeros puntos de 2025.

| Banda | Muestras | Error absoluto P95 anterior | Error absoluto P95 ensayado |
|---|---:|---:|---:|
| Superior, suelo de 2025 | 90 | 9,88 cm | 3,32 cm |
| Superior, clase 3 de 2025 | 56 | 114,61 cm | 5,10 cm |
| Superior, agosto de 2018 | 23 | 37,04 cm | 11,47 cm |
| Superior, septiembre de 2018 | 30 | 91,71 cm | 15,09 cm |
| Costado inferior, suelo de 2025 | 108 | 6,96 cm | 7,15 cm |

La validación por exclusión sucesiva de franjas de dos metros en la superficie alta da una mediana absoluta de 1,37 cm y P95 de 4,28 cm. El contraste histórico usa cotas originales, sin normalizar la diferencia de campaña. En el costado bajo el ajuste local tiene menos apoyo. Un punto de 2018 difiere más de un metro y coincide con la zona de cierre. Tampoco se atribuyen al suelo dos retornos de vegetación elevada de ese costado. Los datos no sustituyen una medición de campo.

## Circulación y recuperación

[Comparación por caso](Marcha.json) · [Variación de la trayectoria](Trayectorias.json) · [Trazas completas comprimidas](Trazas/) · [Ensayo original de la incidencia](../../../Pruebas/Figuras/Continuidad/Hilo/Flanco/Talud/LEEME.md)

Las pruebas aíslan el controlador de movimiento, sin instrucciones de misión ni ocupación por otras figuras. Se probaron ambos sentidos, a 30, 60 y 120 Hz, con radio de 0,275 m a pie y 0,57 m con la mula. Las velocidades fueron 0,50, 1,65 y 3,85 m/s para la persona y 0,50 y 1,77 m/s para el animal. Los tiempos de las trazas corresponden a simulación numérica, sin dibujo de fotogramas.

| Recorrido | Resultado con pretil y recinto |
|---|---:|
| Eje OSM alto 292739207 sin desvío, progresivas 54,55–75 m | 0 de 30 |
| Eje inferior 292739247, desde la progresiva 20 m al encuentro | 30 de 30 |
| Calzada superior junto al muro, margen nominal de 1 m | 30 de 30 |
| Unión de ambas por el extremo, 41,91 m | 30 de 30 |

El eje alto del mapa atraviesa la punta del muro. Para caminar a mano basta el controlador original con las nueve colisiones y la superficie corregida. Para un recorrido dirigido se aplicó [guiaAlto](guia.mjs) exclusivamente a muestras del eje alto cada 4 cm. A 0,70 m nominales del centro del muro, 18 de 30 intentos terminan. A 0,85 m pasan los 30 con solo 2,2 cm de holgura mínima para el radio de mula. Con 1 m pasan los 30 y quedan 17 cm para ese radio. La trayectoria se aparta hasta 1,084 m de la polilínea. No se modifica la vía real. La guía es una prueba opcional, independiente de las entradas normales del jugador. Los dos recorridos y la línea original permanecen comparables.

Se intentaron 6.384 cruces directos y oblicuos en ambos sentidos. Antes de incorporar el pretil se completaban 5.027. Con el pretil se excluyen 48 posiciones iniciales en colisión y no se completa ninguno de los 6.336 restantes. Al cerrar la finca, 900 comienzan dentro de un obstáculo y ninguno de los otros 5.484 completa el cruce. La comparación usa seguimiento de segmento y detiene el ensayo si el centro se aleja más de 25 cm de su objetivo. Las filas de cruces añaden la abscisa y la oblicuidad antes de los campos comunes de marcha. El control del equipo de figuras sobre 3.639 cargas previas identifica 2.904 reubicaciones, con 85 parejas artificiales ya situadas en pendientes fuertes fuera de las huellas. La adaptación de partidas es un trabajo separado del controlador de marcha.

## Reproducción

En una copia de trabajo, con Python, NumPy, SciPy, Shapely 2, Node 24 y Blender 4.3.2. Para usar las teselas originales hacen falta laspy y lazrs. El lector de contraste también acepta la tercera cobertura centimétrica del proyecto sin argumentos. En ese caso el redondeo afecta a la selección del borde y a los indicadores. Los resultados publicados usan los LAZ originales.

```sh
python -B rasante.py
python -B contraste.py
python -B contraste.py 437_4573.laz 436_4574.laz verificacion.json
node marcha.mjs Base 1.41 prueba_inicial.json
node marcha.mjs Recinto 1.41 prueba_cruces.json
node marcha.mjs Recinto 1 prueba_marcha.json
blender -b -t 1 --disable-autoexec --python-exit-code 1 -P modelo.py
python -B comparar.py
python -B verificar_visor.py
```

La variable SALIDA_FERNAN permite especificar una carpeta existente distinta para Blender. CONJUNTO_FERNAN=1 incorpora los cuerpos adyacentes de control en Comparacion.blend. El comparador se comprobó con Chromium y Playwright sin peticiones externas a 1440 × 960 y 390 × 844. [Resultado](Visor.json).

[Procedencia, licencias y fechas de vuelo](../../../Docs/Fuentes.md). Dirección General del Catastro 40227, producto derivado sin carácter oficial. Ejes © colaboradores de OpenStreetMap, [ODbL 1.0](https://www.openstreetmap.org/copyright). Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022–2025, CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.
