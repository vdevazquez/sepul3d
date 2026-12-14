# El número 1 del cruce de Alfonso VI

[Comparar los dos portales](Comparar.html) · [Abrir la vista a pie C95](../../Capturas/Piloto_C95.png) · [Mirar el hastial en C99](../../Capturas/Piloto_C99.png) · [Volver al censo](../LEEME.md)

En este cruce una misma finca comprende las partes 0554, 0555 y 0556. La dirección cartográfica queda **a 14,99 m del centro de la placa observada**. El portal de madera y el cierre de hierro están en F0556-00-006. Cada uno requirió una corrección distinta. La tienda, el uso de los cierres, la forma exacta del dintel y la transición entre aceras quedan por confirmar en campo.

## Portal de madera, a la izquierda desde la calle

La primera rasante ocultaba de forma desigual la puerta. El cambio en altura a diez centímetros del frente a lo largo de la madera era de unos 88 cm. En la nueva [malla local](Pie0556.json) se reduce a unos 46 mm. El cierre se mantiene desde Z local 75,48 m y penetra entre 18 y 23 cm por debajo de la superficie. Esto asegura el contacto gráfico en todo el vano. La cota exacta del umbral no se conoce.

En el [análisis](Control.json) distinguimos estas tres clases de apoyo.

* La calle baja se ajustó con 32 retornos de suelo de septiembre de 2025. En doce puntos del vuelo anterior, compensados por la diferencia local entre vuelos, la mediana del residuo firmado es −1 mm y la mayor divergencia absoluta ronda 84 mm.
* La [comparación de vuelos](Nivel.json) usa pares próximos fuera de las edificaciones. La corrección vertical local de 2025 menos 2018 es −64,3 mm para la pasada del 15 de agosto de 2018, con 259 muestras en 107 celdas. Para la del 13 de septiembre de 2018 es −116,6 mm con 138 muestras en 65 celdas. Se aplicó a la comparación histórica de este cruce solamente.
* Los cuatro apoyos altos de clase 2 y uno de clase 3 del año 2025 se conservan con diferencia inferior a 0,01 mm frente al cálculo original. Desde la franja alta hasta la calle baja faltan ecos de suelo contemporáneos junto a la puerta. En tres testigos antiguos de esta zona, la mayor diferencia absoluta pasa de 787 a 116 mm. Persisten la posibilidad de obras y la incertidumbre de la clasificación.

La malla sustituye 16 celdas del ensayo de paso de 0,5 m, de X 9 a 11 y de Y 80,5 a 82,5, 4 m² en total. Comparte 25 vértices con la cuadrícula. Se mantienen los 16 perimetrales, se ajustan nueve interiores entre −0,990 y −0,182 m y se añaden diez interiores. Hay 52 caras sin bordes abiertos dentro del recorte.

**La pendiente exterior extrema de 57,71° sigue sin medir.** Corresponde a la transición interpolada a poniente entre los niveles observados, en la banda sin retorno reciente. Unos 0,65 m² exteriores superan 45°. El máximo de toda la pieza, contando las partes ocultas por el edificio, alcanza 63,35°. No se infieren peldaños, bordillos ni rebajes de accesibilidad. En campo hay que medir las dos cotas y el quiebro de la rasante.

## Reja derecha

La rasante al pie de la reja tenía continuidad y permanece intacta. La [prueba de huella](Reja.json) toma 101 019 muestras. El terreno queda entre 75,513 y 75,538 m de Z local. El nuevo cierre de hierro arranca a 75,560 m, con holgura visible entre 25 y 51 mm y saliente máximo de 173 mm. Continúa bloqueado por el contorno de fachada. La forma del pie, la sección y su tonalidad son provisionales. [Cambio de la malla](Cambio_reja.json) delimita los triángulos de metal y piedra ajustados, además de la nueva placa del otro portal. El [control H05](Control/Alfonso_H05.blend) se conserva para poder reproducir la comparación.

## Placa de calle y fotografía de control

