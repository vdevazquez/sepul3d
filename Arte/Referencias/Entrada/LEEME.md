# La entrada por Los Fueros

[Comparar las vistas](Comparar.html) · [Antes](Vistas/Entrada_Base_Final.png) · [Con Ladera](Vistas/Entrada_Con_Final.png) · [Esquina](Vistas/Esquina_Con_Final.png) · [Contraste de la calzada](Segunda/LEEME.md)

La primera vista de la ruta mira hacia las casas que quedan a poniente del Trigo. El lote [Ladera](../Ladera_ensayo.json) sustituye la representación de tres partes de la planta catastral. Las huellas de colisión se conservan. La propuesta posterior sobre el pavimento está separada del modelo.

## Qué se puede reconocer

| Parte y plano | Evidencia | Interpretación en Blender |
|---|---|---|
| 0488 y 0489 · arista 4 en ambas | Conde de Sepúlveda 7 y Los Fueros 4. Dos alas, con patio entre ellas. | En una se ven dos puertas inferiores y un balcón en cada uno de los dos niveles superiores. La otra muestra un portón y cuatro huecos altos. El cierre del patio queda pendiente de medir. |
| 0490 · aristas 6 y 5 | Conde de Sepúlveda 5, frente a Los Fueros. El portón coincide con el giro de la fachada. | Siete huecos bajos, cinco en el nivel intermedio y seis en el superior. Dos balconadas, sendos antepechos menores, luminarias, cableado y un relieve abstracto. |
| 0490 · arista 4 | Retorno estrecho en el encuentro con 0491. | Solo se resuelve la quina. No hay evidencia suficiente para abrir un vano. |
| 0491–0493 | Enlace con la Bajada de San Esteban. | Pertenecen al [lote de la Bajada](../../Geometria/Bajada_ensayo.json). El último cable de Ladera termina antes de su frente. |

[Calles.csv](Calles.csv) contrasta las direcciones AD con el recinto completo BU de la Dirección General del Catastro, edición del 21 de agosto de 2026, municipio 40227. La asignación entre el acceso y el lado más próximo es aproximada. Se omiten identificadores de parcela y titulares. Las caras que quedan ocultas en las referencias conservan un material de trabajo. Los dinteles, carpinterías, vuelos, herrajes, fábrica, cable, relieve, estado de conservación y colores son interpretaciones. El modelo carece de comprobación en calle de sus 27 vanos.

## Dos mediciones con alcances distintos

La posición de los ocho apoyos de la foto [V21](V21.json) ajusta una cámara ideal de 2000 × 1333 px. La mediana del error en estos mismos apoyos es de 2,02 px y el máximo de 6,48 px. El edificio se aproxima mediante las aristas catastrales. Se resuelve cada borde de luz sobre ellas y se comprueba el resultado al volver a proyectarlo. La toma no permite separar con precisión el vuelo, la focal y la distancia. [Vanos.json](Vanos.json) contiene las decisiones de modelado. Se evitó trasladar a la calle el punto geográfico que acompaña a la publicación de la foto.

Para las cubiertas se usó el [recorte del vuelo](../../Precision/Fueros/Oeste/Observaciones.npz) del 13 de septiembre de 2025. [Cubiertas.json](Cubiertas.json) guarda los planos ajustados, el recorte exacto de los faldones, la medianera compartida y los límites. Se apartó uno de cada cinco retornos aleatorizados de clase 6 a más de 40 cm de las aristas. El control se efectuó sobre los triángulos exportados. En 0490 se estimaron de nuevo las cotas de los dieciséis vértices con los apoyos interiores de ajuste y el borde. Se incluyen nueve remates indicativos tras contrastar la nube y las ortofotos. Se desconoce la función exacta de los conductos.

| [Reserva de cubierta](Control.json) | Observaciones | Mediana absoluta | Percentil 95 absoluto |
|---|---:|---:|---:|
| 0488 | 103 | 2,04 cm | 8,44 cm |
| 0489 | 198 | 2,45 cm | 8,85 cm |
| 0490 | 402 | 3,43 cm | 12,34 cm |
| Tres envolventes | 703 | 2,99 cm | 11,66 cm |
| Incluidos los remates | 703 | 2,99 cm | 12,21 cm |
| Volúmenes de partida | 703 | 5,43 m | 7,82 m |

El 97,30 % de la reserva queda a 20 cm o menos de la envolvente ensayada. El caso extremo, **8,29 m por debajo del tejado de 0488**, obliga a comprobar la zona contigua al patio. La reserva mide concordancia con ese vuelo. La precisión absoluta de la georreferenciación requiere un control de campo independiente.

## Pruebas del modelo

