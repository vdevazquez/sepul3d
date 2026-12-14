# Cómo leer las revisiones

Los dictámenes los escribieron revisores independientes de la construcción de las muestras. Cada comparación se entregó con letras neutras. Los revisores de imagen recibieron la consigna, referencias y pruebas capturadas. Evaluaron lo que se podía ver o medir. No probaron el mando, no visitaron Sepúlveda y no consta una prueba de orientación con vecinos del pueblo.

- [Primera lectura](Critica.md) y [segunda lectura](Revision_2.md) documentan los problemas iniciales de solapamiento, orientación y cámara.
- [Tercera lectura](Revision_3.md) contrasta calle, entrega y movimiento. [Revisión del editor](Editor.md) trata por separado la preparación del proyecto de Unreal. Los dos documentos describen estados anteriores al quinto hito.
- [Cuarta lectura](Revision_4.md) recoge 74 imágenes de dos recorridos de ida y vuelta, 32 fotografías de referencia, el visor, cuatro registros de movimiento y dos vídeos de descarga. La carpeta A corresponde a [Final_2](Final_2/ruta.json), en la versión preparada para el quinto hito. B corresponde a [AK](AK/ruta.json). El vídeo A es la primera captura de La descarga y el B es El segundo saco. Las películas se compararon por separado de las carpetas de imágenes.

## Dónde mirar después de la cuarta lectura

| Hallazgo | Prueba que se puede abrir | Límite |
|---|---|---|
| El segundo transeúnte quedaba detrás de Elvira después de soltar el ramal | [Nuevas entradas y distancias](../Web/cruces.json) y [trayecto](Cruces/ruta.json) | La prueba antigua sigue disponible como comparación. Los contactos se estudian por separado. |
| El castillo sale de cuadro | [Nueva mirada lateral](Cruces/ruta_023.00.jpg) | Es un movimiento de cámara de la prueba. Quien juega controla hacia dónde mirar. |
| Siete interrupciones de audio en La descarga | [Método de toma continua](../Tomas/LEEME.md) | En El segundo saco el revisor no detectó interrupciones con el mismo criterio. Falta valoración auditiva con auriculares. |
| Ambos vídeos empiezan después del pacto | [Partidas y secuencias](../Mision/Llegada/LEEME.md) | La grabación de la elección antes de firmar sigue pendiente. |
| No se pueden contar los peldaños con fiabilidad | [Cuaderno de campo](../../Arte/Subida/Campo.pdf) | Se necesita comprobación en el lugar. |
| Faltaba el coste sin captura | [Tiempos del navegador](../../Docs/Rendimiento.md) | GPU física y Unreal sin medir. |

La nueva prueba de cruces se preparó **después** del dictamen. Se mantienen las notas originales. No se alcanzan los ocho puntos sobre diez en todas las categorías aplicables. No se ha aprobado ninguna fachada como verificada en todos sus detalles.

Los archivos pesados se distribuyen en los lotes de evidencias. Extrae el repositorio y ejecuta `python Herramientas/restaurar.py --todo` antes de consultar las imágenes locales. Los nombres de archivos A y B de los dictámenes corresponden a la entrega anónima, sin los nombres internos de producción.
