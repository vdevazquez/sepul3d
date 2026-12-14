# El comienzo de Barbacana 9 y su encuentro con la muralla

**El número 9 abarca el arranque en 0585 y el paño de calle de 0584.** La dirección de Catastro está próxima al quiebro. En la [toma C89](../../Capturas/Piloto_C89.png) se pueden revisar ambos tramos. [C88](../../Capturas/Piloto_C88.png) muestra el alzado opuesto. El plano preciso de la placa, los colores y el despiece son interpretaciones de los exteriores observados. La numeración se puede contrastar en [el censo por dirección](../../Portales/LEEME.md).

## Lectura exterior y cubierta

La [primera malla](../Control.glb) incluía los huecos principales según las observaciones de abril de 2015. La versión [B1](Control/Barbacana.glb) añadió el retorno del número 1 hacia el Teatro sin variar el recuento de 104 huecos. La [malla actual](../../Barbacana_ensayo.json) conserva esa lectura y contiene 106 huecos completos o parciales, incluidos dos superiores en el fondo del número 9. Se mantuvo aparte el estudio sobre una posible puerta del número 6 en 0813.

El [cambio de cota de cubierta](../../Techos/control_remate.json) sitúa el extremo del paño que vuelve hacia la muralla a 3,575 m del origen (9,32, 55,09). Se usan los últimos y primeros ecos de las dos bandas de cubierta, separados 1,21 m. La longitud conjunta del frente se aproxima a 16,91 m. El [remate de 0585](../../Remate_ensayo.json) incluye dos vanos en el retorno, uno de ellos con reja, un tramo oscuro de posible acceso y el faldón corto. Se mantiene cerrado el interior. En el bajo oculto por la procesión no se han supuesto escaparates, pasos ni rótulos de comercio.

Al cotejar las imágenes de 2015 y septiembre de 2026 se conserva el acabado más claro del número 5. Se distinguen los rasgos exteriores de 8, 10 y 12, incluida la esquina de fábrica del último. En 10 se interpreta el número a partir de la dirección. Las placas y las formas de los huecos son piezas propias. No se han reproducido logotipos, tipografías o anuncios.

## Contacto a la altura de la calle

Se ha añadido una [banda de acabado](Junta.json) a las caras de terreno que quedan entre el muro principal y 0585. El intervalo comienza a Z local 76,88 m y la inclinación mínima supera 64,5°. Son 17 caras de partida y 92 triángulos de presentación, con 9,74 m² proyectados. El acabado se adelanta de 7,0 a 14,9 mm, sin modificar la malla peatonal ni la cobertura de firme. Véase también [el corte de muralla y la coronación](../Muro/LEEME.md).

El [cálculo de oclusión](Cambio.json) compara los conjuntos anterior y nuevo con 61 estaciones, entre los segundos 54 y 84 del recorrido AK, a 1.024 × 576. Se lanzaron 35.979.264 rayos. El añadido aparece en primer plano en 98.154 de ellos. Se cubren 92.905 muestras de terreno, 5.232 de otras piezas de Remate, 16 de cielo y una de otra pieza. Las diferencias menores de medio milímetro se limitan a 72 roces de cantos, sin caras casi coplanares ni impactos frontales en esa banda. Entre las caras frontales la separación mínima a lo largo del rayo supera 10,94 mm. Es una prueba de riesgo de parpadeo en la trayectoria registrada. Para la comparación exclusiva de materiales se emplean otras tres variantes A, B y C en la carpeta Muro.

## Fuentes y permiso de uso

- Dirección General del Catastro. INSPIRE Edificios y Direcciones de Sepúlveda, municipio 40227. Información transformada sin carácter oficial. Fotografías exteriores del 13 y 14 de abril de 2015 consultadas exclusivamente para comprobar hechos identificables de las fachadas.
- [Plan Especial del Conjunto Histórico](https://servicios.jcyl.es/PlanPublica/ldoc_files.do?cDocId=292892) de 2016. Anexo 4, catálogo, documento 83416. Contexto histórico y control de la alineación. Véase [Planeamiento](../../Planeamiento/LEEME.md).
- Guillermo Herrero, [El Adelantado](https://eladelantado.com/provincia/2026/09/26/la-virgen-de-la-pena-hace-resplandecer-sepulveda/), 26 de septiembre de 2026. La vista de Barbacana muestra el retranqueo al pie de la muralla y parte de los paños de calle.
- Alejandro Blanco, [El Pregonero](https://elpregonerodesepulveda.es/index.php/92-noticias/11301-8-000-petalos-de-rosa-recibieron-a-la-virgen-de-la-pena-a-su-llegada-a-la-calle-barbacana), acto de 26 de septiembre de 2026, noticia de 30 de septiembre. «Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda». Observación parcial de las fachadas. La multitud oculta los apoyos y buena parte de las plantas bajas.
- Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.

Las fotografías de consulta institucionales y de prensa no se distribuyen ni se aplican como textura. Para reproducir el estudio use [junta.py](junta.py), [alzados.py](alzados.py) y [oclusion.py](oclusion.py). La carpeta Control guarda las mallas previas para la comparación. Las mallas activas en los motores son Barbacana y Remate, situadas dos niveles por encima de este archivo.
