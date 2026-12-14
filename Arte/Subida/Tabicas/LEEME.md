# Subida El Salvador · cinco fragmentos de canto

**[Comparar las vistas en el navegador](Comparar.html)**. La barra permite alternar la superficie continua y el ensayo. Se conservan las parejas originales dentro de `Apoyo`. La primera vista asciende desde el Teatro Bretón. Las dos siguientes permiten inspeccionar el apoyo de la bota.

En el juego H06 con la nube de 2025, la variante se dibuja por defecto. **M → Subida · Comparar con el perfil continuo** guarda y recarga la vista con el perfil anterior. El botón de retorno recupera los cinco fragmentos. También se puede elegir el perfil anterior con `?perfilContinuo=1`. La maqueta `?mdt05=1` conserva su propio terreno. La ruta, la pendiente global y el perfil que recorre el cuerpo son los mismos en ambas vistas de 2025.

## Alcance y grado de certeza

La medición detecta cinco cambios locales de altura en la banda del empedrado entre los 77 y 88 m de recorrido horizontal. Se ha representado únicamente un fragmento por cada cambio, allí donde existen apoyos a ambos lados. La verticalidad de la cara, su extensión hasta los laterales, la forma del borde y la continuidad de las rampas requieren observaciones en la calle. Este estudio no establece el recuento del conjunto de la Subida. Tampoco resuelve la escalera recta de acceso al pórtico ni abre el ramal lateral.

| Fragmento | Posición T estimada | Altura ajustada | P5–P95 de la altura al remuestrear | Ancho representado | Desplazamiento d de los extremos técnicos |
|---|---:|---:|---:|---:|---:|
| 1 | 78,57 m | 14,5 cm | 13,4–15,8 cm | 1,96 m | −1,06 a +0,90 m |
| 2 | 80,58 m | 9,1 cm | 8,2–10,1 cm | 1,60 m | −0,84 a +0,76 m |
| 3 | 82,61 m | 12,3 cm | 11,5–13,3 cm | 1,96 m | −1,16 a +0,80 m |
| 4 | 84,52 m | 12,6 cm | 11,4–13,9 cm | 0,46 m | −1,02 a −0,56 m |
| 5 | 86,59 m | 12,3 cm | 11,0–14,0 cm | 1,16 m | −0,24 a +0,92 m |

Las coordenadas locales se obtienen de ETRS89 UTM 30N, EPSG 25830, restando 437250 m al este, 4572050 m al norte y 900 m a la cota ortométrica. S es la progresiva sobre el último segmento del eje OSM 292662915. E es la distancia transversal positiva hacia el suroeste, a la izquierda al subir. T indica la estación de la normal a la canaleta estimada y d mide la separación transversal respecto de su mínimo. Tras la última sección con apoyo, en S 85,80 m, su tangente sirve solo como referencia de coordenadas. El material no prolonga el canal a partir de esa sección.

La confianza en la existencia de cambios de altura es mayor que la de sus posiciones exactas. El cuarto es especialmente incierto. Su posición P5–P95 al retirar muestras abarca 84,51–84,87 m y la franja que supera el umbral de control tiene solo 46 cm de ancho. Los intervalos de la tabla miden sensibilidad dentro del ajuste y omiten errores comunes de vuelo, georreferenciación y selección inicial. No son intervalos topográficos certificados.

## Qué respalda el ensayo

**Vuelo de 2025.** Se retoman los 112 ecos simples de suelo de [Tramo_alto.json](../Planeamiento/Tramo_alto.json), con posiciones candidatas ya detectadas. Se ajusta una pendiente longitudinal con sección de fondo curvo y cinco incrementos de signo libre de transición suave. [Modelos.json](Modelos.json) compara veinte alternativas y validaciones por bandas. El ajuste sobre la sección U pasa de 3,42 a 1,76 cm de error cuadrático medio al introducir los cinco incrementos. El criterio de información BIC condicional pasa de −727,5 a −829,1. Este resultado compara ajustes a lugares ya seleccionados. La detección independiente figura en el estudio previo.

[Respaldo.json](Respaldo.json) contiene el criterio lateral, el marco, los índices y el remuestreo. Las 240 repeticiones con el 80 % de las muestras mantienen el signo ascendente de los cinco cambios. Cada porción representada exige observaciones por delante y detrás, entre 6 y 65 cm del centro, con separación transversal menor de 66 cm y dentro de un radio de 62 cm. Se comprueba un cambio local de al menos 55 mm y una diferencia con el ajuste menor de 85 mm. Se excluyen los fragmentos menores de 22 cm y se limita E a 0,16–2,13 m por el empalme y la marcha guiada. Son umbrales de selección del ensayo. Los 121 puntos de comprobación local se solapan con el ajuste.

**Segunda cobertura.** [Fechas_2018.json](Fechas_2018.json) separa los ecos del 15 de agosto de 2018 y los del 13 de septiembre de 2018. A menos de 1,15 m de la canaleta y entre T aproximada 77,5 y 87,6 m hay 18 y 17 ecos simples respectivamente. En 34 y 30 bloques exteriores, la mediana de 2025 menos 2018 es de −3,8 y −12,7 cm. Se evitan las mezclas de pasadas.

