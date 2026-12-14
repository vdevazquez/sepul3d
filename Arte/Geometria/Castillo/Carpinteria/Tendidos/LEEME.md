# Dos tendidos de la plaza · Prueba opcional

[Comparación en C100](../Comparar.html?vista=C100) · [Encuentro en C72](../Comparar.html?vista=C72) · [Blender](Tendido.blend) · [GLB](Tendido.glb) · [Volver a la portada](../LEEME.md)

**Mantener fuera del modelo activo.** Las fotografías permiten reconocer líneas oscuras a ambos lados de la casa del Regidor. El modelo interpreta dos vanos, uno hacia la esquina de la Plaza del Trigo y otro hacia Barbacana. Las alturas, los apoyos, el número de cables físicos, su tipo y sus diámetros requieren comprobación sobre el terreno.

La variante contiene el castillo completo con la carpintería revisada. En el comparador, A utiliza las capturas del piloto de la plaza con la fábrica anterior y B sustituye en memoria las piezas de madera, sillería y metal. Se mantienen los otros edificios, la hora, la resolución y las ocho muestras del render. La [procedencia de estas imágenes](Origen.json) fija el montaje del ensayo visual de la fábrica, anterior a la actualización de España 18 y a la incorporación de la puerta. Las imágenes de comparación conservan esas firmas. El archivo principal de Blender queda intacto.

Para repetir la prueba con un montaje más reciente, [calle.py](calle.py) sustituye en memoria las tres piezas en ambos pases. Primero carga Fábrica en A y después el ensayo con tendidos en B. Regenera las dos imágenes con las mismas cámaras y registra la firma del nuevo montaje en [Calle.json](Calle.json). [Origen.json](Origen.json) sigue identificando la primera serie. Las capturas del piloto jugable pueden cambiar de forma independiente.

## Comprobación óptica

[Lecturas por fecha](Tendidos.json) · [Coordenadas del ensayo](Tendido.json) · [Contraste del modelo](Malla.json) · [Lectura de los renders](Lectura.json)

Se anotaron puntos en tres fotografías, a una anchura común de 960 px. Con las [ópticas calculadas para la plaza](../../Mirada/Proyeccion.json) se estiman alturas extremas y flecha aparente por mínimos cuadrados robustos. Se prueban las tres fotos por separado, un ajuste conjunto, un ajuste sin 2016 y un ensayo de sensibilidad desplazando la punta alejada según el error aparente de cada farol. Los faroles ya existen en Esquina25 y Norte. Ninguna de sus posiciones se ha retocado.

El ajuste preliminar de la esquina de Barbacana parte de U 9,928 y V 0,157 m sobre el frente del Regidor. En el ensayo geométrico se ha llevado al canto de la moldura. La variante final toma U 9,986 y V 0,194 m. Las cifras siguientes se calculan sobre la poligonal exportada y descartan puntos que caen fuera de los límites visibles del vano.

| Lectura | Trigo | Barbacana |
|---|---:|---:|
| Longitud de la curva poligonal | 5,64 m | 4,09 m |
| Flecha propuesta | 0,452 m | 0,508 m |
| Radio estimado | 13,5 mm | 19 mm |
| Altura libre mínima sobre el terreno | 6,36 m | 6,28 m |
| Error vertical mediano de 2016 | 4,83 px | 1,15 px |
| Error vertical mediano de 2018 | 3,35 px | 2,21 px |
| Error vertical mediano de 2025 | 3,01 px | 2,59 px |

El farol de Trigo aparece desplazado horizontalmente entre 21,5 y 26,7 px respecto de las referencias. El de Barbacana alcanza 10,2 px de desviación vertical. Esos errores impiden fijar las alturas con precisión. La curva se aproxima con 18 segmentos parabólicos y una sección hexagonal. La variante omite herrajes, derivaciones y detalles carentes de una lectura clara.

En la imagen C100 de 936 × 526, los diámetros aparentes son de 0,45 a 0,50 px y de 0,71 a 0,74 px. Conviene usar las ampliaciones del comparador. La diferencia de luma entre las dos imágenes supera 8 unidades en el 77,6 % de las columnas examinadas hacia el Trigo y en el 73,5 % hacia Barbacana. El mismo control a 5 px de los ejes registra 0 y 0,74 %. La prueba verifica que el dibujo de las líneas deja una señal en esas zonas del render. La toma C72 solo recoge el vano de Barbacana. Allí el diámetro aparente sube a 1,70–1,77 px. La pérdida de luma supera el mismo umbral en el 85,9 % de 156 columnas, frente al 1,9 % del testigo.

