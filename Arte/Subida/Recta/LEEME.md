# Escalera alta de El Salvador

**Hay nueve cantos oscuros bien alineados en la vista lejana. El borde claro superior puede corresponder a otra grada.** La división en diez aproxima mejor la proyección directa de las dos vistas, aunque el número real sigue abierto. La escalera recta, el paño de la terraza, el remate y la prueba de movimiento de esta carpeta están separados de la partida. El murete bajo los árboles ya forma parte del [plano 10](../Ladera/LEEME.md).

[Informe ilustrado de tres páginas](Tres_lecturas.pdf) · [Sección a escala](Seccion.png) · [Estudio en Blender](Recta.blend) · [Cómo repetir los controles](REPETIR.md) · [Marcha y cámara](Movimiento.md) · [Elvira en la cuesta](Cuerpo.md) · [Carrera lateral](Frenada.md)

![Vista del ensayo de diez módulos. Cámara R01 a 1,65 m sobre la calle.](Capturas/Recta_R01_N10.png)

## Cómo comparar las alternativas

En el archivo autónomo **El_Salvador.html** se puede volver al suelo continuo y cambiar de versión sin mover la cámara. El menú ofrece las perspectivas de las dos fotografías, la parte alta del muro, la vista desde el jardín y dos posiciones para seguir a Elvira. El botón de ayuda explica los límites. Las fuentes de construcción del archivo están en esta carpeta.

| Mando | Acción |
|---|---|
| 1, 2, 3 | Comparar nueve, diez y once divisiones |
| B | Ver el suelo de partida y recuperar la variante anterior |
| Espacio | Ver el paso de Elvira o hacer una pausa |
| Flechas izquierda y derecha | Retroceder o avanzar 2,5 cm sobre el eje |
| Subir o bajar | Cambiar el sentido del recorrido |
| Pretil, muro, remate, árboles y sombras | Aislar el efecto de cada elemento |

Vistas directas con idéntica cámara R01 en Three.js · [Suelo continuo](Web/R01_Base.png) · [9 divisiones](Web/R01_N09.png) · [10](Web/R01_N10.png) · [11](Web/R01_N11.png). Las gradas de los [GLB de nueve](Recta_09.glb), [diez](Recta_10.glb) y [once](Recta_11.glb) se excluyen entre sí. En el archivo de Blender cada alternativa ocupa una colección. Al abrir se ve el módulo de diez. El despiece y la microtextura de la piedra son de estudio.

El visor deja ver los cortes laterales, el encuentro con el gris de la plataforma, las sombras de las copas y la entrega al pie de la iglesia. El paso mostrado se limita a la parte central. La perspectiva estimada para 2002 o 2010 se aplica al paisaje de trabajo con vegetación actual interpretada. Se puede ocultar la vegetación para cotejar bordes. El visor no carga las fotos originales ni abre o cambia partidas.

## Dónde están los dos cambios de pendiente

