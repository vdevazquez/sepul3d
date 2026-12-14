# Elvira en la calle

[Abrir el comparador](Comparar.html) · [Fuentes de la sesión](Vistas/registro.json) · [Prueba de marcha](medidas.json)

Ensayo independiente de vestuario para la protagonista de *Los dos sacos*. El personaje que recibe la partida sigue siendo el de `PrototipoWeb/figuras.js`. Las alternativas se colocan sólo durante el dibujo de estudio. Las calles, las alturas, los personajes del entorno, la luz y los apoyos proceden de una partida del prototipo.

## Tres lecturas de una misma pose

* **Juego.** Elvira con el vestuario, el rostro y las articulaciones de la página de referencia.
* **Postura.** La misma malla. La arriera apoya una mano cerca de la bandolera, aparta un poco la otra, inclina la cabeza hacia quien escucha y flexiona el codo al preguntar. Dos segmentos de longitud fija unen cada hombro y palma. Se conserva la trayectoria de los pies.
* **Viaje.** El gesto anterior con prendas y cabeza nuevas. El paño de la cabeza se recoge en la nuca. La cara tiene una sola superficie para nariz, mandíbula y pómulos. El ojo, los labios y las cejas se mueven por separado. El manto de los hombros lleva un remate más estrecho, el bajo azul cae más sobre las botas y queda recogido de un lado. El contorno de las manos diferencia el pulgar y los cuatro dedos.

En el comparador, arrastrar la división permite ver las dos versiones en el mismo sitio. La captura de seguimiento conserva la cámara jugable. Para las demás se colocó una cámara de observación a 1,65 m sobre la cota interpolada del terreno en su propia posición. Se verifican las dieciséis entradas de su matriz para cada par y se conserva la lente en el registro. Las vistas de conversación usan la partida 02 y una aproximación a Sol con el mando. El guion abre el diálogo con la interacción normal y toma sólo el lienzo 3D. La postura de escucha y la de respuesta son pruebas de dirección de actores. La conversación corriente sigue usando el menú del juego.

## Puntos de partida históricos