- [Control de pasos](Control.json). Las 4.230 estaciones de perímetro comprueban el apoyo de las tres piezas sobre la superficie. Sobre seis ejes de OpenStreetMap y sus dos laterales a 60 cm se analizaron 5.539 posiciones en planta y 2.337 comprobaciones cercanas en 3D. Sin contactos nuevos a 30 cm. En el lateral de Conde a +60 cm ya había 93 posiciones que entraban en la huella inicial. En Los Fueros la separación mínima al eje contando vuelos es de 1,66 m en planta.
- [Visibilidad](Incidencia.json). Nueve encuadres con la escena de estudio identificada por su huella. En la cámara de entrada AN4, de 1152 × 648, el primer impacto opaco de esas casas pasa de 26.578 a 55.195 píxeles, **7,39 % de la vista**. Los 55.195 son de 0490. Se oculta un píxel de Bajada o pretil y ninguno de Oeste. En Arranque se llega al 7,78 %. Esta prueba de geometría se ejecutó sin personajes y carece de medida de fotogramas por segundo.
- [Verificación de exportación](Integracion.json). El bloque binario de [Fachadas.glb](Fachadas.glb) coincide con el de [Ladera_ensayo.glb](../Ladera_ensayo.glb). Los nombres y metadatos difieren. Son 27.716 triángulos y seis grupos de material. Blender usa X este, Y norte, Z altura. GLB lleva X, Z, −Y. En metros locales se restan 437.250, 4.572.050 y 900, respectivamente.
- Las imágenes con sufijo «Final» corresponden al cable corregido y a la versión de Oeste cuyo hash comienza por 62a90c36. Son capturas comparables en Blender 4.3.2, con tres muestras. Las demás [vistas de trabajo](Vistas/) conservan una etapa anterior de cable y encuentro lateral. [C91 y C91P](Segunda/LEEME.md) muestran la escena conjunta posterior.
- [Inventario de imágenes](../Inventario_Imagenes.json). Se verificaron 37 documentos de Blender de esta rama con autoejecución deshabilitada. Las doce imágenes incorporadas correspondían a materiales del taller, por comparación SHA-256. Sin fotos catastrales o de prensa en las bibliotecas examinadas.

## Volver a comprobarlo

Desde esta carpeta, con el proyecto completo. Python requiere NumPy, SciPy y Shapely 2.1. El control de visibilidad requiere un compilador de C++. El primer comando es opcional y necesita los dos ZIP municipales de la edición cotejada. Usar una copia de trabajo al regenerar resultados.

```sh
python direcciones.py direcciones.zip edificios.zip ../../../BaseOriginal
python cubierta.py
python optica.py
python camaras.py
blender -b -t 1 --disable-autoexec --python-exit-code 1 --python modelo.py
python control.py
blender -b /ruta/a/copia_de_Estudio_Sepulveda.blend -t 1 --disable-autoexec --python-exit-code 1 --python incidencia.py
python verificar.py
MUESTRAS=3 SUFIJO=_Final blender -b /ruta/a/copia_de_Estudio_Sepulveda.blend -t 1 --disable-autoexec --python-exit-code 1 --python vistas.py -- Entrada Esquina+
```

El generador emite el estudio local por defecto. La variable de entorno `NOMBRE_ENTRADA=Ladera_ensayo` se reservó para la exportación del lote aceptado. El conjunto de Blender cambia al incorporarse otras investigaciones. Para una repetición estricta conservar la versión de escena indicada en cada acta.

## Procedencia y límites de uso

- V21, [Sepúlveda, Segovia.jpg](https://commons.wikimedia.org/wiki/File:Sep%C3%BAlveda,_Segovia.jpg), Michael Jean, Wikimedia Commons, procedente de Panoramio, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Publicada en Commons el 6 de septiembre de 2013, verificada el 7. Día de captura desconocido. La interpretación de los alzados, los datos rectificados de la foto y sus vistas asociadas se ofrecen con la misma licencia. Se calcularon relaciones y se modeló geometría exterior. No se pegó la foto sobre la malla.
- [Catálogo del conjunto histórico](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83416), ficha 335, pp. 175–176. El documento de 2015 permite reconocer parte de la entrada sur. La fecha de la fotografía y el contacto con el suelo no se distinguen. La vista de la DGC de 13 de abril de 2015 en Conde 5 muestra el lado norte apuntalado. La toma de los otros dos accesos describe una misma finca. Consultas internas de arquitectura, sin redistribución.
- La [nota del 20 de julio de 2026](https://www.elespanol.com/viajes/escapadas/20260720/pueblo-medieval-perfecto-visitar-pie-conjunto-historico-artistico-santuario-buitres-leonados/1003744279661_0.html), [referenciada en la prensa local](https://elpregonerodesepulveda.es/index.php/92-noticias/11123-el-pueblo-medieval-perfecto-para-visitar-a-pie-conjunto-historico-artistico-y-un-santuario-de-buitres-leonados), es una consulta cualitativa. La foto no tiene fecha acreditada y el encuadre presenta contradicciones hacia el Trigo. Se descarta para inferir desapariciones o cambios en 0543, 0549 y el umbral de 0490.
- Dirección General del Catastro 40227, producto derivado sin carácter oficial. © colaboradores de OpenStreetMap, [ODbL 1.0](https://www.openstreetmap.org/copyright). Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. [Fuentes, fechas de ortofotos y licencias](../../../Docs/Fuentes.md).