En esa perspectiva el cable pasa visualmente por detrás del farol. La [comprobación de las dos cabezas](Faroles.json) contrasta las piezas de cristal y metal en el entorno inmediato del centro de la luz con muestras de la línea a intervalos máximos de 1 mm. Tras descontar el radio y 1 mm de muestreo, la separación respecto a la caja de la cabeza es de al menos 48,5 cm en Trigo y 36,6 cm en Barbacana. Las distancias corresponden al ensayo espacial y dependen de la ubicación provisional de ambos objetos.

## Encuentros con las tres fachadas

[Intersecciones de superficies](Encuentros.json) · [Prueba del eje](validar.py) · [Prueba de las caras del GLB](encuentros.py)

La primera propuesta del vano de Barbacana penetraba en la moldura. Su eje cortaba la piedra entre U 9,857 y 9,998 m. En la variante corregida la salida de la línea queda a unos 13 mm del nudo. La unión de cada tramo aéreo se comprueba por dos vías.

1. Se intersectan las líneas centrales con los GLB del castillo, Esquina25 y Norte. No hay impactos en mitad del vano. En cada trayectoria se toman 361 posiciones y se comprueba la distancia vertical entre su borde inferior y la rejilla triangular de medio metro.
2. Se extraen del GLB los 500 triángulos añadidos y se eliminan del control los 28 de la varilla anterior. Se cruzan las aristas con las caras en los dos sentidos, salvo planos paralelos. Los contactos de los vanos se concentran a 36,4 mm o menos de sus extremos. Las dos uniones locales también tienen contacto geométrico. El remate corto de cornisa apoya sobre la piedra unos 20,5 cm a lo largo de la cara y entra hasta 17 mm desde el labio según sus vértices. Este apoyo sigue siendo aproximado.

El resultado contiene 65.148 triángulos y diez primitivas. Respecto a la portada sin tendidos permanecen idénticos 64.648 triángulos. La pieza de metal aumenta en 472. La comprobación geométrica acota el contacto del dibujo con el modelo, sin acreditar la geometría física de sus fijaciones.

## Contraste con LiDAR

[Informe sobre los LAZ originales](Nube.json) · [Procedencia de las dos celdas](../../../Techos/Fernan12/LEEME.md)

Se consultaron 111 puntos de 2025 y 37 de la segunda cobertura dentro de la ventana local E 46 a 54, N −27 a −6 y Z 83 a 88 m. Se omitieron 45 cm de cada extremo y se buscaron retornos a ±20 y ±40 cm de la traza, en transversal y en altura. En ninguna de las dos coberturas aparecen retornos dentro de esos límites. Tampoco hay ecos a menos de 35 cm de los centros de los dos faroles. El ancho de los objetos y los huecos de muestreo impiden distinguir ausencia física y ausencia de retorno.

## Reproducción

Partir de la [portada](../LEEME.md). Desde Arte/Geometria y en una copia completa, configurar LIDAR_2018 y LIDAR_2025 con las rutas de los originales descritos en el enlace anterior. LIDAR_2018 es el nombre de la variable de la segunda cobertura SE-17. La lectura directa verifica sus firmas. Requiere laspy y lazrs, además de las dependencias de la portada.

~~~sh
C=Castillo/Carpinteria
T="$C/Tendidos"
blender -b --factory-startup -t 1 --python-exit-code 4 -P "$T/modelo.py"
python3 -B "$T/tendidos.py"
python3 -B "$T/validar.py"
python3 -B "$T/encuentros.py"
python3 -B "$T/faroles.py"
python3 -B "$T/nube.py"
blender -b Estudio_Sepulveda.blend -t 1 --python-exit-code 4 -P "$T/calle.py" -- C100 C72
python3 -B "$T/lectura.py"
python3 -B "$C/comparar.py"
python3 -B "$C/prueba_lector.py"
python3 -B "$C/vigencia.py"
~~~

Se consultaron las fotografías de [Benjamín Núñez González, 02/07/2016](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonzalez,_Sep%C3%BAlveda,_2016_02.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), [Jose Luis Cernadas Iglesias, 01/04/2018](https://commons.wikimedia.org/wiki/File:5810-Sepulveda_%28Segovia%29.jpg), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), y [Jl FilpoC, 18/02/2025](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Solo se distribuye la [miniatura de 2025](../../../../Referencias/Fotografias/castillo.jpg), sin retoque. Las capturas interpretativas de estos encuadres se ofrecen bajo CC BY-SA 4.0. No se proyectaron las fotografías sobre el modelo.

Datos transformados de la Dirección General del Catastro, municipio 40227, sin carácter oficial. Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.