| 2018 | Error sin incrementos, retirando el nivel | Error con incrementos suaves | Error con caras a plomo | Desplazamientos que mejoran con caras a plomo |
|---|---:|---:|---:|---:|
| Agosto | 4,11 cm | 4,05 cm | 4,30 cm | 0 de 25 |
| Septiembre | 3,40 cm | 4,30 cm | 4,51 cm | 0 de 25 |

Los desplazamientos de control en planta son de hasta 15 cm por eje. La variante suave mejora en 15 de 25 combinaciones de agosto y en 3 de 25 de septiembre. La superficie a plomo ideal se comporta peor en ambos vuelos antiguos. Estos datos desaconsejan tomar la forma abrupta como demostrada.

**Cinco ortofotos.** El [análisis de claridad](Ortogonal.json) compara una banda central con dos flancos en 2014, 2017 y 2020, a 20 cm por píxel, y en 2023 y 2025, a 25 cm. Hay contraste positivo en 22 de 25 cruces tras descontar la deriva local de luminosidad y en 21 de 25 con el contraste bruto. Al desplazar la banda mediante la fase estimada a partir de las otras cuatro posiciones del mismo vuelo, el resultado es de 23 de 25. La señal disminuye a la mitad en torno a d −1,2 y +1,5 m. Al omitir por turno un vuelo o una posición fluctúa entre −1,4 y −1,2 m a la derecha, y +1,3 y +1,6 m a la izquierda. Estos valores describen una banda de color. Las anchuras de las caras no se infieren de ella.

**Perspectiva de 2002.** La foto de Pelayo2 muestra una separación entre el empedrado y el lateral, pero las once referencias de arquitectura no bastan para relacionar cada canto con una progresiva fiable. [La calibración libre](Orientacion_base.json) arroja un error mediano de 5,92 px y un ojo a solo 1,7 cm del suelo, físicamente inverosímil. [Al añadir la banda lateral, la línea central y una altura de observación plausible](Camara_con_banda.json) se obtiene 1,71 m y un error mediano de 5,57 px en los puntos de arquitectura. Quedan discrepancias de hasta 42 px en extremos de los cantos. Se conserva como contraste de disposición general. Los píxeles y las líneas ópticas se excluyen de la generación de geometría.

## De la nube al dibujo

[Tabicas.blend](Tabicas.blend) incluye la superficie nueva, el perfil anterior en una colección independiente y ayudas de estudio. [Tabicas.glb](Tabicas.glb) exporta la pieza de prueba. La malla que usan los motores procede de [Visible.json](Visible.json). Comparte con [Perfil_2.json](../Planeamiento/Perfil_2.json) 121 celdas y 70 aristas exteriores en precisión Float32. La superficie en planta es de 30,25 m². Sus 2647 vértices forman 5002 triángulos de suelo y 220 de caras verticales. La superficie de las caras verticales suma 0,734 m². La [reimportación de Blender](Reapertura_Tabicas.json) encuentra distancia máxima nula entre los vértices de origen e importados.

En cada cambio se mantienen las cotas medias sobre el perfil continuo y se reparte la altura entre la cara baja y la alta. El desplazamiento de cada extremo es inferior a 7,24 cm. Los fragmentos se reducen hacia sus bordes en una franja técnica de hasta 24 cm y se unen sin invertir la pendiente longitudinal. Las transiciones laterales son una solución de dibujo. [Series_prueba.json](Series_prueba.json) recoge dieciséis variantes, entre ellas una que crea contrapendientes y fue descartada. [Prueba_visible.json](Prueba_visible.json) contiene la opción elegida y los límites exactos.

[Distancias.json](Distancias.json) compara 152 retornos de la huella con toda la superficie. El error cuadrático medio de distancia tridimensional baja de 2,32 a 2,25 cm. El de altura a igual XY sube de 2,39 a 2,49 cm. En los diez retornos a menos de 9 cm de un canto, el error en Z pasa de 2,93 a 4,48 cm. En los otros 142 pasa de 2,35 a 2,29 cm. Una cara vertical carece de una única altura y la localización de la arista es incierta. Se conserva la solución suave para la marcha, las colisiones, las partidas y la cámara.

## Pruebas jugadas y controles

