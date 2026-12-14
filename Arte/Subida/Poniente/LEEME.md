# El Salvador · cierre de poniente

**Versión H06 del exterior de los inmuebles 0394, 0395 y 0396**. La revisión se limita al área del vano de la galería en el frente F0396-00-000. Se conserva la planta anterior para la colisión, el pilar sigue protegido por dos prismas y la galería permanece cerrada. La escalera de levante se carga por separado.

[Salvador_H06.blend](Salvador_H06.blend) contiene la selección de entrega. [Salvador_H06.glb](Salvador_H06.glb) se acompaña de [su ficha de integración](Salvador_H06.json) y de [la comprobación de reimportación](Entrega_H06.json). Sustituye al lote visual Salvador de Referencias, nunca se superponen ambos. Para volver a la situación inicial basta recuperar el enlace a ese recurso. El original se mantiene sin modificar.

| Vista oblicua de la edición H06 | Vista frontal de la edición H06 |
|---|---|
| ![El vano en dirección oblicua](Poniente_17_H06_detalle.png) | ![La reja occidental de frente](Poniente_19_H06_detalle.png) |

Las dos vistas muestran únicamente el edificio. Mantienen los centros y la orientación de las dos fotografías de 2012 y amplían el encuadre con el objetivo virtual. No incluyen terreno, ayudas de lectura ni distorsión radial. Las imágenes con los identificadores A, B y C corresponden a estudios anteriores que sí contienen ayudas.

## Por qué se mueve la fábrica junto a la reja

En la [lectura óptica inicial](PROPUESTA.md) se estiman la coronación, el reparto de señales verticales y la separación entre el plano de la reja y el exterior del arco. Las tomas frontal y oblicua permiten distinguir la línea de coronación por debajo del arranque del arco. La banda superior del vano queda libre. Esa conclusión es más estable que el número de barrotes, la cota exacta de apoyo o la identificación de anclajes.

Se ensayaron tres registros manteniendo la cámara. Las cifras siguientes corresponden a la solución común de las 14 calibraciones. La profundidad e se refiere al eje exterior de la maqueta de Catastro y aumenta hacia el oeste. Se indican las posiciones que presentan alguna de las once muestras de altura despejadas hacia la cámara en diagonal.

| Variante | e del metal | Tratamiento de la piedra | Verticales visibles en la diagonal | Residuo mediano horizontal sobre nueve señales |
|---|---:|---|---:|---:|
| A | −0,476 m | Primera prueba | 4 | 0,26 px |
| B | −0,233 m | Primera prueba | 8 | 7,72 px |
| C | −0,476 m | Remate y jambas ajustados | 10 | 0,26 px |

El residuo se calcula por proyección incluso si hay una oclusión. En la foto diagonal se identificaron nueve señales interiores. A oculta cinco de ellas. B desplaza las marcas con respecto al frente observado. C conserva la posición óptica del metal y deja a la vista las nueve señales, además de una décima cuya presencia no se acredita. En la frontal se ven las trece posiciones propuestas. Los valores en píxeles se expresan sobre ancho normalizado de 960 px. El número de máximos de intensidad solo aproxima el reparto de verticales.

Una observación independiente favorece el ajuste del muro. Tras excluir el vano, trece ecos de clase 6 de once pulsos de 2025 se agrupan en torno a e −0,249 m por medianas de pulso. Al retirar cada pulso por turno, la mediana queda entre −0,250 y −0,245 m. El plano exterior de remate de la solución óptica está en −0,242 m. Respecto a este plano, la mediana de la distancia absoluta de los trece ecos es de 4,42 cm. En la posición de referencia e 0 era de 24,78 cm. El área de muestreo y todos los estadísticos se registran en [Fachada_poniente.json](Fachada_poniente.json). Son retornos dispersos de fachada con posibles cambios locales de profundidad. No prueban el espesor de cada moldura.

## Qué se ha modelado

El registro C presenta el vano de medio punto de 1,765 m de luz, el arranque local a 113,542 m y la reja con travesaño superior horizontal a 113,437 m. La cota de apoyo provisional es 111,478 m, que equivale a 1011,478 m de altitud al sumar el origen. El plano del metal está a unos 23 cm del remate de la jamba en la calibración común. La mediana de altura de la línea superior en las 14 variantes es 1,965 m y la escogida mide 1,959 m. Las barras de 24 mm y el travesaño de 44 mm representan un espesor gráfico provisional.

[El estudio de conjunto](Poniente_conjunto.blend) conserva en colecciones separadas la primera fábrica y su ajuste. [La pareja de profundidad](Poniente_cierre.blend) permite revisar A y B con los mismos puntos de vista. Los archivos A y B en glTF son piezas de prueba de metal. El archivo C también incluye el paño. La selección H06 omite las tres bandas inferiores de extensión incierta, la losa de contraste, el terreno de estudio y la reja inicial. Las demás partes del templo se conservan. La profundidad posterior se mantiene en la posición anterior y el empalme de los extremos es provisional.

## Límites y comprobaciones

* La posición de la reja se apoya en fotos de 2012. Los vuelos de 2018 y 2025 carecen de retorno inequívoco en el propio hierro. Falta verificar su estado actual, el tipo de hoja, los anclajes, las holguras y el umbral. No se ha añadido un peldaño de poniente.
* En el muestreo bajo las trece posiciones verticales, el terreno regular anterior supera el pie elegido hasta en 21,7 mm y baja hasta 13,25 mm. No se ha alterado la rasante para ocultar esa incertidumbre.
* Las pruebas de intersección del paño de piedra en [Conjunto_poniente.json](Conjunto_poniente.json) dan 315 pares de triángulos en contacto con el resto de piedra, 20 con la teja y 297 con el terreno regular de referencia. Incluyen los encuentros propios de la unión. La malla del paño es cerrada. Las pruebas no certifican un único sólido estanco de todo el templo.
* La reimportación en Blender 4.3.2 comprueba las seis primitivas, los 95 706 vértices de glTF, 50 368 triángulos, canal de color y UV, con distancia máxima bidireccional nula respecto a los vértices del archivo de origen. Esta prueba mide la fidelidad de la transferencia digital.
* [Reproducción y dependencias](REPRODUCIR.md). [Ficheros y licencias de las imágenes de referencia](../Frentes/Bordes/Pavimento/OpticaPuertas/Fuentes.csv). [Fuentes del templo de partida](../../Referencias/LEEME.md).

Las mediciones, la adaptación de las observaciones de Rowanwindwhistler y la geometría derivada se facilitan bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Fotografías originales [17](https://commons.wikimedia.org/wiki/File:IglesiaDeElSalvador20120909191513SAM_1070.jpg) y [19](https://commons.wikimedia.org/wiki/File:IglesiaDeElSalvador20120909191614SAM_1073.jpg), Rowanwindwhistler, 09/09/2012, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). La modificación comprende calibración, lectura numérica y modelado. Los autores y las condiciones de la parte conservada figuran en las referencias enlazadas. Se mantienen por separado los derechos de los demás conjuntos de datos.

Obra derivada de LiDAR-PNOA-cob3 2022–2025 y LiDAR-PNOA-cob2 2017, CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Planta urbana derivada de INSPIRE Edificios, Dirección General del Catastro, 40227, sin carácter oficial.
