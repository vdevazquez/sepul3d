# Presión del ramal sobre el cuerpo, la calle y los muros

El [plano interactivo](Mapa.html) se puede abrir sin red. Selecciona una maniobra y la frecuencia de dibujo. Pulsa un círculo o una fila para ver el detalle por pieza. El inicio de cada trayectoria corresponde a la posición del jugador sobre el plano 9. Los puntos 1 y 15 incorporan la [recuperación de partidas en Fernán González](../../../Fernan/LEEME.md).

Este control fija el estado anterior al ensayo de cambio de postura. Usa el ramal D del plano 9. Los guiones de presión mantienen las teclas de desplazamiento junto a los obstáculos. El juego avanza a 60 tics por segundo. Cada frecuencia de dibujo reproduce los 16 emplazamientos con dos secuencias de entradas, 408 tics de desplazamiento lateral y 393 de giro, suelta e intento de retomar.

| Dibujo | Cuadros | Alguna figura | Saya de Elvira | Brazuelo de la mula | Rasante | Pared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 30 Hz | 6.400 | 1.052 | 807 | 172 | 2 | 59 |
| 60 Hz | 12.816 | 2.153 | 1.590 | 377 | 24 | 130 |

Los 11 recorridos ordinarios se evalúan [aparte](../LEEME.md). En este estado dan 48 cuadros con contacto a 30 Hz y 96 a 60 Hz. En la [serie a 60 Hz](../Final/Juego60.json) hay 39 cuadros de deslizamiento en la mano izquierda durante la suelta. Con la cuerda sujeta quedan 6 cuadros en esa mano, 45 en la saya, 7 en el antebrazo derecho y 3 en la mano derecha. Algunas piezas coinciden en el mismo cuadro. En esos guiones no se detectan intersecciones con el animal, el suelo ni la pared.

## Dónde intervenir

A 60 Hz, el desplazamiento lateral del punto 14, en la calle del Conde de Sepúlveda, concentra 329 cuadros de contacto con la saya y 115 cruces de pared. En el punto 7, en la calle Victoriano de la Serna, hay 245 cuadros con la saya. Durante el giro del punto 13 se observan 183 cuadros con el brazuelo. El primer objetivo es reducir los cruces en estas zonas sin introducir saltos del brazo al rozar la pared.

## Cómo se cuentan los cruces

El eje de cada cilindro se enfrenta a los triángulos visibles de la pose. La prueba omite los primeros 82 mm alrededor del anclaje de la mano mientras esta sujeta la cuerda y los 57 mm de acoplamiento de la anilla. Al soltar, la mano vuelve a contar desde cero. La rasante se compara con el borde de radio 12 mm cada centímetro y en las aristas de la retícula de 50 cm. El examen de muro exige que el tramo cruce un segmento de cierre a la altura de su cara. Las columnas cuentan cuadros distintos por categoría, incluidas las coincidencias entre dos piezas. La duración de la racha es el número de muestras consecutivas dividido por la frecuencia de dibujo.

Las coordenadas de cada corte del cuerpo y de los dos centros están en metros locales. Para restituir los valores EPSG 25830, suma 437.250 a la primera componente y 4.572.050 a la segunda. La tercera componente de un corte usa la altura local de la escena. En la tabla de piezas, la distancia máxima del cruce al anclaje sirve para distinguir un dedo cercano de un tramo atrapado en el paño. Esa distancia no mide la penetración de la tela. El campo `maxPared` del registro es un control conservador auxiliar de las mangas contra el plano tangente al cierre más cercano.

## Repetición

Desde esta carpeta, Node 24, dependencias del visor, Python 3 y Chromium con Playwright para el último control. La variable `RAMAL` selecciona el archivo histórico sin reemplazar la copia activa del visor. El registro detallado de cada cuadro se escribe en `Actual`. El agrupador se detiene si difiere cualquier recuento de la referencia autorizada. La verificación final comprueba las dos frecuencias, las dos maniobras y los dieciséis puntos en ventanas de 390 y de 1.280 píxeles.

```sh
for hz in 30 60
do
  RAMAL=ramalD.js.txt DIBUJO=$hz node traza.mjs
done
python indice.py Actual ../Final Actual
python mapa.py Actual
python verificar.py Actual
```

[Serie agrupada](Mapa.json) · [Fuente de los ejes urbanos](../../../../../Docs/Fuentes.md) · [Prueba geométrica](../../Hilo/Flanco/cordon.mjs)
