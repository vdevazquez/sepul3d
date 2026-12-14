# Los cinco paños de la cubierta del Ayuntamiento

[Comparar cinco vistas](Contraste.html) · [Edificio de juego](../Trigo_ensayo.blend) · [Ajuste de las posiciones](Ajuste.json) · [Verificación de la malla](Integracion.json) · [Medida del campo visible](Presencia.json) · [Doce tejados de la ladera](Fondo/Comparar.html) · [Control de las cubiertas](Fondo/LEEME.md)

**Desde la puerta se ocultan. Al cruzar la plaza se ven los cinco.** La mayor diferencia se aprecia desde arriba. La cumbrera, el alero y la altura total se mantienen. La malla de juego integra cinco rectángulos de marco oscuro y cara clara que parecen lucernarios en las vistas públicas. Su uso, transparencia, canto y material exactos requieren comprobación. No se han abierto huecos en el interior del edificio.

## Posición y nivel de certeza

En el marco local del frente 0551, la distancia **s** recorre la fachada de izquierda a derecha al mirar desde la plaza. Parte de (40,77, −41,27). El eje **v** se dirige al interior, perpendicular a la fachada. Estos ejes tienen origen en el sistema de Blender, que resta 437250 m en el Este, 4572050 m en el Norte y 900 m en altura a las coordenadas ETRS89 / UTM 30N, EPSG 25830, con cotas ortométricas.

