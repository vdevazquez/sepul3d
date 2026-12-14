# Tres barras de balcón en la Bajada de San Esteban

[Encuadre previo](Bajada_A.png) · [Versión incorporada](Bajada_B.png) · [Comprobación geométrica](Control.json)

El tramo F0491-00-002 corresponde a Bajada de San Esteban 4. La foto exterior de Catastro del 13/04/2015 deja ver dos barras sobre el pasamanos de la balconada corrida, una tercera en el balcón bajo y un pequeño aplique entre las puertas. Las versiones A y B mantienen los seis vanos de las tres franjas visibles. La toma de 2015 no acredita que estas piezas sigan instaladas en 2026.

La versión A partía justo delante de la pared. En la vista oblicua se veía una barra suspendida entre los huecos. La versión B sitúa la primera sección de cada barra dentro del pasamanos. Los ejes de apoyo quedan a las cotas locales 82,089 y 79,528 m. Distancias de 0,674 y 0,457 m a la alineación de fachada, respectivamente. El vuelo añadido, el radio, los acabados y el aplique son aproximaciones visuales, sin medición de campo. La luminaria se mantiene apagada.

La [pieza vigente](../../Bajada_ensayo.json) comparte 22 044 triángulos con la versión anterior. Se retiraron 48 y se introdujeron 152. El [control](verificar.py) compara coordenadas, normales, UV, colores y familia de material de todos los triángulos de la propuesta y el GLB final. Las ocho esquinas de la sección inicial de cada pieza quedan dentro de la sección del pasamanos modelado. Los datos de colisión no se modifican. El farol situado más abajo sigue fuera del juego por desconocerse la rasante de la llegada al paso inferior. Ver [bandas del terreno](../Bandas.csv).

Se usaron los datos de Edificios y Direcciones de la DGC 40227, sin carácter oficial. Observación privada del exterior del edificio, sin reproducir ni proyectar la imagen de consulta. Créditos del conjunto en [Geometría](../../../../Docs/Geometria.md). La variante A se archiva como control. Las dos variantes de esta carpeta se excluyen de la carga de los motores.

Para repetir el control desde Arte/Geometria con Blender 4.3.2 y Python con NumPy

~~~sh
blender -b -t 2 --python-exit-code 1 -P Bajada/Anclajes/estudiar.py
python3 Bajada/Anclajes/verificar.py
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 1 -P Bajada/Anclajes/vistas.py
~~~
