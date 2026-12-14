# Qué se ve desde el vuelo y cómo encaja en el suelo

Abre [Comparar.html](Comparar.html) con las carpetas del proyecto en su sitio. El visor lee las dos imágenes originales del IGN. Permite ocultar los contornos, ampliar los pares y filtrar los tres casos sin apoyo suficiente. Cada recorte mide 16 × 16 m sobre la proyección ETRS89 / UTM 30N. El ancho de píxel es de 0,25 m.

El ensayo conserva los quince centros, dimensiones aparentes y orientaciones de [objetos_pnoa.json](../../../Arte/Geometria/objetos_pnoa.json). La imagen de [julio de 2023](../../../Arte/Referencias/IGN/PNOA_2023_07_25cm.jpg) da la referencia horizontal. La [ortoimagen expedita de 2025](../../../Arte/Subida/PNOA_expedita_2025.json) ayuda a interpretar cambios. Su orientación directa puede desplazar tejados, fachadas y copas. Los dos archivos de georreferenciación coinciden en la extensión 437025–437475 E y 4571825–4572275 N.

En 2025 se aprecia verde cerca de las nueve copas con apoyo LiDAR. En C09 se proyecta una cubierta sobre el centro de 2023. En C12 y C13 se ve más suelo y menos masa verde. Los tres coches tampoco repiten la misma disposición. Se mantienen los quince objetos en la capa fechada en julio de 2023. La permanencia actual, el número real de troncos, su posición dentro de la copa y la especie quedan pendientes de inspección de calle.

## Alzados de vegetación

[medir.py](medir.py) verifica las huellas SHA-256 de las dos teselas LiDAR del 13 de septiembre de 2025. En cada contorno elíptico descarta puntos retirados y clases 7 y 12. Busca clases 4 y 5 con altura mayor de 1,50 m sobre el centro del suelo e índice de vegetación de diferencia normalizada superior a 0,29. Exige 24 retornos y un 25 % de la muestra para adoptar el percentil 95 como altura. Son umbrales de trabajo propios. Para ocho sectores se interpola otro percentil 95 cuando hay al menos cinco retornos. Los huecos se completan con la altura general.

| Copa | Retornos filtrados / examinados | Altura de diseño en m | Apoyo |
|---|---:|---:|---|
| C04 | 205 / 236 | 5,92 | LiDAR |
| C05 | 181 / 183 | 8,91 | LiDAR |
| C06 | 228 / 233 | 7,57 | LiDAR |
| C07 | 350 / 454 | 10,83 | LiDAR |
| C08 | 251 / 434 | 4,56 | LiDAR |
| C09 | 3 / 30 | 4,63 | Provisional |
| C10 | 205 / 285 | 3,53 | LiDAR |
| C11 | 397 / 517 | 9,11 | LiDAR |
| C12 | 0 / 98 | 5,45 | Provisional |
| C13 | 0 / 173 | 7,08 | Provisional |
| C14 | 258 / 485 | 8,17 | LiDAR |
| C15 | 94 / 221 | 8,43 | LiDAR |

Consulta [contraste.json](contraste.json) para ver coordenadas, clases y percentiles. Las tres alturas provisionales proceden del ensayo volumétrico de 2023. El tronco, las ramas y las hojas son interpretaciones de [vuelo.js](../../../PrototipoWeb/vuelo.js). La base de cada fuste ajusta quince puntos a la pendiente y queda enterrada 14 mm en el perímetro. Las ramillas usan geometría plegada, una textura común generada por código y tres niveles de detalle. La envolvente de cada nivel respeta el máximo vertical adoptado y los límites rectangulares de los dos ejes de la copa. El recorte de transparencia puede bajar el extremo visible.

![Copa C04 en la parcela de ensayo](Capturas/barbacana.jpg)

*C04 en E 437258,50 y N 4572094,25. El terreno de la vista es un recorte de 46 m de lado sobre la rejilla LiDAR de 0,50 m. El aislamiento permite revisar la silueta y el arranque de las ramas. Las edificaciones se ocultan durante esta prueba.*

[Detalle de ramilla](Capturas/ramilla.jpg) · [Conjunto C05–C07](Capturas/jardin.jpg) · [C08](Capturas/sombra.jpg) · [C11](Capturas/subida.jpg)

## Coches y pendiente

![Los tres coches en la ladera](Capturas/aparcamientos.jpg)

*V01, V02 y V03 conservan las posiciones y los azimuts leídos en la ortoimagen de 2023. La forma de la carrocería, el sentido de marcha, las alturas de 1,44 a 1,47 m y los colores son interpretativos. Llantas, montantes, juntas, ópticas y retrovisores carecen de marcas comerciales.*

La inclinación del conjunto se obtiene de cuatro cotas bajo los ejes. Después se ajusta cada rueda con una muestra de las bandas inferiores del neumático de 32 segmentos. Se añade oclusión de contacto sobre la misma triangulación del firme en Three.js.