La observación exterior de la Dirección General del Catastro del 14 de abril de 2015 permite distinguir una pequeña pieza sobre la puerta izquierda. La vista publicada en 2024 en [El Pregonero de Sepúlveda, n.º 9486](https://elpregonerodesepulveda.es/index.php/92-noticias/9486-victor-barrio-regresa-a-sepulveda) permite leer el uno. **Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda**. Las dos vistas se utilizaron por sus hechos observables, sin redistribuir imágenes ni proyectarlas sobre el modelo.

El punto de dirección INSPIRE AD está en (23,7035, 74,4710), más cerca de F0554-00-004, de la misma finca. La placa de ensayo se centra en (10,2348, 81,0412, 78,0690). El [control de posición](../Control.json) comprueba sus vértices en el GLB. El dibujo, ancho de 144 mm, alto de 148 mm y Z son aproximaciones para comparación visual. La cámara C95 queda a más de 52 cm de la envolvente provisional de la peana contigua aun ampliando su radio 15 cm. La obra artística queda fuera de esta restitución.

## El retorno del alzado

En [C99](../../Capturas/Piloto_C99.png) se ve la parte alta del inmueble por encima de la cubierta vecina 0554. Los nuevos paños corresponden a F0556-00-005 y a la banda alta de F0556-00-004. En el [modelo compuesto](../../Alfonso_ensayo.blend) se ensayan seis huecos más. Las [evidencias de fachada](../../../Referencias/Alfonso/Indice.csv) y la [comparación de cámara](../../../Referencias/Alfonso/Contraste.json) identifican las dudas de lectura.

El [control de unión](../../../Referencias/Alfonso/Integracion.json) conserva las 39 808 caras, coordenadas, normales, color y UV del [portal con reja revisada](Control/Alfonso_H06.glb). Se añaden 2 772 triángulos al mismo lote. Los vuelos dejan al menos 2,90 m sobre la rejilla, y el balcón más próximo queda a unos 11,6 cm del límite de 0554. Se mantienen los contornos de paso. Estos valores se refieren a las mallas. En calle quedan por comprobar las alturas, la separación entre fincas y la geometría del alero.

## Ensayo de movimiento y límites

[Marcha en la superficie activa](Marcha_Pie0556.json) ejecuta acercamientos y pasos transversales a 60 Hz con los radios y velocidades del módulo de movimiento. Se completaron las 800 trayectorias del conjunto activo sin solapes. El recorrido de control de 4 734 avances entre la Barbacana y el Museo permaneció idéntico. La posición más próxima de Elvira dista unos 7,65 m del recorte y la de la cámara, 7,56 m, por lo que se ensayó también el entorno inmediato. Los 3 216 controles de unión y 39 601 comprobaciones interiores permiten detectar una inversión o un desfase de los triángulos.

La [alternativa estrecha](Estrecha.json) comprimía el cambio en apenas 12,5 cm hasta una pendiente cercana a 82°. Fallaron 144 de las 200 trayectorias transversales y 16 de 200 frontales del grupo afectado. [Registro de la alternativa descartada](Marcha_Estrecha.json). El resultado sirve para elegir la interpolación entre dos superficies. No permite certificar la circulación peatonal real.

La [parte vecina 0554](Corral554.json) muestra indicios suficientes para conservar la cubierta. Los 182 retornos de edificio de la comprobación de 2025 dan P95 vertical de unos 43 mm. En los 61 de 2018 se observa un P95 cercano a 227 mm. La evidencia de la fachada de esa parte aún no justifica abrir un vano ni inferir el tipo de cierre.

## Repetición

Desde Arte/Geometria, Python con NumPy, SciPy, Shapely, laspy y lazrs, Blender 4.3.2 y Node con soporte para registerHooks. Defina LIDAR_2018 y LIDAR_2025 como indica [el estudio de la cubierta 0571](../../Techos/Fernan12/LEEME.md). Las capturas de suelo utilizan la puerta de control para mantener fija la geometría entre ambas pasadas.

```sh
python3 Portales/Corral/estudio.py
python3 Portales/Corral/cubierta.py
python3 Portales/Corral/reja.py
blender -b --factory-startup -t 1 --python-exit-code 4 -P Portales/Corral/Control/Alfonso_H05.py -P Portales/Corral/Control/Alfonso_H06.py
blender -b --factory-startup -t 1 --python-exit-code 4 -P modelo_alfonso.py
python3 ../Referencias/Alfonso/union.py
python3 Portales/Corral/contraste_reja.py Portales/Corral/Control/Alfonso_H05.glb Portales/Corral/Control/Alfonso_H06.glb > Portales/Corral/Cambio_reja.json
blender -b --factory-startup -t 1 --python-exit-code 4 -P Portales/Corral/vistas.py
blender -b --factory-startup -t 1 --python-exit-code 4 -P Portales/Corral/observar.py
node Portales/Corral/marcha.mjs
node Portales/Corral/marcha.mjs --estrecha
python3 Portales/Revision/cotejos.py
python3 Portales/Revision/comprobar_lectores.py
```

Los programas de H05 y H06 exportan a un directorio temporal y comprueban que el GLB es idéntico byte a byte a su control. La sustitución del alzado se hace al ejecutar modelo_alfonso.py. El comparador conserva ambas escenas de la reja con el hastial aún sin añadir.

Datos transformados de la Dirección General del Catastro, municipio 40227, sin carácter oficial. Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Cotas locales con origen E 437250, N 4572050, H 900 m en ETRS89 UTM 30N.
