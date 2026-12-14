# Vegetación del cierre de la Subida

**14 de diciembre de 2026.** La versión activa en el prototipo es [Curva](Curva/ramaje.js) con sus [datos](Curva/Ramaje.json). Los otros dos ensayos se conservan para reproducir la comparación. Son ramas y hojas de interpretación apoyadas en la nube. Las cinco agrupaciones que organizan el dibujo no son un inventario de árboles. Desconocemos la especie, la posición de los troncos y la poda de este año.

[BLEND autónomo](Curva/Ramaje.blend) · [GLB de intercambio para Unreal](Curva/Ramaje_UE.glb) · [Control de geometría](Curva/Geometria.json) · [Control de activación](Curva/Activacion.json) · [Prueba de marcha](Curva/Marcha.json)

| Posición en la prueba | Con el dosel del jardín | Referencia visual de control sin ese dosel |
|---|---|---|
| Subida a 36 m | [Primer giro](Curva/Capturas/PI18_clara.png) | [Ver torre y ábside](Curva/Capturas/PI18_sin.png) |
| Subida a 44 m | [Aparece el templo](Curva/Capturas/PI22_clara.png) | [Control](Curva/Capturas/PI22_sin.png) |
| Subida a 52 m | [Pared a la izquierda](Curva/Capturas/PI26_clara.png) | [Control](Curva/Capturas/PI26_sin.png) |
| Bajada a 74 m | [Testero en primer plano](Curva/Capturas/PV37_clara.png) | [Control](Curva/Capturas/PV37_sin.png) |
| Bajada a 64 m | [Vista al hombro](Curva/Capturas/HV32_clara.png) | [Control](Curva/Capturas/HV32_sin.png) |

![El Salvador tras la curva, captura de la versión de contraste en Three.js](Curva/Capturas/PI22_clara.png)

## Qué se pudo situar

El [barrido de la pasada 7531](Lectura.json) recoge 367 retornos de clases 4 y 5, de ellos 296 primeros. El sector se mide entre 2,40 y 24,85 m del lindero y entre 2,40 m hacia dentro y 1,60 m hacia fuera. Se mantuvieron 310 ecos tras filtrar los aislados, los situados demasiado cerca de edificios y los que se confunden con el terreno o la coronación. En cada celda de 60 cm se eligió el retorno más cercano al centro medio de las muestras. Los 236 apoyos conservados están a menos de 41,03 cm del 95 % de los puntos filtrados. Se acota la parte superior de cada grupo de hojas al eco más alto de su celda. La prueba deja libre la banda mineral al oeste de X −35,25.

