# Perfil alto de Barbacana

[Sección y ritmo observado](../../../../Pruebas/Precision/Paso591/Remate.png) · [Pulsos agrupados](Grupos.csv) · [Contraste](Grupos.json) · [Alzado](Alzado.json)

En el vuelo de septiembre de 2025 aparece una alternancia de dos niveles sobre la coronación del muro. Se proyectaron los ecos de [Observaciones.csv](../../Barbacana/Observaciones.csv) en la base de [roturas.json](../../Barbacana/roturas.json). El origen local es (23,75, 26,75) y la dirección longitudinal apunta hacia (9,50, 51,75). La normal positiva apunta al oeste. El proyecto emplea metros ETRS89 UTM 30N tras restar (437250, 4572050, 900).

Se analizaron 75 ecos altos de clase 4 o 5, con U inferior a 22,565 m, W entre −0,35 y +1,20 m y Z entre 87,70 y 88,30 m. La banda inferior aporta 56 observaciones entre 86,40 y 86,93 m. La clasificación automática por altura permite confundir elementos de fábrica y vegetación.

Ordenando las proyecciones U se obtienen 12 grupos con una separación de corte de 0,55 m. El mayor intervalo interno mide 0,383 m y el menor intervalo entre grupos 0,751 m. El ajuste de sus centros da 1,109923 + 1,856287 × k m. Al retirar un centro por turno, el mayor error de predicción es 0,065 m. Una banda de control de ±0,525 m predice 24 de 26 ecos altos adicionales y deja fuera 10 de 12 bajos más allá del límite usado en el ajuste.

La regularidad solo se usa como contraste. La geometría de cada resalte toma su propia altura mediana y limita las aristas por los retornos altos y bajos adyacentes. El volumen modelado cubre U de 0,50 a 21,50 m, con el último grupo truncado antes de 0585. Ningún retorno de suelo cae en la hipótesis de espesor. La malla cerrada de 624 triángulos tiene dos cortes de estudio. Los huecos de la zona sin observaciones quedan abiertos.

El [control independiente de unión](../../../Geometria/Barbacana/Muro/Union.json) comprobó el contacto de los 14,221 m² de planta con la superficie del terreno. La inserción del remate es de 76 a 88 mm. La separación del volumen 0585 es de 1,065 m. Los 14.707 sondeos verticales del estudio corresponden a la superficie modelada.

Una referencia pública de contexto de Alejandro Blanco difundida por El Pregonero el 30/09/2026 sugiere el perfil almenado. La consulta fue únicamente cualitativa. Las distancias y cotas provienen de la nube. El espesor, el aparejo, el tono de material y el remate de las aristas siguen siendo aproximaciones. El vuelo por sí solo no data la fábrica.

## Repetición

Desde esta carpeta se ejecutan `python analizar.py`, `python trazado.py`, `python lamina.py` y `blender -b --factory-startup --python-exit-code 1 --python modelo_merlones.py`. [integrar.py](../../integrar.py) compara las copias de carga y los originales con `--comprobar`. La opción `--aplicar` copia únicamente las piezas aprobadas.

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Adaptación mediante recorte, agrupación y modelado. Huellas de Dirección General del Catastro. Trazados © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
