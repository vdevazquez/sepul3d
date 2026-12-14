# Paso de costado y zona de carga

Una mula que llega junto al costado de trabajo puede apartarse unos pasos antes de que Elvira cargue. La animación recibe el desplazamiento total local `x,z` y la fracción interpolada `u`. El controlador coloca la raíz en esa fracción del recorrido sin variar el rumbo. Los cascos compensan el avance mientras apoyan y se levantan hacia su huella siguiente. En los extremos la pose vuelve a coincidir con la de reposo sobre el suelo que le corresponda.

## Ensayo aislado de los cascos

El [programa](apoyos.mjs) muestra 40 trayectos sobre la malla de calle junto al corral. Comienzan en 437.261,5 E y 4.572.122,7 N, en metros EPSG 25830, con rumbo 2,53212 radianes. Otros 160 trayectos repiten los movimientos sobre planos de prueba con un 30 % de pendiente transversal, un 30 % longitudinal en cada sentido o una combinación de −20 % y 20 %. Son gradientes en ejes locales de la mula. En cada superficie se ensayan ocho sentidos y recorridos de 14, 42, 71, 114 y 165 cm. Se alterna entre cero, uno y dos sacos.

| Medida en [Apoyos.json](Apoyos.json) | Resultado |
| --- | ---: |
| Muestras a 120 Hz | 46.240 |
| Pares de cascos y cañas contrastados | 1.109.760 |
| Cruces detectados | 0 |
| Cascos apoyados como mínimo | 2 |
| Límite inferior de separación entre cascos | 94,91 mm |
| Mayor alzada del casco | 60,00 mm |
| Mayor velocidad del centro del casco | 3,28 m/s |
| Poses repetidas en orden inverso | 1.160 |

El desplazamiento horizontal de cada apoyo, la penetración, la separación respecto al suelo y el desajuste de las articulaciones quedan por debajo de 0,01 mm en las muestras. En las zonas curvas, el contacto puede caer sobre una arista de la calzada que atraviesa la huella. Si se miran sólo los vértices del casco la separación aparente llega a 0,87 mm. La repetición de poses en orden inverso permite detectar dependencias del fotograma anterior.

En las direcciones axiales, una componente de menos de 0,00000001 m se considera nula para elegir qué pata inicia el paso. Se introdujeron residuos de ±10⁻¹⁴ m en otras 1.160 poses. La mayor diferencia entre entradas de la matriz mundial de las piezas fue 1,28 × 10⁻¹³.

La duración de ensayo es 0,87 s por tranco. La frecuencia de muestreo se fijó para examinar los contactos. La prueba no mide los fotogramas por segundo del dispositivo. Examina el movimiento de patas y cascos sobre superficies dadas. El espacio de la calle, la presencia de viandantes, la cámara, la cincha y los dedos de Elvira se comprueban aparte. Un desplazamiento admisible para los cascos puede quedar bloqueado por el muro o el carro en una partida.

Para repetir con Node 24 y las dependencias del prototipo instaladas, desde esta carpeta se ejecuta `node apoyos.mjs`. La opción `--guardar` actualiza el informe que incluye las firmas de los módulos.

## Por qué cambia el número de casos al cargar una partida

El [contraste de colocaciones](posiciones.mjs) ensaya las mismas 192 propuestas con tres inicializaciones. Se escoge carga o descarga, saco S1 o S2, radio de 1,73, 2,40, 3,80 o 5,30 m y uno de doce rumbos separados 30°. Las partidas 05 y 06 sirven como punto de partida. En este barrido sintético la mula está suelta y sólo se solicita ayuda para la distancia de 5,30 m.

| Inicialización | Admitidas | Demasiado cerca de Elvira | Puesto ocupado | Peana | Rechazo de la acción |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mismo código, sin los tres nuevos contornos | 168 | 8 | 16 | 0 | 0 |
| Colocar en un guardado 9 y después abrirlo | 162 | 8 | 16 | 0 | 6 |
| Abrir en plano 10 y después colocar | 154 | 8 | 16 | 10 | 4 |

Los filtros comprueban en ese orden el muro, la separación de Elvira, los obstáculos ocupados y la disponibilidad de la acción en el relato. Cada propuesta se anota una sola vez. Las 168 combinaciones de la primera línea reproducen exactamente el [conjunto previo](Aceptadas9.json). Para aislar la influencia de las obras se excluyen sólo las familias de contornos `Margen`, `Curva` y `Peana` en la copia de módulos del primer control. No se modifica la calle jugable.

La diferencia entre las dos últimas líneas se explica por la restauración de la partida. Si la mula ya estaba allí antes de añadir la peana, el juego corrige 12 propuestas de carga. Elvira sigue en su punto. De los diez centros de mula que chocarían con la peana, ocho vuelven a quedar en condiciones de trabajar. Otros dos quedan detrás del cierre. Los dos centros restantes, a 1,73 m y 60°, se ajustan por la proyección del cuello. Para cada posición se repite el ensayo con cada saco.

En cambio, al colocar la mula sobre un plano que ya contiene la peana, el barrido aplica directamente las reglas de ocupación. Los casos con el centro sobre la obra se excluyen sin ejecutar el porte. Los dos recuentos responden a situaciones diferentes. El [informe](Posiciones.json) conserva las posiciones iniciales, los desplazamientos, el obstáculo o el mensaje concreto de la misión. Una combinación admitida por esos filtros todavía necesita el ensayo geométrico del traslado.