En las ortofotos de julio de 2023 y de la cobertura expedita de 2025, el componente verde supera al rojo en el 82,09 % y el 75,68 % de las posiciones de los 296 primeros ecos. En los 269 puntos de control del pavimento se observan 7,81 % y 11,90 %. El [contraste histórico](Persistencia.json) también advierte del sesgo de color. En la capa de 2014 el índice es positivo en el 98,88 % del control de calle. Se descarta ese año como prueba independiente de verdor. Un desplazamiento de medio metro en las ortofotos recientes mueve la proporción de verdes en el sector del jardín hasta un mínimo de 65,20 % en 2025. La fachada de Subida 3, observada en una fotografía de 13/04/2015, muestra junto al encuentro una mata redonda y tupida. La [galería municipal](https://www.sepulveda.es/galeria-de-imagenes?com_liferay_document_library_web_portlet_IGDisplayPortlet_INSTANCE_6PCr_paramFolderId=1929876), «Sepulveda 020», muestra ramaje alto desnudo. La combinación es compatible con un estrato bajo persistente y otro más alto estacional. El color y las imágenes disponibles no permiten identificación botánica.

## Ensayos y límites visuales

El [primer ensayo](Prueba_Three.json) dibujaba grupos de hojas sin soporte estructural visible. La [segunda propuesta](Version/Geometria.json) enlazaba los puntos con 246 segmentos, pero se encontraron 13 vértices de hojas dentro de la tapia en el nivel de detalle próximo. El estudio [Curva](Curva/Soportes.json) sustituyó las conexiones rígidas por 400 segmentos y ajustó 49 límites inferiores. La comprobación de los tres niveles de detalle no detectó vértices dentro de la tapia o de las huellas. El vértice exterior de hoja más bajo quedó a 2,154 m sobre la rasante. La madera arranca dentro del jardín y queda ligeramente enterrada.

Se estimó la dirección de observación mediante 186 pares de retornos del mismo pulso separados verticalmente al menos 1,35 m. La mediana del avance por metro de ascenso es de −8,77 cm al este y +25,73 cm al norte. Sobre los triángulos originales del motor se lanzó el haz en esa dirección. Se utilizó el texel más próximo de la máscara de hoja, con umbral 0,34. La comparación de 432 rayos clasifica 296 con vegetación en primer término. Se obtuvo una porosidad aparente del 31,48 % en la lectura, del 36,34 % en la segunda propuesta y del 35,19 % en Curva a distancia corta. El 87,04 % de los rayos coincide en esta última prueba. Se contrasta con la misma nube utilizada para la forma. Faltan el diámetro y la energía del haz real y se acepta que algunas respuestas de clase 4 correspondan al borde de la tapia. No se ha cerrado la copa para forzar el porcentaje.

La [proyección angular](Perspectiva.json) comprueba por qué el templo se oculta antes del codo. A 36 m, 47 primeros ecos se proyectan en una ventana de inspección del ábside y 19 en otra de la torre. A 44 y 52 m no cae ninguno en esas dos ventanas. No se han eliminado ramas para hacer visible el monumento antes de tiempo.

### Sombras y coste

[Comparación de píxeles y sondas](Medicion.json) en [15 capturas](Curva/Prueba_Three.json), cinco posiciones con tres configuraciones cada una. El modo «sin» mantiene las demás copas. En «clara» la madera y 555 de 1.652 ramillas cercanas proyectan sombra. En «plena» la proyectan todas. Las poses se comprobaron mediante marcha nativa con error máximo inferior a 0,000001 m o rad. Las sondas de brillo cubren el centro de los paños orientados hacia la cámara y pueden incluir oclusiones.

- A 52 m el contraste mediano de la coronación sube de 28,10 a 37,17 al aplicar el modo «clara» frente a «plena» en escala de 0 a 255. En la ventana de calzada de esa vista, el 26,99 % de los píxeles recupera más de ocho niveles de brillo. En la ventana del testero mineral en descenso no se detectó variación por encima del umbral. En el primer giro la principal diferencia es la silueta de copa. La sombra apenas modifica la piedra.
- Se añadieron tres llamadas de dibujo y 18.752 triángulos cercanos por vista en las cinco ternas. A 26 y 53 m del centro de grupo el coste de la malla pasa a 12.200 y 9.528 triángulos. Los tiempos de lectura de 5,55 a 34,13 segundos incluyen el dibujo, la sincronización de WebGL y la generación del PNG, en Chromium con SwiftShader bajo carga compartida. No son una medición de fotogramas por segundo en una tarjeta gráfica.
- La [prueba de activación nativa](Curva/Activacion.json) conserva las doce copas de 2023 en su grupo. La capa de 2025 se habilita y deshabilita con ellas en las cuatro combinaciones de vegetación y vehículos. La geometría de la vegetación de 2025 es visual y no crea colisión en el controlador.
- [Ocho recorridos completos](Curva/Marcha.json), 35.696 instantes a 60 Hz en ascenso y descenso. Se trataron como opacas todas las caras, incluso las zonas transparentes de hoja. La cámara siempre queda a al menos 73,30 cm de la geometría en la peor de las tres mallas ensayadas a cualquier distancia. El límite inferior de separación del cilindro del personaje es de 43,39 cm. Se midieron 21 puntos por eje vertical y se restaron el radio de 27,5 cm y medio intervalo vertical. Esta prueba cubre las marchas guiadas.

## Blender y Unreal

La [verificación de Blender 4.3.2](Curva/Intercambio.json) confirmó 18.752 triángulos en tres mallas, con desviación máxima de 0,00381 mm respecto de las posiciones del motor. Se conserva incrustada la máscara procedimental de 256 × 256 y el resultado de la prueba de alfa coincidió píxel a píxel. El GLB [para la prueba de Unreal](Curva/Ramaje_UE.json) lleva colores lineales por vértice y emplea una silueta de catorce nervios por ramilla con material de doble cara. Se comprobó la cobertura por ramilla del 47,380 % en esa geometría y del 47,383 % en la máscara original. Esa coincidencia de área no implica idéntica silueta. En la reimportación del GLB se contaron 51.792 triángulos y 142.336 vértices en tres primitivas. La posición de cada vértice se mantuvo. La prueba de importación digital no supone que se haya ejecutado un editor de Unreal.

## Fuentes y repetición

Se aplican los [créditos del cierre](../LEEME.md), los de [las ortofotos](../../../Planeamiento/Fuentes_publicas.md) y los del [motor](../../../../../Docs/Fuentes.md). Obra derivada de LiDAR-PNOA-cob3 2022–2025, PNOA histórico, PNOA MA julio de 2023 y PNOA expedita 2025. CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Producto derivado de Dirección General del Catastro sin carácter oficial. Eje de marcha © colaboradores de OpenStreetMap ODbL 1.0. Las ramas y la textura de ramilla proceden de los generadores del proyecto. No se usan retratos, imágenes municipales ni fotografías de fachadas como texturas.

Repetir desde esta carpeta en una copia. El archivo local de puntos se obtiene en el [estudio de Cierre](../LEEME.md). Las capas históricas son opcionales y sus nombres y consultas aparecen en Persistencia.json. El verificador de Chromium bloquea la carga exterior. Las pruebas históricas siguen utilizando el motor que esté instalado en la copia y pueden diferir si cambia el catálogo.

~~~sh
python -B estratos.py /tmp/subida.npy --guardar
python -B ramas.py --guardar
python -B curva.py --guardar
python -B porosidad.py /tmp/subida.npy Version --guardar
python -B porosidad.py /tmp/subida.npy Curva --guardar
python -B persistencia.py /tmp/subida.npy /ruta/capas --guardar
node Curva/activacion.mjs
python -B marcha_distancia.py --guardar
node geometria.mjs Curva > /tmp/ramaje.json
blender -b --factory-startup --python-exit-code 1 --python Curva/intercambio.py -- /tmp/ramaje.json
blender -b --factory-startup --python-exit-code 1 --python Curva/control.py -- /tmp/ramaje.json
python -B prueba_web.py
python -B Version/prueba_web.py
COPAS=Curva python -B Version/prueba_web.py --vistas PI18 PI22 PI26 PV37 HV32
python -B medicion.py --guardar
python -B perspectiva.py /tmp/subida.npy --guardar
~~~