[apoyo.mjs](apoyo.mjs) toma después las matrices enviadas a la GPU, subdivide las caras inferiores y proyecta **387.345 puntos** al suelo visible. La desviación máxima en valor absoluto de los doce mínimos es de 0,113 mm respecto a la malla. La tolerancia del ensayo es de 1 mm. Esta cifra mide el encaje digital de superficies. La incertidumbre del terreno real es mucho mayor.

| Vehículo | Pendiente longitudinal local | Desfase del montaje horizontal inicial en el centro de las bandas | Mínimo actual por rueda, intervalo |
|---|---:|---:|---:|
| V01 | −2,33 % | −0,24 a +64,49 mm | −0,003 a +0,004 mm |
| V02 | −3,87 % | −17,99 a +71,83 mm | −0,004 a +0,004 mm |
| V03 | −4,88 % | −66,51 a +82,27 mm | −0,113 a +0,004 mm |

Un número negativo indica penetración. La medición previa reconstruye la vertical central de la cubierta del neumático de la versión horizontal, con radio 296 mm y centro a 303 mm. La medición actual usa toda la banda en la parte inferior y contempla la compensación de la suspensión. Los dos métodos dan una referencia del cambio en la escala del defecto.

[Perfil de V03](Capturas/perfil.jpg) · [Ruedas y oclusión en V01](Capturas/rueda.jpg) · [Resultados de apoyo y detalle](apoyo.json)

## Presupuesto y comprobación en navegador

En [vuelo.js](../../../PrototipoWeb/vuelo.js) las doce ruedas comparten una geometría. Los tres coches requieren ocho llamadas de dibujo y 14.004 triángulos con la oclusión puntual. Cada copa visible usa una llamada para madera y otra para las instancias de hojas. El cambio de detalle se produce a 24 y 56 m con histéresis del 12 %. El cuadro muestra los tres supuestos si todas las copas fuesen visibles al mismo nivel. Incluye los 20.448 triángulos de troncos y ramas.

| Distancia simulada por copa | Instancias de ramillas | Triángulos de vegetación |
|---|---:|---:|
| 10 m | 4.357 | 55.304 |
| 35 m | 2.429 | 39.880 |
| 80 m | 897 | 27.624 |

[Chromium 156 a 1280 × 720](Capturas/capturas.json) completó ocho vistas sin excepciones en JavaScript. Cada una tiene un primer dibujo de calentamiento y un segundo con lectura síncrona de un píxel. Con sombras, renderizado por software y otros procesos en la máquina, los tiempos fueron de 163,3 a 760,4 ms. La peor vista es un primer plano dentro del follaje de C04. El contador de dibujo incluye el recorte de suelo y las mallas visibles en el pase principal. Estas mediciones sirven para localizar costes en el banco de pruebas. Los primeros intentos sobre la villa completa se interrumpieron por la espera prolongada en la lectura de la GPU por software. El rendimiento global requiere una prueba específica en el equipo de destino.

## Mallas para el motor

[Copas.glb](Copas.glb) contiene 98.176 triángulos. Recupera los fustes y las orientaciones de los brotes del nivel intermedio. Sustituye la textura por ocho lóbulos plegados por ramilla. [Vehiculos.glb](Vehiculos.glb) contiene 12.468 triángulos con las doce ruedas ajustadas. La oclusión superficial queda a cargo del motor en esta versión.

Cada GLB usa una malla estática, un nodo identidad, un material de doble cara y color lineal por vértice. Las unidades son metros. Los ejes del glTF son +X este, +Y arriba y −Z norte respecto al origen local E 437250, N 4572050 y cota 900 m. En Blender corresponden a +X este, +Y norte y +Z arriba. [La verificación en Blender 4.3.2](importacion_blender.json) comprueba todos los vértices, las normales unitarias y los índices. Queda la comprobación visual en el editor Unreal.

## Reproducción

Ejecuta desde la raíz de Sepulveda tras instalar las dependencias con `npm ci` en PrototipoWeb. Las comprobaciones requieren Node.js 24, Python 3.11 o posterior, Playwright para Python, Chromium y Blender. La variable `CHROMIUM` permite cambiar el ejecutable del navegador.

```sh
python Pruebas/Figuras/Alzado/comparar.py
node Pruebas/Figuras/Alzado/apoyo.mjs
python Pruebas/Figuras/Alzado/capturas.py
node Pruebas/Figuras/Alzado/exportar.mjs
blender -b --factory-startup --threads 1 --python-exit-code 1 --python Pruebas/Figuras/Alzado/verificar_blender.py
```

Para recalcular las alturas con NumPy y `laspy[lazrs]`, usa las dos primeras teselas de [Teselas_2025.json](../../../Arte/Precision/Teselas_2025.json). La primera orden descarga el juego de teselas documentado en el estudio. La segunda actualiza contraste.json y cotasVuelo.json.

```sh
python Arte/Precision/recuperar.py LAZ
python Pruebas/Figuras/Alzado/medir.py LAZ/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz LAZ/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4572_NPC01.laz
```

Obra derivada de PNOA MA julio de 2023 y PNOA LiDAR, ortoimágenes expeditas, tercera cobertura 2025, CC BY 4.0 scne.es. Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. [Fuentes y condiciones de uso](../../../Docs/Fuentes.md).