Para repetir se ejecuta `node posiciones.mjs --guardar`. Los barridos completos de trayectorias se hacen aparte desde [variantesPorte.mjs](../variantesPorte.mjs) y el [banco de porte](../../Porte/).

## El contacto de los sacos con la albarda

El costado de trabajo del carro queda libre al recoger la lona. En los ejes locales del carro del corral, los centros de los sacos son `[±0.257, 0.679, -0.26]` en metros. Sólo ese carro adelanta los sacos hacia las manos de Elvira. Las dos cargas fijadas al cuerpo de la mula tienen el origen local `[±0.447, 1.006, -0.057]`.

En la albarda cambian tres dimensiones de la malla. La escala `[1.5, 1.229, 0.42]` deja un perfil más alto y pegado al animal. El producto de los tres factores es 0,7742700. Antes era 0,7742735. La diferencia del factor de volumen entre ambas versiones es de −0,00045 %. Ambos factores equivalen al 77,43 % del volumen de la malla a escala unidad. El cambio de forma es una decisión visual. Quedan por simular el peso, la presión del grano contra la tela y las cinchas que lo mantienen en su sitio.

[El ensayo](carga.mjs) compara en reposo las mallas de ambos sacos con el aparejo y con los cabos de la rotura. Mide de vértice a cara y entre aristas, y comprueba el cruce de cada arista con las caras de la otra malla. En posición horizontal con ambos sacos, la menor separación de S1 al aparejo es de 2,69 mm y la de S2 de 10,99 mm. La de S2 a los cabos es de 28,25 mm. Son holguras de malla, no ataduras verificadas.

La segunda parte de [Carga.json](Carga.json) examina la proyección en planta de los sacos durante una zancada a 1,60 m/s. Prueba S1, S2 y ambos durante 40 fases en 61 planos, desde el −30 % al +30 % longitudinal en intervalos de un punto porcentual. Los 3.279.360 vértices transformados quedaron dentro de la envolvente lateral de radio 0,595 m que utiliza el motor. El menor margen con uno solo fue de 2,05 mm y con ambos 36,49 mm. Esta comprobación no ensaya los obstáculos de una calle concreta.

Para repetir se ejecuta `node carga.mjs --guardar`. La distancia entre dedos y tela durante la toma y el depósito se comprueba por separado en [porte.mjs](../porte.mjs).

## El traslado en las tres series de posiciones

Se repitieron los recorridos con el primer cliente de la fila en su posición, rumbo y atuendo del juego. En cada uno se tomaron 36 instantes equidistantes del traslado y los momentos de toma, salida, llegada y depósito. Si la mula tenía que apartarse, se inspeccionaron antes 24 instantes de esa retirada y los apoyos anunciados por la animación.

| Recorridos | Admitidos | Retiros de la mula | Gestos para dejar paso |
| --- | ---: | ---: | ---: |
| [Control sin las obras](SinObras.json) | 168 | 38 | 8 |
| [Guardado 9 adaptado al 10](DesdePlano9.json) | 162 | 41 | 8 |
| [Colocación en plano 10](../variantesPorte.json) | 154 | 36 | 8 |

En los tres grupos hubo rutas con margen positivo para todos los casos admitidos. No se detectaron cruces del centro de la mula con muros durante el desplazamiento previo, ni del personaje o de la cámara con muros en el traslado. En ese segundo tramo entraron en cuadro los puntos de referencia del saco, los pies y la cabeza. Las dos palmas llegaron a sus objetivos con un error inferior a 0,01 mm en el cierre. La prueba se limita a posiciones y puntos de encuadre. Los cruces entre superficies y la ocultación por objetos interpuestos se estudian en el [banco de porte](../../Porte/).

Las tres órdenes desde esta carpeta escriben el informe correspondiente.

```sh
node ../variantesPorte.mjs --sin-obras
node ../variantesPorte.mjs --desde-guardado
node ../variantesPorte.mjs
```

## La planta del pie y la manga en la carga

[El control de huellas](huellas.mjs) usa las cuatro poses de partida del banco de porte con pasos de simulación de 7, 20 y 60 Hz. Se comparan los dos ejes horizontales que pide el planificador y el centro de cada pie de la figura. Este gesto emplea las huellas previstas por el porte sin el enlace automático de la marcha libre.

En [4.938 comparaciones](Huellas.json) coincidieron las dos coordenadas. De ellas, 3.474 corresponden al pie sobre el suelo. La deriva máxima del centro de apoyo entre dos muestras consecutivas fue de 0,0012 mm o menos.

También se leyó la orientación de cada manga a 120 Hz durante los primeros 1,35 s de cada traslado. En la carga de S2 la manga superior gira hasta 1.995°/s en el espacio del mundo y el antebrazo hasta 474°/s. Al levantar mucho el codo la solución actual puede torcer la manga sobre su eje. La palma alcanza 2,89 m/s o menos. El control de alcance no resuelve por sí solo esta torsión.

Para reproducir se ejecuta `node huellas.mjs --guardar`. En el informe, el elemento cero de cada pareja angular representa la manga superior, el uno el antebrazo. El giro local del antebrazo se mide con respecto a la manga superior.
