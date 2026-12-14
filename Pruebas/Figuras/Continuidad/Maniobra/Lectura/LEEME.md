# La mano en el cruce de la Barbacana

Al acercarse los dos caminantes, la cabeza de la mula tapa la mano de Elvira. El ensayo abre el hombro al pasar y baja el primer arco de cuerda. Para separar el efecto de la postura del de la cámara se mueven la arriera y la mula con el mismo guion. El control de comparación es la [versión D del ramal](../Presion/ramalD.js.txt). Se comprueba que las 3.260 muestras de la cámara sean iguales dentro de cada pareja.

## Lectura a 1.280 × 720

La [medición](Lectura.json) rastrea los triángulos de piel de la mano izquierda y los dos primeros tramos del ramal, con profundidad por píxel. Para identificar la piel se lee el código 5 del atributo de tejido. El puño de la manga no cuenta. Se dibujan además el resto de Elvira, la mula y los peatones que cruzan. El recuento no incluye la arquitectura, los árboles, las diferencias de color, el desenfoque ni la interfaz.

El umbral de trabajo exige al menos diez píxeles de mano y cinco del segundo tramo en un mismo fotograma. El primer tramo se conserva en las tablas para poder distinguir la lectura del cabo de la visibilidad efectiva del agarre.

| Cámara | Serie sin abrir | Serie con apertura | Entre 40 y 42 s sin abrir | Entre 40 y 42 s con apertura |
| --- | ---: | ---: | ---: | ---: |
| Normal | 83 / 211 | 106 / 211 | 14 / 60 | 37 / 60 |
| Suave | 85 / 211 | 109 / 211 | 17 / 60 | 44 / 60 |

A los 41,000 s el control anterior registraba cero píxeles en los tres componentes. En la nueva pose aparecen 14 píxeles de mano y 5 del segundo tramo con cámara normal, o 50 y 20 con cámara suave. El primer tramo sigue oculto en ambas vistas. El criterio mide la presencia simultánea de mano y cuerda en la proyección. No demuestra una percepción clara de cada dedo ni del punto de unión.

## Contactos al andar y al forzar el paso

La prueba de presión separa 11 recorridos de juego y 32 maniobras con entradas sostenidas contra obstáculos. Los 16 orígenes están sujetos a la misma migración de guardado que el juego. Dos se reajustan por el pretil en Fernán González. Se comprueba la posición resultante antes de mover a nadie.

El examen usa el eje de los segmentos visibles y los triángulos de las figuras. Excluye la unión de 57 mm de la anilla y los primeros 82 mm junto a la mano con la cuerda sujeta. Para el suelo se considera también el radio exterior de 12 mm. La columna de figuras cuenta una sola vez cada fotograma con uno o varios cruces. Por eso las cantidades por pieza pueden sumar más que el total.

El [registro del plano 10](Presion.json) conserva las huellas de las fuentes y las sumas por pieza. Cada cifra cuenta fotogramas, incluidos los consecutivos de un mismo roce. Los totales de cuadros incluyen momentos con el cabo oculto. La simulación avanzó siempre a 60 Hz.

| Serie | Dibujo | Cuadros | Figuras sin abrir | Figuras con apertura | Suelo con apertura | Pared con apertura |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Recorridos de juego | 30 Hz | 5.455 | 48 | 46 | 0 | 0 |
| Recorridos de juego | 60 Hz | 10.913 | 96 | 96 | 0 | 0 |
| Presión deliberada | 30 Hz | 6.400 | 1.052 | 1.052 | 2 | 59 |
| Presión deliberada | 60 Hz | 12.816 | 2.153 | 2.153 | 24 | 130 |

El giro del brazo deja ver la mano en más fotogramas, pero siguen pendientes los roces de la cuerda. En los recorridos de juego a 60 Hz, el eje corta la saya en 45 fotogramas y la palma o los dedos izquierdos en otros 45, incluidos 39 con el cabo suelto. Se detectaron siete contactos del antebrazo derecho y tres de sus dedos. La presión contra esquinas aún puede hundir la cuerda en suelo y muros.

Las siete secuencias de control de postura conservan inmóviles las uniones al repetir el mismo instante. Los extremos de la cuerda y sus anclajes difieren menos de 0,001 mm. Los ensayos se refieren a los cuerpos que usa la simulación con la versión identificada en el informe. Para revisar una prenda de dibujo superpuesta hay que medir también las caras de esa prenda durante su uso.

## Repetición

Se necesita Node 24, Python 3 y las dependencias del prototipo. En esta carpeta las órdenes siguientes regeneran los informes. La prueba de presión conserva las series detalladas en la ubicación temporal indicada por el sistema.

```sh
python contraste.py --guardar
carpeta=$(mktemp -d)
FASES="SinApertura Apertura" DESTINO="$carpeta" bash ../presion.sh
python presion.py "$carpeta" --guardar
```

[Guion de maniobra](../ManiobraV2.js) · [Medidor](medir.mjs) · [Mapa histórico de presión en el plano 9](../Presion/Mapa.html)
