# Luz, piedra y cristales

La luz del juego representa un día de otoño. Las fotografías del comparador conservan su propio cielo y exposición. Se ajusta la geometría con la imagen abierta al lado. El comparador permite variar la hora solar del modelo y deslizar la división sin mover la cámara.

## Qué se calcula

- [Oclusión por vértice](ocluir.py). En Blender se lanzan 24 rayos sobre el hemisferio exterior de cada vértice del modelo de fachada, hasta 85 cm. Se usa distribución de coseno, giro áureo y un pequeño retranqueo para evitar que una cara se dé sombra a sí misma. La oclusión incluye las piezas de ese edificio. En la escena se añade un mapa de contacto en planta cerca de edificios, pilas del arco y elementos de calle. La cubierta del casco queda fuera del cálculo por vértice. [Inventario](medidas.json) de 44 archivos, 216 grupos y 2.007.311 vértices.
- [Piedra de los torreones](../../PrototipoWeb/caliza.js). Un procedimiento determinista genera mampuestos irregulares, lecho de cal y grano superficial. El color lineal se multiplica por el de los vértices. Altura de relieve de 5,4 cm en una muestra de 3 m repetida con UV métricas. Se conserva el desarrollo de los tambores y su costura trasera. La luz reacciona al relieve, mientras que la silueta y la colisión dependen del modelado. Los [dos mapas](Caliza/Caliza.json) son comunes a Blender y a los recursos de Unreal. En la prueba web se calculan al abrir el archivo.
- [Paramentos](../../PrototipoWeb/paramentos.js). La cota del zócalo se lee en una textura de 611 × 611 a partir de las alturas de la escena. La interpolación bilineal de color se emplea solo para una variación de humedad. Los contactos físicos usan las caras del terreno y la malla de bordes. Los granos, vetas, juntas y brillo húmedo son interpretaciones del acabado.
- [Reflexión](reflejos.py). Se recorren grupos conectados de cristal y se descartan bordes demasiado estrechos y orientaciones bloqueadas de inmediato. Se comparten puntos de observación a menos de 1,88 m entre vidrios de orientación semejante. Cada punto guarda la claridad de la superficie interceptada y una profundidad comprimida. El shader vuelve a consultar la tabla según la posición de la cámara y ajusta la dirección por paralaje. Las consultas se limitan a 102 m y a la geometría fija. La escena no captura ninguna imagen de referencia para producir los reflejos.
- [Atmósfera](../../PrototipoWeb/paisaje.js). La dirección solar usa latitud 41,297° y declinación −9,5° con cambios cada quince segundos de reloj solar. El suelo y las ventanas responden a la claridad del horizonte. La bruma varía con la altura media de cada visual. El cielo, la humedad y el velo de nubes son parámetros artísticos. La hora del juego es solar aproximada, sin corrección a horario civil.
- [Sombras](../../PrototipoWeb/sombras.js). Se conservan el color y la profundidad del pase de objetos estáticos mientras se mantienen la proyección solar y la selección de objetos. Figuras, cuerda, follaje y sombras de contacto se vuelven a dibujar. El [control de visibilidad](../../Pruebas/visibilidad.py) compara el búfer RGBA completo inmediatamente antes y después de activar el filtrado.

## Límites de los vidrios

El [control](control_vidrios.json) contiene las huellas SHA-256 de los recursos usados. Se lanzaron 611.520 rayos en 490 puntos sobre una estructura de 1.817.456 triángulos. Los 468.723 encuentros guardan luminancia y distancia. Los rayos que salen sin encuentro reciben el cielo del juego. La resolución angular es de 48 × 26 por punto. Cerca de una esquina puede saltar el contorno reflejado. Los personajes, los coches, los objetos móviles y el interior de los comercios quedan fuera de esa tabla. El método tampoco reproduce sombras de paso ni la transmisión real del cristal. La reflexión corresponde a la prueba Three.js.

Los archivos de referencia de esta parte contienen modelos y materiales de estudio propios. El trazado y datos territoriales requieren conservar los [créditos](../../Docs/Fuentes.md), incluida la atribución de la Dirección General del Catastro, IGN, LiDAR PNOA, Junta de Castilla y León / ITACyL y © OpenStreetMap contributors.

## Repetir el proceso

Con los activos y las dependencias de desarrollo instalados, desde la raíz de la copia de trabajo, ejecutar en este orden.

```bash
node PrototipoWeb/catalogo.mjs
node Herramientas/mamposteria.mjs
blender -b --factory-startup --python-exit-code 1 --python Arte/Luz/ocluir.py
blender -b --factory-startup --python-exit-code 1 --python Arte/Luz/reflejos.py
python Herramientas/vistas.py
node PrototipoWeb/build.mjs
```

El primer cálculo aprovecha los grupos cuyo GLB conserve la huella y número de rayos. El segundo considera el conjunto completo de fachadas. Repetirlo tras cambiar el suelo o la malla de un edificio, aunque se hayan conservado los vidrios de ese propio edificio. El empaquetador convierte la tabla al mismo formato de compresión que usan los GLB. La copia de desarrollo conserva los datos de partida. Para aislar los reflejos en el navegador se puede añadir `?sinReflejos=1` a la dirección, y para aislar la caché solar `?sinMemoriaSol=1`.