Las distancias horizontales se refieren al eje de la [vía 292662915](https://www.openstreetmap.org/way/292662915) desde el Teatro Bretón. S crece al subir y E hacia la izquierda de quien sube. X e Y son metros de ETRS89 / UTM 30N, EPSG 25830, una vez restado el origen (437250, 4572050). Z está en metros sobre la referencia de 900 m usada en el proyecto. El [eje](../medicion_desembarco.json) proporciona el extremo y los dos vectores unitarios. Se mide esta escalera por separado de las [tabicas curvas](../Tabicas/LEEME.md), el paso lateral bajo el pórtico y la escalinata junto a Trigo 3.

El [perfil](Perfil_recta.json) usa 126 retornos de suelo de la pasada 7531 de 2025. Se excluyeron los edificios y la huella ya conocida del pretil con 25 cm de resguardo. Tres planos enlazados en dos cambios de pendiente describen la aproximación, la parte más inclinada y la plataforma de arriba. En el eje medio se obtiene lo siguiente.

| Magnitud | Ajuste completo | Extremos al retirar una banda de observaciones |
|---|---:|---:|
| Inicio S | 88,199 m | 88,113–88,235 m |
| Fin S | 91,120 m | 91,109–91,135 m |
| Longitud horizontal | 2,922 m | 2,888–3,008 m |
| Desnivel | 2,004 m | 1,975–2,061 m |

La cota local del primer cambio es 105,353 m y la del segundo 107,357 m. La pendiente central estimada es 68,6 %. El error cuadrático medio del ajuste es 2,89 cm. Los extremos de la tabla son variaciones de sensibilidad al retirar bandas, sin atribuirles una probabilidad estadística. Los cantos siguen la oblicuidad del plano central mediante T = S − 0,12914 E. Los dos cambios son intersecciones de planos. Para dibujar las hipótesis se deja media huella entre cada extremo del plano inclinado y el primer o último frente.

La [comprobación de 2018](../Tabicas/Fechas_2018.json) ajusta las alturas con referencias externas de las pasadas 70 y 71. En el perfil recto solo interviene la 71. Los 19 ecos clasificados como suelo incluyen tres de la plataforma superior. Su ajuste da 3,356 m de desarrollo y 2,241 m de desnivel. Incluyendo últimos retornos próximos al terreno se llega a 36 observaciones y 3,096 m por 2,057 m. En ambos casos la pendiente inferior llega al límite del ajuste. En la franja central las 17 observaciones antiguas quedan en mediana 14,95 cm por encima del ajuste reciente. La serie de 2018 tampoco resuelve los frentes individuales.

Sobre 52 puntos centrales de 2025 el plano sin gradas presenta un error cuadrático medio de 3,07 cm. Las superficies con tabicas verticales arrojan 7,11, 6,49 y 6,18 cm. Al ensanchar el filtro desaparece gran parte de la diferencia. La separación de las muestras y el ángulo de barrido son comparables al paso buscado. Las repeticiones de señal cambian con la dirección adoptada. No se ha usado ese barrido para certificar el número de gradas.

## Lo que distinguen las fotografías

* [Pelayo2, 21 de agosto de 2002](https://commons.wikimedia.org/wiki/File:SepIglSalvador_21.8.2002.jpg) · [Cámara K30](Web/K30_N10.png). Se rastrearon gradientes a distintas posiciones y pendientes. La serie proyectiva de nueve cantos oscuros predice la franja clara de encima a 0,19 píxeles de la transición observada, sin utilizarla en ese ajuste. Las dos líneas que siguen por abajo ya se curvan. El borde de arriba podría pertenecer a la entrega de la plataforma.
* [Wamba Wambez, 24 de julio de 2010](https://commons.wikimedia.org/wiki/File:IGLESIA_DE_SAN_SALVADOR_-_panoramio.jpg) · [Cámara K04](Web/K04_N10.png). La vista cercana ofrece tres líneas superiores y a la derecha parte de una cuarta. El cálculo usa los píxeles del archivo de 4288 × 2848 con corrección radial estimada. Para comparar la posición se expresa el error en píxeles equivalentes de una copia de 960 de ancho. Las dos ópticas del visor y Blender conservan la focal y la posición estimadas sin curvar el encuadre.

Los [trazos](Trazos.json) se comparan con los cantos proyectados. Cada canto aporta una mediana de error vertical y se calcula la media cuadrática de esas medianas. Se usaron 181 lecturas lejanas y 111 cercanas. Las dos columnas de la derecha suprimen una traslación vertical global por foto para estudiar solo la separación entre cantos.

| Hipótesis | Huella | Alza | K30 directa | K04 directa | K30 centrada | K04 centrada |
|---|---:|---:|---:|---:|---:|---:|
| 9 | 32,46 cm | 22,27 cm | 16,07 px | 5,97 px | 1,05 px | 5,93 px |
| 10 | 29,22 cm | 20,04 cm | 11,17 px | 4,26 px | 1,26 px | 1,55 px |
| 11 | 26,56 cm | 18,22 cm | 15,48 px | 7,91 px | 3,53 px | 2,01 px |

La [perspectiva](Perspectiva.json) por sí sola sugiere huellas de 30,66 cm en K30 y 28,07 cm en K04. Con diez divisiones se mantiene un desplazamiento de −11,10 px en la foto lejana y −3,97 px en la cercana. Las direcciones visuales [se cruzan](Cruce.json) con unos 5,5° cerca de la cabeza. Desplazar un píxel la lectura lejana puede cambiar la profundidad estimada en casi 19 cm. Estas limitaciones justifican conservar las tres soluciones. La de once explora hasta dónde podría llegar el error al incluir indebidamente el primer canto curvo.

## Pretil y terraza hacia el jardín

[Paño exterior](Capturas/Recta_R04_PICO.png) · [Cara interior desde el atrio](Capturas/Recta_R03_PICO.png) · [Llegada entre árboles](Capturas/Recta_C106_N10.png) · [Secciones del paño](Terraza.json)

Solo se han dibujado 1,07 m de [pretil derecho](Lateral_R.glb) entre S 89,256 y 90,321. Allí hay tres retornos de 2025 sobre la línea esperada, clasificados como vegetación baja. La altura sobre el plano es de unos 63–68 cm. El vuelo antiguo no aporta una línea equivalente. La longitud y la sección de 42,2 cm son provisionales. Entre el [murete de la rampa](../Ladera/LEEME.md) que acaba en S 85 y el inicio de esta pieza quedan más de cuatro metros ocultos por copas. El lateral libre del dibujo no acredita un hueco transitable en la calle. El corte E de −2,165 a 2,866 m entre ambas referencias laterales tampoco acredita el ancho útil de la escalera.

En la [terraza](Terraza_Q.glb), Q recorre la alineación de parcela hacia el norte y R apunta al jardín. La [ficha de secciones](Terraza.json) identifica la línea de Catastro, los extremos locales y las dos direcciones. La coronación que se ensaya va de Q 2,296 a 17,493 m. De los retornos candidatos están a menos de 10,5 cm de la línea 37 de 50 en 2025 y 8 de 15 en 2018. En ambas fechas predominan los clasificados como vegetación. La banda central de su dispersión transversal sugiere la anchura de estudio de 42,2 cm. La longitud, la aparición de piedra, la altura de cierre y el encuentro con los extremos necesitan inspección. El [remate esférico](Pico_Q.glb) se puede retirar por separado. Su posición se infiere de un solo eco a 71,7 cm sobre la línea de coronación y de la silueta lejana.

### Por qué se ensaya otro apoyo del jardín

Entre Q 10,1 y 17,3 m, R 0,56 y 3,75 m, [el jardín](Jardin.json) cuenta con tres retornos de suelo en 2025 y treinta en 2018. La malla de medio metro forma picos junto al desnivel. Se probó un ajuste cuadrático con 157 observaciones recientes y 77 antiguas en una franja más amplia. La corrección desplaza [122 nodos](Apoyo_jardin.json) entre −3,670 y +1,478 m. En [el pie del muro](Canto.json) se sustituyen en memoria 73 triángulos por 231 con 79 vértices añadidos, siete de ellos de apoyo. El control geométrico del jardín conserva la cota interpolada original en los 18.950 ecos recientes de suelo comprobados. Este control excluye la excavación visual bajo las tres escaleras.

La discrepancia absoluta mediana con las treinta observaciones antiguas de la zona sombreada baja de 62,96 a 6,29 cm. Esos puntos participan en el ajuste. La mejora mide la coherencia interna, sin constituir validación independiente. Quedan puntas de terreno bajo el muro y encuentros irregulares en el suelo del atrio. En las capturas se conserva el color de la malla de trabajo para distinguir dónde acaba el pavimento contrastado.

## Qué decidiría el recuento

La verificación más útil es una toma actual a ras de peldaños, lateral y sin recortar el borde de arriba o el primer tramo curvo. Deben quedar identificados el primer frente recto y la última transición a la plataforma superior. Conviene registrar dos anchos de huella, tres alturas de tabica consecutivas, el ancho entre pretiles y la cota a cada lado del murete. El [cuaderno de campo](../Uso_del_cuaderno.txt) incluye el recorrido. Hasta tener esa lectura se mantiene el suelo de la partida y el estudio permanece desmontable.

## Créditos

Obra derivada de LiDAR-PNOA-cob3 2022–2025 y LiDAR-PNOA-cob2 2017, CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, 40227, producto derivado sin carácter oficial. © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. [Identificación de los vuelos y las referencias de terreno](../Ladera/LEEME.md).

Los dos originales fotográficos enlazados son de Pelayo2 y Wamba Wambez, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Las lecturas, perfiles y localización de cantos se publican como adaptación [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). El proyecto no redistribuye los píxeles ni los emplea como texturas. Los créditos de las tomas de movimiento figuran en [Marcha y cámara](Movimiento.md).

