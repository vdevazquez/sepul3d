# El umbral del Azogue y la vuelta desde el Museo

A 93 segundos del recorrido de control se veían dos pequeños picos contra la jamba izquierda. A 107,45 segundos una mancha gris parecía continuar la calzada cuesta arriba entre los árboles. El ensayo del 14 de diciembre de 2026 separa ambos casos mediante rayos a través de la cámara del juego, la nube del 13 de septiembre de 2025 y la planta original.

Las coordenadas están en metros de ETRS89 UTM 30N, EPSG 25830. A la posición original se restan 437 250 m de este, 4 572 050 m de norte y 900 m de altura ortométrica.

## 0591 y el arranque de la bóveda

[Antes](../../../Pruebas/Precision/Paso591/AL5580.jpg) · [Ensayo](../../../Pruebas/Precision/Paso591/Prueba5580.jpg) · [Control sobre la nueva compilación](../../../Pruebas/Precision/Paso591/AM5580.jpg) · [Sección](../../../Pruebas/Precision/Paso591/Jamba.png)

En AL, los rayos por (355,320) y (360,322) de una vista de 1.024 por 576 encontraron terreno antes del paño interior. En el ensayo encontraron 0591. El rayo de la izquierda, por (297,375), pasó de encontrar terreno a encontrar el encuentro de Santos. El contorno peatonal de la maqueta y la abertura visual manejan dos luces diferentes, de unos 2,10 y 3,30 m. La transición interpolada desde la cota alta afloraba por delante de la jamba dibujada.

Se reconstruyó la operación anterior con una desviación máxima de 5,5 mm en los nueve nudos del ensayo. La corrección conserva las cotas del corredor físico. Los 474 retornos de clase 2 del recorte quedan fuera de las celdas intervenidas. El punto más próximo al perímetro está a 0,946 m. La falta de medida bajo la bóveda obliga a considerar el enlace una interpolación.

| Control geométrico | Resultado |
|---|---:|
| Celdas de medio metro | 20 |
| Superficie del recorte | 5 m² |
| Vértices totales y de perímetro | 33 y 24 |
| Triángulos | 40 |
| Cambio más profundo, oculto en el volumen | −1,536 m |
| Cambio visible más profundo | −0,422 m |
| Área afectada al exterior del volumen | 1,000 m² |
| Separación mínima respecto del corredor físico | 0,134 m |

[Pie0591.json](Pie0591.json) define el contacto. [A01.json](A01.json) adapta la apariencia de la pavimentación a la cara dibujada, añadiendo aproximadamente 6,898 m². [Contraste.json](Contraste.json), [Nudos.csv](Nudos.csv) y [Seccion.csv](Seccion.csv) dejan constancia de la construcción. La línea de sección pasó de pendientes entre −68,8 y +131,0 % a valores entre +1,9 y +29,9 %. El barrido de [Motor.json](Motor.json) comprobó 116.261 posiciones del corredor, 96 segmentos, 48 trayectorias laterales y 424 aproximaciones de cuerpo. El recorrido de 6.447 pasos mantuvo la traza de cámara y movimiento.

La referencia visual de la puerta incluye las fotografías de Jl FilpoC de 18/02/2025 y Borjaanimal de 08/10/2017. Los enlaces y licencias constan en [Fotografias.csv](../../Referencias/Fotografias.csv). Las fotos no acreditan una cota inferior ni el perfil completo del interior.

## Frente opuesto al Museo

[Antes](../../../Pruebas/Precision/Paso591/AM6447.jpg) · [Color del suelo](../../../Pruebas/Precision/Paso591/Suelo6447.jpg) · [Zócalo en estudio](../../../Pruebas/Precision/Paso591/Zocalo6447.jpg) · [Planta](../../../Pruebas/Precision/Paso591/Jardin.png) · [Perfil](../../../Pruebas/Precision/Paso591/Hipotesis.png)

La superficie gris pertenecía al material continuo del suelo sobre una zona con arbolado. La parcela se contrasta con un tramo del lindero DGC, los retornos de distintos niveles de la nube y la ortofoto PNOA de julio de 2023. El ensayo geométrico de la puerta mantiene idéntico este fotograma.

La pieza adoptada es [J01.json](J01.json) con [jardin.js](jardin.js). Añade un tono de suelo orgánico en unos 211,71 m², con el límite más próximo al eje OSM a 0,966 m. Respeta el pavimento, las cotas y la navegación. El recorte sigue 2.794 triángulos del terreno y adapta la proyección de la textura en las caras más inclinadas. De 50 rayos dirigidos, 32 alcanzaron la parcela y los 32 cambiaron de material.

El zócalo queda como hipótesis. Hay 27 retornos, 26 de clase 4 y uno de clase 3, en una banda de ±0,45 m de la linde y entre Z 80,875 y 81,123. Su presencia coincide con el arranque del muro de Santos, aunque la lectura admite ramas o hierro. El ensayo de 13,78 m termina en la última observación y excluye otros 5,85 m sin apoyo. El margen frente a los puntos de suelo es de 5,2 cm en su sección más comprometida. El modelo cierra la geometría con una sección de estudio. Se desconocen la composición del paño, el remate y sus posibles huecos.

Las fotografías CC0 de Arinaga de 25/09/2024 muestran el edificio opuesto. La verja de la imagen de Borjaanimal de 2017 corresponde al ábside. Las consultas adicionales de contexto se limitaron a comprobaciones cualitativas sin reproducir imágenes ajenas.

[MotorJardin.json](MotorJardin.json) recoge 24 pasadas laterales y 496 aproximaciones en ambos sentidos. La prueba de giro cargado en [Los dos sacos](../../../Pruebas/Precision/Paso591/Terreno/LEEME.md) detectó el salto de cámara que desaconseja activar la colisión de ese zócalo.

## Repetición

Los scripts resuelven las rutas del proyecto desde su propia carpeta. Los CSV de la nube proceden de los LAZ cuya procedencia se documenta en [Precision](../LEEME.md). Se pueden omitir los dos pasos de extracción si se reutilizan esos recortes y los resultados derivados de la parcela.

```sh
python recortar.py /ruta/a/las/teselas
python limites.py /ruta/al/archivo/cp.zip
python diagnostico.py
python propuesta.py
python perfil.py
python plano.py
python secciones.py
node validar.mjs
node validar_jardin.mjs
blender -b --factory-startup --python-exit-code 1 --python modelo_jardin.py
```

Los controles históricos en [Pruebas/Precision/Paso591](../../../Pruebas/Precision/Paso591) usaron Chromium 156.0.8078.79 con Mesa llvmpipe. escanear.py inspecciona el HTML de partida mediante rayos y ensayar.py contrasta una copia con los ajustes. comparar_jardin.py estudia las tres variantes del jardín. Se recorren los pasos a 60 Hz de simulación. Los tiempos del recorrido se refieren al reloj del juego. Para comparar fotogramas de forma determinista se precisan las mismas compilaciones AL y AM, identificadas por sus hashes en las trazas. El motor y las partidas continuaron evolucionando.

## Créditos

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Adaptada por recorte, traslado, ajuste y triangulación. Obra derivada de PNOA MA 2023 CC BY 4.0 scne.es. Obra derivada de MDT05 CC BY 4.0 ign.es. Huellas y tramos de lindero derivados de la Dirección General del Catastro, INSPIRE Buildings y CP de Sepúlveda, sin carácter oficial. Ejes © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