| Observación | Resultado | Aplicación |
|---|---|---|
| [Ortofoto de julio de 2023](../IGN/trigo.json) y [expedita de 2025](../../Subida/PNOA_expedita_2025.json) a 25 cm | Hay cinco manchas claras y una separación media de 2,85 y 2,89 m en s. Respecto al ajuste, la desviación aparente en v es +2,08 y +4,82 m. | Se aprovechan el recuento y las separaciones entre centros. Tras retirar el desplazamiento común quedan diferencias máximas de 0,09 y 0,27 m. Una lectura directa de la orto de 2025 habría situado los paños en el faldón opuesto. |
| [Nube de septiembre de 2025](../../Precision/Teselas_2025.json) | De 281 ecos próximos al faldón en v entre 1,50 y 4,50 m, catorce tienen intensidad ≤ 4500. Ocho caen dentro de las cinco cajas y los catorce si se amplían 12 cm por lado. Sus bandas en v tienen medianas de 2,63 y 3,44 m. | Se centran las separaciones de la ortofoto con los ecos de baja intensidad. Los catorce se usaron en el ajuste, por lo que su coincidencia no es una validación independiente. |
| [Vista publicada el 3 de septiembre de 2026](https://elpregonerodesepulveda.es/index.php/92-noticias/11235-sepulveda-muestro-su-apoyo-a-ceuta), atribuida a Alfonso Pérez | Cinco paños bajos alineados con el frente de la plaza. El artículo se refiere al acto del día 2, sin fecha técnica de exposición confirmada. | Se ajustó una pose aproximada con 21 referencias del alzado y dos de la cresta. Los cinco centros quedaron aparte. Su error mediano es 1,77 píxeles y el máximo 5,41 sobre 600 de ancho. Se conserva la [pose estimada](Camaras.json), sin incorporar la imagen ni sus puntos de control. |

La expedita de 2025 y el láser proceden de la misma campaña. El umbral radiométrico depende del vuelo y del material. Con los umbrales de intensidad 4050, 4300, 4500, 4750 y 5200, con tres lecturas de los centros en las ortofotos y omitiendo cada paño por turno, el recorrido máximo de los centros es 5,2 cm por eje. Este resultado describe sensibilidad a esos parámetros, sin certificar tolerancia topográfica.

El ensayo sitúa los centros a **1,64 / 4,43 / 7,24 / 10,07 / 13,12 m** en s y **3,04 m** en v. Cada caja mide 1,30 × 0,88 m en planta, 0,99 m de fondo sobre la pendiente. Son valores de trabajo. La mancha clara de 2025 se extiende aproximadamente 1,29 × 1,01 m con umbral digital 150 y las bandas de retorno débil se separan 0,81 m. El ensayo resalta 69 mm en vertical como máximo para que la piel cubra los canales. La selección de materiales y el reflejo especular son interpretaciones del taller.

## Qué cambia según la cámara

| Vista | Situación | Píxeles de la propuesta visibles | Máximo en una misma columna |
|---|---|---:|---:|
| [F05](Vistas/F05_Con.png) | Foto de Rastrojo de 2025, a 11,05 m en perpendicular al alzado | 0 de 1280 × 721 | 0 |
| [Acera opuesta](Vistas/Acera_Con.png) | A 17,52 m, observador de juego a 1,65 m | 1.256 de 1280 × 720 | 7 |
| [Cámara de septiembre](Vistas/Septiembre_Con.png) | Misma posición en planta, altura estimada de 2,21 m, óptica del contraste de prensa | 639 de 600 × 450 | 6 |
| [Torreón](Vistas/Torre_Con.png) | Hipótesis 1,65 m sobre el percentil 98 del torreón sur | 3.997 de 1280 × 720 | 31 |
| [Aérea](Vistas/Aerea_Con.png) | Punto de estudio con cota local 99,10 m y campo vertical 43° | 21.754 de 1280 × 720 | 75 |

La captura de septiembre se renderiza al doble del tamaño del control de proyección. Las dos vistas altas solo sirven para inspección. No implican que haya un itinerario transitable hasta esas posiciones. Las capturas de Blender usan seis muestras por píxel y pueden mostrar grano. En una sección central a 1,65 m sobre el suelo, con solo este edificio y el campo vertical de 56° en 640 × 360, no salen píxeles de la serie a 11,50 m. A 11,55 m aparecen los primeros 55. El umbral varía con la posición lateral y la altura de cámara.

El ensayo de primer impacto usa 41 lotes y 1.790.897 triángulos del montaje de referencia. En las 62 posiciones de ida y vuelta de [Presencia](../../Geometria/Presencia/Estaciones.csv), orientadas según la tangente, se ve algún cambio en I01–I05 y V24–V31. En I05 la serie ocupa un píxel que era cielo y en V24 diez. Se incluyeron otras cuatro cámaras de control. Se excluyen personajes, vehículos y vegetación temporal. La prueba mide oclusión de caras opacas, no imágenes por segundo.

## Sello de integración

La malla completa [Trigo_ensayo.glb](../Trigo_ensayo.glb) tiene 38.984 triángulos y siete primitivas. La verificación coteja todas las coordenadas de los 38.624 triángulos anteriores más los 360 nuevos con sus repeticiones. No hay caras ajenas ni faltantes. Se conserva la huella catastral y el archivo de cuatro obstáculos es idéntico byte por byte. El [archivo adicional](Sobre0551.glb) y la [copia anterior](Anterior/Trigo.glb) se reservan para reproducir estos ensayos. Se superpondrían a la malla activa. El [Blender de detalle](Sobre0551.blend) incluye la base como colección de consulta.

Se comprobaron 57.200 posiciones cada centímetro. La menor separación vertical de las superficies superiores es 3,50 mm. El pie oscuro penetra deliberadamente en la teja, evitando luz por debajo. El punto más alto de los añadidos queda a Z 86,773 m y la cresta conserva Z 87,781 m. Cincuenta retornos a menos de 30 cm del eje de cresta arrojan mediana 4,7 cm y percentil 95 de 10,7 cm frente al encuentro teórico de los faldones. No se detectó ningún retorno sobre Z 87,80 m dentro de 0551. Los ocho altos junto a la medianera están entre 0,35 y 1,67 m fuera de la huella. No se añade otra chimenea.

## Repetir el control

Desde esta carpeta, con Python, NumPy, SciPy, Shapely, Pillow, laspy, lazrs, compilador C++17 y Blender 4.3.2. El directorio LAZ debe contener las dos teselas 437-4573 y 437-4572 con su nombre oficial y los hashes de [Teselas_2025.json](../../Precision/Teselas_2025.json). Solo los cálculos de la campaña usan las nubes. El archivo del juego se regenera con el script de la carpeta superior.

```sh
python medir.py /ruta/a/las/teselas
python camaras.py
blender -b --factory-startup -t 1 --python-exit-code 1 --python modelo.py
blender -b --factory-startup -t 1 --python-exit-code 1 --python ../modelo_trigo.py
python comprobar.py
python visibilidad.py
MUESTRAS=6 HILOS=2 blender -b ../../Geometria/Estudio_Sepulveda.blend -t 2 --python-exit-code 1 --python vistas.py -- Torre Acera Aerea Septiembre F05
```

El control fotográfico de prensa es una interpretación manual. No se distribuye el ajuste a los puntos de esa foto. Las vistas se repiten a partir de la pose estimada. El montaje de referencia empleado en las capturas tenía SHA-256 `2363ab47518473a517c9f65bfd460532893c38bc9f1f21fcebad5ee3c0d2657a`. Tras nuevas revisiones de los lotes vecinos pueden variar oclusiones y entorno. Para volver a medir contra la malla anterior, los dos programas sustituyen 0551 exclusivamente en memoria.

## Créditos

- Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. IGN y Sistema Cartográfico Nacional, ortofoto PNOA de 2023 y expedita de 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Dirección General del Catastro, 40227. Producto derivado sin carácter oficial. Base catastral, condiciones de uso, licencias de capturas y demás fuentes en [Fuentes](../../../Docs/Fuentes.md).
- Rastrojo, [Casa consistorial de Sepúlveda](https://commons.wikimedia.org/wiki/File:Casa_consistorial_de_Sep%C3%BAlveda.jpg), 11/10/2025, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Se conserva la atribución y licencia de la interpretación del frente. Modelos de estudio y vistas derivadas bajo la misma licencia.
- Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. [Condiciones del editor](https://elpregonerodesepulveda.es/index.php/aviso-legal). Consulta de datos exteriores. No se incorpora material de prensa.
