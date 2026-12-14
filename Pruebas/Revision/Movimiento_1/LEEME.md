# Plaza del Trigo · Qué se entregó al revisor

El dictamen [Valoración y prioridades](Valoracion.md) se cerró antes de comunicar las versiones. La consigna pedía siete notas separadas, indicios con tiempo de juego y una prueba para cada defecto principal. El revisor recibió el mismo [guion de teclas](Teclas.json), [datos A](A.csv), [datos B](B.csv), una muestra orientativa de [giros de pelvis](Pelvis_CMU.json) y el vídeo comparado. No recibió el historial de cambios. Las notas son el juicio de un único revisor.

El fotograma cero de cada CSV termina a 1/30 s después de los dos primeros pasos físicos. Para localizar un gesto con el reloj de un reproductor hay un posible desfase de un fotograma respecto al tiempo de simulación del CSV.

| Rótulo | Paquete probado | SHA-256 del archivo Jugar.html extraído |
|---|---|---|
| A | Sepulveda_Plano_10.zip | `669f150c90f64c09823d915f56c8e366d2b6cc3897e7e9cf0f8f1112e809f662` |
| B | Sepulveda_Movimiento.zip | `16713120e962fe94db19b04b2f553dec9a49b01d7e95b0c62330351b9af4558d` |

El [registro del vídeo](../../Movimiento/Mandos/Video.json) incluye navegador, fases, resolución y hashes. Se presentó la toma `Sepulveda_WASD.mp4` de 412 imágenes a 30 por segundo, firma `8a47e96e8155515c251705bf67987cf4fdaa9322f9bbae6baf488946d75a42bf`. El [recorte de la rodilla](Fotogramas.jpg) conserva el detalle donde se ve la caída anómala. Los dos paquetes del ensayo son antecedentes de la versión jugable actual.

## Cambios que se volvieron a ensayar

- [Entrada de teclado](../../Movimiento/LEEME.md). Registrar arranque y media vuelta desde quieta, en marcha y en carrera. Medir por separado la rotación del cuerpo, el rumbo aceptado por la colisión y la posición de cada bota.
- [Sombra en la Barbacana](../../Movimiento/Mandos/Sombras.json). Se contrastan las imágenes de una postura detenida en doce instantes, antes y después de corregir el orden de dibujo. En este control solo se comprueba la visibilidad de la sombra. El movimiento de la suela requiere otra prueba.
- [Pared y ratón](../../Mision/Decision/roces.js). Se mantiene la misma entrada inicial y se varía el último arrastre. El personaje debe poder salir de la esquina sin atravesar la fachada ni caminar indefinidamente en sentido contrario a la orden.
