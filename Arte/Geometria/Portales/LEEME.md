# Qué acredita cada dirección

[Doce pasos y dieciséis apoyos en la Plaza de España](Soportales/Comparar.html) · [Pruebas de movimiento, cámara y reapertura en el 19](Soportales/LEEME.md)

Abra [el Atlas](../Atlas.html) y active **Portales**. Para recorrer las imágenes en orden, elija una cámara en **Capturas de Blender** y pulse **Abrir**. Las flechas cambian de toma. Cada punto identifica una dirección cartográfica. La ficha remite al edificio de la base, la arista exterior más próxima y una cámara si se ha podido ensayar. La posición del punto puede estar a varios metros de una puerta o una placa. Para comprobar una placa concreta, abra [el control geométrico](Control.json) con el centro de la señal, las coordenadas de sus trazos y el archivo de procedencia.

## Cotejo de 72 registros

El [censo](Censo.csv) cruza las 63 filas de [Direcciones](../../Referencias/Direcciones.csv) con las doce del [enlace a la Subida](../../Subida/Enlace_direcciones.csv). Hay tres coincidencias. El ámbito se limita a las vías estudiadas. Faltan otros portales de la villa.

| Relación con la arista próxima | Total | Trigo, España, Barbacana y Subida |
|---|---:|---:|
| Alzado parcial en ensayo | 50 | 43 |
| Pendiente de documentación de fachada | 18 | 2 |
| Arista interior o posible medianera | 3 | 2 |
| Sin cruce con las partes de la base | 1 | 0 |
| Total | 72 | 47 |

En otros doce casos existe alguna arista aproximada en el mismo inmueble. La dirección por sí sola tampoco acredita ese alzado alternativo. Quedan diez sin ningún frente ensayado. En la Subida 11 conviene comprobar la correspondencia con la base. En Trigo 5 la casa anterior figura en las direcciones pero el vuelo de septiembre de 2025 sitúa el suelo del solar bajo la antigua cubierta. En España 7 y 18 y en el quiebro de Barbacana 5 pueden intervenir soportales o un tramo muy corto. Para corregir estas asignaciones hace falta identificar el hueco de acceso desde la vía.

## Ocho señales en la maqueta

La comprobación lee las coordenadas y los colores de los vértices de fondo y de trazo en los GLB. La separación horizontal es la distancia del punto de dirección al centro de la placa modelada. Las cifras se refieren al ensayo. Se conservan 64 direcciones sin número en la escena, incluso si aparece una placa de uso desconocido.

| Dirección | Arista que lleva la placa | Distancia XY | Alcance de la lectura |
|---|---|---:|---|
| Plaza del Trigo 1 | F0551-00-001 | 3,73 m | Placa del Ayuntamiento observada en octubre de 2025 |
| [Plaza de España 1](../Castillo/Portal1/LEEME.md) | F0540-00-010 | 2,78 m | El 1 queda a la izquierda exterior del dintel en dos vistas de 2025 y en una foto publicada en diciembre de 2026 |
| [Alfonso VI 1](Corral/LEEME.md) | F0556-00-006 | 14,99 m | La cifra aparece en la puerta de madera y se verifica en la foto de 2024. La dirección se aproxima a otro paño de la misma finca |
| Barbacana 5 | F0532-00-001 | 3,59 m | Cifra ensayada en el tramo largo |
| Barbacana 8 | F0812-00-007 | 2,42 m | Cifra ensayada en el frente a la muralla |
| Barbacana 9 | F0584-00-003 | 5,79 m | El punto de dirección está en la parte 0585. La placa ensayada se halla 5,72 m más allá siguiendo el paño hacia la segunda puerta de 0584 |
| Barbacana 10 | F0810-00-005 | 4,05 m | Se aprecia el soporte. La cifra procede de la dirección, pendiente de lectura directa |
| Barbacana 12 | F0809-00-000 | 1,86 m | Cifra ensayada al final de la alineación |