El [Códice rico T-I-1](https://rbme.patrimonionacional.es/s/rbme/item/11337) de las *Cantigas de Santa María* se conserva en la Real Biblioteca del Monasterio de San Lorenzo de El Escorial. Para localizar los folios se contrastaron el [manifiesto de Patrimonio Nacional](https://rbdigital.realbiblioteca.es/files/manifests/T-I-1.json) y las fichas del Centre for the Study of the Cantigas de Santa Maria de Oxford. Las siguientes láminas se consultan en origen.

| Folio y cantiga | Observación de la miniatura | Decisión de dibujo |
| --- | --- | --- |
| [35v](https://imagenes.patrimonionacional.es/iiif/2/T-I-1%2FT-I-1_fol-035V.jpg/full/900,/0/default.jpg) · [23](https://csm.mml.ox.ac.uk/index.php?p=mss_view&rec=338) | En el segundo registro a la derecha, el paño claro bordea la cara. Una tela azul cambia de dirección sobre el brazo en la escena de las vasijas. | Dejar el rostro legible sobre el fondo, recoger el tejido por detrás y doblar el codo. |
| [215r](https://imagenes.patrimonionacional.es/iiif/2/T-I-1%2FT-I-1_fol-215R.jpg/full/900,/0/default.jpg) · [159](https://csm.mml.ox.ac.uk/index.php?p=mss_view&rec=292) | A la izquierda de la escena del cofre en el segundo registro, una figura azul lleva rojo sobre el hombro y una mano en alto. | Conservar el contraste de rojo y azul que caracteriza a Elvira y aligerar la franja del cuello. |
| [237r](https://imagenes.patrimonionacional.es/iiif/2/T-I-1%2FT-I-1_fol-237R.jpg/full/900,/0/default.jpg) · [178](https://csm.mml.ox.ac.uk/index.php?p=mss_view&rec=313) | Junto a una acémila se ven prendas de largos distintos. En una escena de labor el cuerpo se inclina hacia los animales. | Estudiar el bajo al caminar y diferenciar el brazo que sostiene del que se mueve. |

Son miniaturas cortesanas del siglo XIII con convenciones narrativas. No permiten atribuir a una arriera de Sepúlveda de 1300 un corte, tejido, tinte o adorno concretos. Los motivos, la joya, el recogido, la combinación de prendas y la larga bandolera son decisiones de ficción. El estudio se dibujó con geometría propia. Ninguna miniatura se distribuye con el proyecto.

## Qué cambia en el cuerpo

En reposo, el personaje del juego mantiene los codos casi extendidos y las manos a alturas parecidas. Al bajar un hombro, adelantar la cabeza unos milímetros y apoyar una mano junto al pecho, aparece una diagonal que une el rostro, la correa y la bolsa. El otro brazo queda libre para abrir la conversación. La cofia clara enmarca la cara y deja un nudo visible por detrás. El rojo de los hombros orienta la vista al seguir a Elvira entre la piedra y el suelo.

| Medida en [la prueba de postura](medidas.json) | Juego | Postura | Viaje |
| --- | ---: | ---: | ---: |
| Ángulo interior del codo izquierdo en reposo | 155–160° | 49–51° | 53–55° |
| Ángulo interior del derecho en reposo | 155–160° | 136–138° | 136–138° |
| Menor ángulo del derecho en la conversación | 155° | 88° | 88° |
| Altura media de los vértices del ojo en reposo, intervalo | 1,542–1,552 m | 1,533–1,544 m | 1,525–1,535 m |
| Separación mínima del bajo al suelo en marcha recta | 233 mm | 233 mm | 165 mm |
| Triángulos del personaje | 6.488 | 6.488 | 17.582 |
| Mallas visibles del personaje | 11 | 11 | 11 |

Se compararon las tres versiones en 660 instantes de cuatro series a 60 Hz. La prueba comprueba las matrices de ambas botas, el anclaje de la cuerda cuando está tomada y la restitución de todas las matrices y mallas del actor tras cada toma. En esos instantes no se midió desplazamiento de los apoyos ni del anclaje por la sustitución. La proximidad al pecho se mide desde una referencia fija del tronco. La correa no tiene un vínculo físico con los dedos.

En [la captura de seguimiento](Vistas/juego_viaje.jpg) el contador de Three.js pasó de 322.287 a 333.381 triángulos, un 3,44 % más, con 391 llamadas de dibujo en ambas vistas. En el encuadre más corto del rostro pasaron de 44.422 a 55.272 y de 72 a 73 llamadas. Los recuentos corresponden al último dibujo de cada encuadre y dependen de la parte visible del pueblo.

El coste registrado en Node.js incluye sólo la aplicación de la variante en un equipo compartido. En los 180 instantes de marcha recta, la mediana de la postura fue 0,010 ms y la de viaje 0,522 ms. La versión de viaje recalcula las normales de las mangas y del bajo en cada pose. Su percentil 95 alcanzó 45,19 ms de tiempo transcurrido en esa ejecución. Estas cifras incluyen esperas del proceso entre tareas simultáneas. Quedan por medir el coste de GPU y la fluidez de las variantes en movimiento con el pueblo completo.

## El paso de la Subida El Salvador

En el primer dibujo, la manga derecha asomaba a través de la capa durante la zancada. Al alargar la saya, la parte alta de las botas atravesaba algunos pliegues. Ahora se recoge la lana que queda debajo de la capa y cada sección de la saya rodea las dos piernas. La rodilla adelantada levanta el delantero al salvar un desnivel. Se conserva la animación original de las piernas.

[El control de superficies](roces.json) examina 5.353 instantes a 60 Hz. En cada uno se cruzan los triángulos de cada manga superior con las caras exteriores del manto y los de cada caña con las caras laterales de la saya.

| Serie | Instantes | Cruces de esas cuatro parejas | Menor altura del borde sobre la calle |
| --- | ---: | ---: | ---: |
| Reposo | 60 | 0 | 186,4 mm |
| Marcha recta | 180 | 0 | 164,6 mm |
| Aproximación a Sol y gesto | 151 | 0 | 171,5 mm |
| Subida por el eje del juego | 4.841 | 0 | 40,6 mm |
| Marcha con el ramal tomado | 121 | 0 | 157,6 mm |

La ruta usa el arranque y el seguimiento automáticos del prototipo hasta que se desactiva el seguimiento. La última posición proyecta al metro 92,735 de un eje de 92,830 m. El menor margen en el bajo aparece en el metro 89,554, tic 4.674. Se evalúan 32 vértices del borde inferior sobre el terreno de juego. El ensayo no mide el espacio entre vértices, las caras interiores, un posible pliegue de la saya sobre sí misma ni los cruces con la bolsa, el cordón o los dedos. Tampoco cubre la carrera, la bajada ni el porte de sacos.

## Volver a abrir y repetir

[Elvira.blend](Elvira.blend) se guardó comprimido y se volvió a abrir con Blender 4.3.2. Hay cuatro colecciones en metros con la raíz en el origen. Al abrir el archivo se ve **En reposo**. En el listado de objetos, activa el icono del monitor de **A pie**, **Pregunta** o **Escucha** y desactiva el de la pose anterior. Cada pose contiene 11 mallas y 7 articulaciones. En vista sólida el color procede del atributo de vértice `Tinte`. El material lee ese mismo atributo. `Tejido` identifica la superficie. Son poses editables independientes. El sombreado, los bordados y la iluminación del juego se consultan en las capturas.

Con las dependencias del prototipo instaladas y desde esta carpeta se pueden regenerar las pruebas y el archivo de trabajo.

```sh
node probar.mjs --guardar
node roces.mjs --guardar
node intercambio.mjs /tmp/Elvira_poses.json
blender -b --factory-startup -t 1 --python-exit-code 1 --python taller.py -- /tmp/Elvira_poses.json Elvira.blend
```

El [verificador](verificar.py) comprueba las firmas de los JPEG, de los programas de cámara y vestuario y de la partida. También compara las posiciones, el reloj, las matrices y la lente entre formas de cada toma. Con `--juego` comprueba además la firma de la copia empaquetada. Si la página ha cambiado desde la sesión es normal que difiera esta última firma.

Para repetir las vistas con Chromium y Playwright, se admite otra copia empaquetada a través de `--juego`. La opción `--solo-web` comprueba el comparador sin volver a tomar imágenes. El comparador se puede abrir directamente con los archivos extraídos. Para ver los folios de Patrimonio Nacional y las fichas de Oxford se necesita conexión.

```sh
LP_NUM_THREADS=1 MESA=1 python capturar.py --comprobar-web
python capturar.py --solo-web
python verificar.py
```

La cámara de seguimiento deja ver un pico en el borde trasero de la saya durante parte del paso. El vuelo sigue demasiado de cerca las piernas en algunas posturas. Las variantes permanecen fuera del juego y del proyecto Unreal. El estudio se limita a Elvira. El gesto del rostro se guía por el tiempo y por la intención de escuchar o preguntar. No hay sincronización con voz ni simulación de telas. Al llevar la mula se conserva la articulación del brazo del juego. La nueva forma de la mano y el ocultamiento de la cuerda en pantalla quedan pendientes de comprobar para ese caso.