* [Marcha_H06.json](Marcha_H06.json) coteja 260 recorridos en primera persona, 260 en tercera y 100 de prueba de velocidad. Los 620 registros coinciden entre las opciones de H06 y con los del ensayo anterior. Son 219 090 pasos de simulación por opción. Acaban 616 recorridos. Las cuatro detenciones laterales conocidas se reproducen sin cambios, con cero contactos informados y cero cámaras bajas.
* [El control negativo](Superficie_H06_forzar.json) sustituye en memoria la altura de marcha por las superficies abruptas en 86 puntos de salto superior a 9 cm, en ambos sentidos. Resultan 172 detenciones. [El modo de juego](Superficie_H06_visible.json) y [el continuo](Superficie_H06_intacto.json) registran cero en los mismos pasos.
* [Rayos.json](Rayos.json) compara la función de altura con rayos independientes de Three.js sobre 5002 centros de triángulos, 120 posiciones de borde y 240 puntos a 3 mm de ambos lados. Se ensayan también 1088 posiciones del entorno. Coinciden los límites y las alturas, con residuo máximo de 1,43 × 10⁻¹⁴ m. Este error corresponde al cálculo, no al lugar real.
* [Selector_H06.json](Selector_H06.json) comprueba los mismos 5002 centros en las cuatro combinaciones de terreno y selector. Las dos variantes MDT05 son idénticas. Bajo la nube de 2025, la altura de marcha es idéntica y el apoyo sí cambia.
* [Suela_H06_sombra.json](Suela_H06_sombra.json) comprueba con Elvira 1221 poses y 351 648 sondas, incluyendo ambos sentidos y posiciones en reposo. La sustitución visual sin ajuste introducía penetraciones de más de 1 mm en 980 de 1659 suelas apoyadas. El ajuste conserva la trayectoria de la raíz y consulta la cota de dibujo para cada pie. En 1662 suelas en apoyo, ninguna penetra más de 1 mm. La mayor separación de la suela más próxima al piso es de 5,9 mm. La sombra se comprueba en el centro de cada triángulo próximo al pie, descontando 9 mm de desplazamiento técnico. No quedan desviaciones al micrómetro en ese muestreo. No se han ensayado todas las poses posibles ni los cuatro apoyos de la mula.
* [Vistas_apoyo.json](Vistas_apoyo.json) y [Pares.json](Pares.json) verifican las siete parejas del prototipo previo a la integración. Pose, rumbo, cámara, encuadre y luz coinciden dentro de cada pareja. En la vista guiada de subida el ensayo añade 8496 triángulos de dibujo y una llamada. En la vista de talón de tarde añade 9880 y una llamada. Se midió con Chromium y SwiftShader por software sobre hardware compartido. Los tiempos de cada toma puntual no estiman los fotogramas por segundo en una GPU dedicada.
* [Cotejo_H06.json](Cotejo_H06.json) compara la integración con 47 modelos frente a los 45 de la copia anterior. Las 14 posiciones, cámaras y luces coinciden. En seis tomas de bota y las dos bajadas, todos los píxeles coinciden. En las otras tomas cambian de 1 a 149 de los 589 824 píxeles, a la altura del acceso superior, con los mismos límites en pantalla en ambas variantes de suelo.
* [Interfaz.md](Interfaz.md) describe la separación entre marcha y dibujo. [REPRODUCIR.md](REPRODUCIR.md) da los comandos de verificación. La [ficha de campo](../Planeamiento/Ficha_perfil.pdf) permite contrastar el recuento real antes de completar las partes pendientes.

## Observación mínima de campo

Antes de consultar la tabla, recorrer la Subida desde el teatro y anotar de abajo arriba cada frente visible y cada interrupción. Identificar los encuentros con la canaleta y las rampas de los dos costados. Hacer una vista a pie antes de la zona y otra desde el desembarco mirando hacia abajo. Para cada cambio, tomar dos diagonales superpuestas que muestren ambos extremos con una regla rígida en el plano del frente. Medir el resalte en el centro y a 80 cm a derecha e izquierda, la anchura libre de las rampas, la separación hasta el siguiente canto y las longitudes de los descansillos. Si falta una arista o se oculta, registrar «sin observación». El GPS del teléfono sirve para localizar la secuencia, sin precisión suficiente para fijar las aristas. Evitar personas, ventanas privadas y matrículas. Las imágenes pueden conservarse en el dispositivo.

## Procedencia

- [LiDAR PNOA, bloque 437-4573](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462). Vuelo del 13/9/2025. Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es.
- [LiDAR PNOA, bloque 436-4574](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10302473). Campaña 2017, tomas de 2018. Obra derivada de LiDAR-PNOA-cob2 2017 CC BY 4.0 scne.es.
- © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.
- Cinco mosaicos PNOA. Obra derivada de PNOA histórico, PNOA MA 2023 y PNOA LiDAR ortoimagen expedita 2025, CC BY 4.0 scne.es. IGN y Sistema Cartográfico Nacional de España. Se emplea la serie de luminosidad por centro de píxel de Planeamiento.
- [Vía 292662915](https://www.openstreetmap.org/way/292662915). © Colaboradores de OpenStreetMap, ODbL 1.0. El eje original permanece en la base de partida.
- [Fotografía de Pelayo2, 21/8/2002](https://commons.wikimedia.org/wiki/File:SepIglSalvador_21.8.2002.jpg), CC BY-SA 3.0. Mediciones sobre la copia de 960 × 1440. Contraste con medidas de Rowanwindwhistler, Wamba Wambez y Borjaanimal en OpticaPuertas. Las observaciones derivadas de fotografías están separadas y sujetas a [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). No se texturiza ni se generan superficies a partir de esos píxeles. No hay imágenes municipales ni del Catastro en el estudio.

Se conservan como controles separados la segunda cobertura, el análisis del color y el cotejo óptico. La malla experimental se calcula en su integridad con la cobertura de 2025. Las máscaras de los extremos son límites técnicos de prueba.