La exactitud de las distancias de la tabla solo indica cómo se han colocado los objetos en la escena. La autoría de los alzados y las fuentes de campo están en [Barbacana](../Barbacana/Nueve/LEEME.md) y [Ayuntamiento](../../Referencias/Optica551/). La [foto de este último](../../Referencias/Fotografias/casa.jpg) es de Rastrojo, 11 de octubre de 2025, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Para las direcciones y las huellas se emplea información transformada sin carácter oficial de la Dirección General del Catastro, INSPIRE, municipio 40227. Las vistas institucionales de Barbacana se consultaron para identificar rasgos exteriores. Sus imágenes quedan fuera del proyecto.

## Control del pretil en Los Fueros

La [vista anterior C49](Revision/Anterior_C49.png) corresponde a la maqueta previa al pretil. Si se usa esa posición en la escena que ya contiene el pretil, el eje de la lente choca a solo 13,6 cm con su mampostería. Para la [vista vigente](../Capturas/Piloto_C49.png) se mantuvieron la focal de 25 mm y el punto de mira. El ojo se trasladó desde N local −41,37 a −40,10 m, con X constante de −6,762 m. Está en la banda alta de la acera, a 1,65 m de la rasante y a unos 58 cm de la cara del pretil. El primer impacto sobre Trigo oeste en el centro del encuadre queda a 9,61 m.

También se ajustó la altura de la vista C68 en 1,5 cm. Las [ópticas anteriores](Revision/Previas.json) y las [vigentes](../Opticas.json) se cotejan siempre en la misma escena actual. El [resultado por cámara](Revision/Control.json) incluye C21, C46, C49, C50, C68 y C69. Se comprueba que un muestreo de 17 × 13 rayos por cuadro carezca de impactos en los primeros 25 cm. El control mide visibilidad, sin certificar accesibilidad de la acera.

## Ópticas de recorrido y de comparación

Las 106 cámaras de recorrido de esta entrega miden 1,65 m desde la rasante de ensayo en su propio XY. La desviación máxima al volver a leerlas en Blender es inferior a 0,045 mm. Esta cifra cuantifica la transferencia numérica. La incertidumbre del suelo real suele ser mucho mayor. C17 ofrece una vista ortográfica. [C48](../Capturas/Piloto_C48.png) y [C76](../Capturas/Piloto_C76.png) conservan exactamente las ópticas de comparación fotográfica, con sus propias alturas e inclinaciones.

Las [ocho cámaras de composición iniciales](Revision/Alturas_previas.json) C18–C25 usaban cotas de ojo fijas anteriores al último replanteo de rasante. Se ajustó la altura en un intervalo de −0,416 a +0,686 m, conservando el mismo XY, punto de mira, sensor y focal. Se verifica la distancia perpendicular al objetivo original en [Control.json](Revision/Control.json).

