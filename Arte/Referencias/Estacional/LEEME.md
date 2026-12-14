# Estudio estacional en la plaza de España

**[Comparar las dos vistas](Terraza.html)** · [Modelo de Blender](Terraza_2025.blend) · [Lonas](Lonas_2025.glb) · [Soportes hipotéticos](Apoyos_hipotesis.glb)

Frente a los números 3 y 4 hay varias superficies claras elevadas, compatibles con sombrillas desplegadas. La observación es de septiembre de 2025. La terraza queda fuera del juego y del montaje fijo de Blender. El estudio permite valorar cuánto oculta desde cada posición y qué espacio quedaría para pasar entre los bancos.

## Qué sostienen las mediciones

La [lectura](Lectura.json) parte de 182 retornos a alturas de 1,91 a 3,10 m sobre la rasante, en la pasada 7531 del 13 de septiembre de 2025. La clasificación automática los asigna a vegetación media, clase 4. La forma y el tono de las superficies sugieren otra explicación. Se marcaron cinco cimas candidatas. Se asignó cada retorno a la más cercana con un límite de 1,63 m. Quedaron 18 fuera y otros 13 en la quinta cima, descartada por su escasa cobertura y la inestabilidad de su posición. Los cuatro grupos principales suman 151 observaciones.

Se compararon un cono y cubiertas de cuatro, seis u ocho planos. En cada grupo se ajustó el modelo reservando una quinta parte de las observaciones y se rotó esta reserva cinco veces. Los cuatro planos dieron la menor mediana del error vertical absoluto en todos los grupos. La medida comprueba la inclinación y la forma en una superficie ideal que se prolonga lateralmente. El borde necesita un ensayo separado.

| Pieza | Ecos | Mediana de la reserva | Ecos bajo el contorno final | Altura mínima del borde | Píxeles claros en 2023 | Píxeles claros en 2025 |
|---|---:|---:|---:|---:|---:|---:|
| L1 | 41 | 2,20 cm | 32 | 2,223 m | 77 de 82 | 73 de 82 |
| L2 | 38 | 2,46 cm | 26 | 2,225 m | 67 de 67 | 49 de 67 |
| L3 | 49 | 2,47 cm | 44 | 2,037 m | 112 de 113 | 93 de 113 |
| L4 | 23 | 1,32 cm | 18 | 2,144 m | 56 de 82 | 10 de 82 |

**L4 tiene muy poco respaldo en su mitad posterior.** El ajuste de la mitad observada explica su baja mediana. Solo 10 píxeles de los 82 analizados en la ortoimagen de 2025 presentan un tono claro. Hay que contrastar incluso si L4 estaba desplegada. Sus dos objetos se pueden ocultar por separado en Blender. Las dos ortoimágenes tienen fechas distintas y los elementos altos pueden desplazarse respecto al pie. El color no acredita la continuidad de ninguna pieza en otras fechas.

## Paso, apoyos y visibilidad

El [control de la malla](Control.json) calcula la distancia de cada retorno al triángulo más próximo. Los bordes se recortan para mantener al menos 3 cm entre superficies. La planta resultante de 21,408 m² cubre 120 de los 151 retornos seleccionados. Los 31 restantes se conservan en el cálculo de distancia. La mayor separación llega a 0,365 m. Ninguna de las cuatro verticales de las cimas tiene ecos entre 0 y 1,60 m de altura en un radio de 0,45 m. El centro de los mástiles, sus radios, herrajes y bases son supuestos de dibujo. Mesas, sillas y rótulos quedan sin modelar.

Las lonas distan en planta al menos 2,217 m de las huellas catastrales, 17,374 m de los primeros 65 m de recorrido y 9,176 m de los puntos de personajes. L1 cubre en parte el banco E3. L2 y L3 se proyectan parcialmente sobre E4. El pie supuesto de L1, de 0,205 m de radio, deja una **separación de 0,168 m hasta E3**. No se asignan colisiones en los motores. Antes de abrir esta capa al paso habría que comprobar la posición de las bases y sus cruces con la cámara y el jugador, en particular al bordear E3.

En el [ensayo de visibilidad](Rayos.json) se cuentan los centros de píxel que alcanzan las piezas a 1440 × 900. C01, C03, C17, C24 y la vista de este comparador dejan ver partes de la propuesta. En C02, C04–C06 y C19–C22 quedaba fuera del campo o tapada por el entorno. Son proyecciones estáticas. El archivo registra las cifras por cámara y pieza.

## Reproducción

Ejecutar desde `Arte/Referencias`. Los cálculos usan Python, NumPy, SciPy, Shapely 2, Pillow, laspy y lazrs. El visor se comprueba con Playwright y Chromium. La escena permanente se abre solo en memoria en las dos últimas órdenes de Blender. Se entregan [dos conjuntos de cuatro objetos](Mallas.json) en metros locales. En Blender, E − 437250, N − 4572050 y H − 900. En glTF, (X, Z, −Y).

```sh
nube=/ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz
python Estacional/estudiar.py "$nube"
RENDER=1 blender -t 2 -b --factory-startup --python-exit-code 1 --python Estacional/modelo.py -- ../../BaseOriginal
python Estacional/control.py "$nube" ../../BaseOriginal
blender -t 1 -b ../Geometria/Estudio_Sepulveda.blend --python-exit-code 1 --python Estacional/rayos.py
MUESTRAS=9 HILOS=2 blender -t 2 -b ../Geometria/Estudio_Sepulveda.blend --python-exit-code 1 --python Estacional/montaje_temporal.py
python Estacional/visor.py
python Estacional/prueba_terraza.py
```

[Fuentes y condiciones](../../../Docs/Fuentes.md). [Nube de puntos](../../Precision/LEEME.md). Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Obra derivada de PNOA MA 2023 CC BY 4.0 scne.es. Obra derivada de [PNOA LiDAR, ortoimágenes expeditas, tercera cobertura 2025](../../Subida/PNOA_expedita_2025.json), CC BY 4.0 scne.es. © Dirección General del Catastro, geometrías simplificadas sin valor oficial. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Interpretación visual y capturas derivadas del montaje bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
