# Entrar y salir del soportal con el teclado

[Resultados de movimiento y mapa](Control.json) · [Contraste del cabeceo](Inclinacion.json) · [Arquitectura de España 18](../LEEME.md)

El problema se percibía al girar junto a las vigas. El brazo debía ceder deprisa ante un pilar y la mirada bajaba y subía varias veces en la misma maniobra. También cambiaba de golpe la distancia al cruzar el límite de la galería.

El prototipo comprueba la cota libre bajo el techo, la reja del 19 y los dos soportes del 20. En la continuación hacia el oeste tiene en cuenta el bajante, los salientes de la carpintería y los balcones contiguos. La retirada ante los pilares depende de su distancia y del ángulo de giro. Durante los 1,82 m de transición se reduce progresivamente el efecto de la previsión de marcha de la calle. Ante una obstrucción sigue mandando el límite físico. La mirada se amortigua también en el interior.

## Qué se mueve

[La prueba de mandos](mandos.mjs) ejecuta la función de entrada de `juego.js`, el teclado del prototipo y el controlador de Elvira. Las teclas se registran en el instante de cada orden. El puntero se muestrea a 120 Hz. El paso de juego y la cámara se actualizan a 60 Hz. La cámara se vuelve a leer al dibujar, con tiempo transcurrido cero. La prueba se ejecuta en Node, sin navegador ni dibujo de píxeles en pantalla.

En los 130 perfiles hay marcha atrás, cambios de sentido, carrera diagonal, frenada, arrastre de ratón, rueda, flechas, dos vueltas completas y pivote junto al pilar. Se alternan lecturas a 30, 60 y 120 Hz, con algunas pasadas de zoom e inclinación extremos y otras de movimiento reducido. Las 23.796 lecturas comprenden 23.666 intervalos dentro de una misma toma.

Los [límites de la galería](bordes.mjs) se recorren a pasos de 10 cm como máximo. Se descartan los puntos dentro de las casas o demasiado próximos a un obstáculo. En tres lados hay espacio de paso. En el cuarto se ve el fondo de la galería. Los ensayos toman tres posiciones por lado, dejan 93 cm para ganar velocidad y cruzan en ambos sentidos con las ocho combinaciones rectas y diagonales de WASD. A 60 Hz se ensaya la distancia inicial. A 30 Hz se repiten tres configuraciones más exigentes de rueda y mirada.

| Paso por el límite | Cruces | Lecturas | Mayor avance de lente al cruzar | Mayor cambio de inclinación inducido al cruzar |
|---|---:|---:|---:|---:|
| 60 Hz | 144 | 7.200 | 13,63 cm | 1,11° |
| 30 Hz con rueda e inclinación forzadas | 432 | 10.800 | 25,84 cm | 2,22° |

Las cifras de cruce solo usan el par de lecturas a ambos lados del umbral. Al incluir las dos lecturas próximas a cada lado, los máximos de avance son de 21,20 y 49,82 cm. El cambio inducido descuenta el giro vertical solicitado por el jugador.

## Qué se ve

Se comparan dos ejecuciones con los mismos mandos. La [variante previa](variante.mjs) conserva el ajuste angular en la calle y lo desvanece al entrar en la galería. La actual mantiene la amortiguación en toda la marcha libre. La [comparación](comparar.py) exige que la posición de los pies y de la lente, el rumbo, el tiempo, el brazo y la opacidad sean idénticos en las series. La resolución del registro es de siete decimales.

| Perfiles de marcha y giro | Previa | Actual |
|---|---:|---:|
| Intervalos con cambio inducido mayor de 5° | 69 | 0 |
| Cambio inducido máximo a 30 Hz en los perfiles de marcha | 11,60° | 2,22° |
| Cambio inducido máximo a 60 Hz en los perfiles de marcha | 7,92° | 1,11° |
| Caja del tocado completa en 16 por 9, con opacidad de al menos el 50 % | 20.645 de 20.706 | 20.673 de 20.706 |

El filtro tarda en alcanzar el ángulo final al invertir la marcha. En los perfiles de teclado, la diferencia de inclinación entre ambas ejecuciones tiene una mediana de 0,41°, un percentil 95 de 5,65° y un máximo puntual de 18,33°. El [control de encuadre](optica.mjs) coloca la cámara de Three.js y anima a Elvira con el módulo de pisadas. En la versión actual el centro del tocado queda en pantalla en las 20.706 lecturas con al menos media opacidad, tanto en 16 por 9 como en 9 por 16. Entre las 21.708 lecturas de cualquier opacidad positiva se pierde ese centro en dos vistas verticales. La caja que contiene la cabeza mantiene al menos 9,29 cm de profundidad en cámara. El plano de recorte queda a 5,2 cm.

En 2.088 lecturas el personaje desaparece del encuadre al acercarse la cámara. Quedan 167 desplazamientos de lente superiores a 40 cm entre los 23.666 intervalos, con un máximo de 75,66 cm durante un giro con el ratón a 30 Hz. Un desplazamiento de lente en medio de un giro incluye el recorrido en arco y el movimiento del personaje. El máximo cambio de la longitud del brazo es de 65,60 cm. Falta valorar en pantallas físicas el efecto de los giros extremos y el tiempo de recuperación de la mirada.

## Qué se comprueba en el escenario

En las 41.796 lecturas se comprueban los obstáculos y el brazo contra las mallas de los números 16, 17, 18, 19 y el lote del 20 al 24. El [control del rectángulo cercano](../recorte.py) incluye además la cubierta de Casco. Se ensayan los formatos 9 por 16, 16 por 9, 20 por 9 y 32 por 9. En los cuatro formatos se obtienen cero cortes. Los 41.090 segmentos rectos entre centros de lente consecutivos quedan libres de estas mallas. En los perfiles de teclado se deja la mula lejos. El paso con ramal y el contacto de los animales se prueban en el [banco de marcha y giro](../Marchas.json).

[La prueba del plano](mapa.mjs) reproduce las llamadas de dibujo de la flecha para la brújula, el mapa y la ortofoto. Se usa una superficie de prueba sin descargar la foto. En las 369 proyecciones muestreadas, la transformación inversa de la flecha devuelve el pie de Elvira con menos de una millonésima de metro de diferencia. El ángulo coincide con el rumbo pedido, que puede diferir de la dirección óptica durante el cambio de hombro. En las 41.796 lecturas la diferencia máxima al mostrar las coordenadas ETRS89 / UTM 30N es inferior a 5 mm por componente, el redondeo del indicador a centímetros. Estas magnitudes miden consistencia entre cálculos del juego.

## Repetición

La prueba requiere Node con `registerHooks`, la dependencia Three.js del prototipo, Python, NumPy, SciPy y Shapely. Desde esta carpeta se puede ejecutar la serie en una ruta temporal.

```sh
LABORATORIO=$(mktemp -d)
python ejecutar.py "$LABORATORIO" --comparar
```

La serie actual produce `Ajustado/Control.json`. La opción de comparación añade `Anterior/Control.json` e `Inclinacion.json`. El montaje de la variante previa solo modifica el código cargado por el proceso de prueba. En cada carpeta quedan las trazas de los pies, de la lente, de los pasos de simulación y de los mandos. Las huellas identifican los módulos y las mallas que se midieron. Una revisión posterior del motor puede cambiar los resultados.