| Toma | Objeto visible | Alcance |
|---|---|---|
| [C90](../Capturas/Piloto_C90.png) | 0488 y 0489 al comienzo de Los Fueros | La abertura intermedia permanece sin cierre en el modelo. Debe comprobarse el fondo |
| [C91](../Capturas/Piloto_C91.png) | Tramo occidental F0490-00-006 | La transición de dos alturas de suelo produce una [cuña provisional](Ladera/Perfil.html) cerca de la esquina |
| [C92](../Capturas/Piloto_C92.png) | Alzado de F0490-00-005 y su retorno hacia 0491 | Se distingue el aplique en la esquina y el cambio de material |
| [C93](../Capturas/Piloto_C93.png) | Arranque de [Levante](../../Subida/Levante_ensayo.json) al este de El Salvador | Seis frentes de escalón observados. Profundidad, corte lateral, material y desgaste por medir |
| [C94](../Capturas/Piloto_C94.png) | El testero de Fernán González 12 y la [cubierta de 0571](../Techos/Fernan12/LEEME.md) | Se ensayan seis vanos, nueve apoyos de alero y teja a cota provisional |
| [C95](../Capturas/Piloto_C95.png) | [Alfonso VI 1](Corral/LEEME.md) | El ojo ve la puerta de madera a 4,81 m. Queda por medir el cambio de pendiente a su izquierda |
| [C96](../Capturas/Piloto_C96.png) | [Reja occidental de El Salvador](Revision/LEEME.md) | El hierro intercepta el rayo central. El acceso permanece cerrado |
| [C97](../Capturas/Piloto_C97.png) | 0571 desde la vía baja | Primer encuentro con el pretil, de trazado provisional |
| [C98](../Capturas/Piloto_C98.png) | Encuentro de los niveles de calle junto a 0571 | La envolvente contigua carece de alzado confirmado |
| [C99](../Capturas/Piloto_C99.png) | Lateral de Alfonso VI 1 hacia la parte 0554 | El rayo central llega a la fábrica del hastial a 11,17 m. La posición de los huecos queda por medir |
| [C100](../Capturas/Piloto_C100.png) | [Espadaña desde la plaza en 2025](../Castillo/Mirada/Comparar.html) | El ojo está 1,12 cm por encima de la altura obtenida del ajuste de la fotografía |
| [C101](../Capturas/Piloto_C101.png) | [Oblicua de 2016](../Castillo/Mirada/LEEME.md) | Elevar el ojo 56,81 cm modifica la lectura de la campana inferior |
| [C102](../Capturas/Piloto_C102.png) | Segundo contraste de la espadaña desde el punto de 2018 | La punta de la cruz y ambos labios de campana interceptan los rayos de control |
| [C103](../Capturas/Piloto_C103.png) | Curva bajo el hastial de 0556 | El primer impacto central en la mampostería está a 6,82 m |
| [C104](../Capturas/Piloto_C104.png) | Peana ante Alfonso VI | La forma superior queda por identificar. El centro mira a la rasante al fondo |
| [C105](../Capturas/Piloto_C105.png) | Subida en P77 | Rasante del empedrado bajo las copas |
| [C106](../Capturas/Piloto_C106.png) | Llegada al desembarco en P81 | El eje de la lente sube un poco respecto del horizonte |
| [C107](../Capturas/Piloto_C107.png) | Descenso desde P83 | Follaje y murete a la salida del tramo |
| [C108](../Capturas/Piloto_C108.png) | Plaza de España 1 | Centro en la puerta de madera a 5,86 m. Placa a la izquierda |
| [C109](../Capturas/Piloto_C109.png) | Plaza del Trigo | Centro en el soporte de la placa de nombre a 3,58 m |
| [C110](../Capturas/Piloto_C110.png) | [Cárcel](../Calzadas/Comparar.html) | El centro de la lente alcanza la losa de T02 a 6,05 m |
| [C111](../Capturas/Piloto_C111.png) | Barbacana 1 | Comienzo de la banda de adoquín BA01 a 4,87 m del ojo por el rayo central |
| [C112](../Capturas/Piloto_C112.png) | Barbacana 4 | En curva, el rayo llega al pavimento a 5,38 m |
| [C113](../Capturas/Piloto_C113.png) | Barbacana 12 | En sentido de vuelta el rayo toca el adoquín a 5,63 m |
| [C114](../Capturas/Piloto_C114.png) | [Soportal de España 18](Soportales/LEEME.md) | El rayo llega al metal del frente a 3,86 m. Queda por medir el apoyo bajo el soportal |

En [el control de frondas](Revision/Frondas.json), C105 y C106 ven el mismo empedrado al retirar temporalmente las hojas de las dos copas en Blender. C107 cruza a 21,99136 m la cara 722 del follaje inferior. El [análisis de la máscara](../../Subida/Ladera/Eje_copas.json) da alfa cero en ese punto. El primer impacto con las hojas omitidas y la madera conservada está en la piedra de Eulogio a 32,92826 m. La diferencia se explica por la transparencia del soporte geométrico.

[Antecedentes del testero de Trigo 2](Testero/LEEME.md) y [anclajes en la Bajada de San Esteban](../Bajada/Anclajes/LEEME.md).

## Repetir el control

Desde Arte/Geometria, con Python, NumPy, Shapely y Blender 4.3.2, una vez actualizado el registro de frentes y las ópticas del estudio, ejecute en este orden

```sh
python3 Portales/Revision/prismas.py
python3 Portales/cotejo.py
python3 atlas.py
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 1 -P Portales/Revision/optica.py
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 1 -P Portales/Revision/frondas.py
```

Para comprobar los controles del Atlas en escritorio y móvil se necesita también Chromium con Playwright. Ejecute `python3 prueba_atlas.py`.
