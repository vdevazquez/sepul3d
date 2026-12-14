# Plaza del Trigo · Casa Consistorial y su pavimento

[Plano y hoja de campo A4](Ficha_Ayuntamiento.pdf) · [Comparador del balcón, rejas y luces](../../Referencias/Optica551/Contraste.html) · [Control de las juntas en Blender](../../Geometria/control_T01.json)

Al llegar desde la calzada, el último tramo hacia la fachada baja. El punto central del cambio de rasante queda a unos cuatro metros del muro. El vuelo deja clara la diferencia entre las dos cotas. La forma que las une admite distintas interpretaciones. Se conserva la diferencia de altura en el juego y se deja el encuentro en estudio.

![Planta y sección del acceso](Planta.png)

## Cómo leer las posiciones

Todas las longitudes están en metros. Se parte de la esquina de la parte 0551 en E 437290,77 y N 4572008,73 de ETRS89 / UTM 30N (EPSG:25830). Mirando hacia la fachada es la esquina de la izquierda. La abscisa `s` crece a la derecha hasta 14,614 m y `d` crece hacia la calle. En coordenadas locales de Blender,

```
XY = [40.77, -41.27] + s [-0.828666174, -0.559743130] + d [-0.559743130, 0.828666174]
H  = 900 + Z
```

El origen de la escena es E 437250, N 4572050 y H 900 m. La precisión de los números sirve para reproducir los cálculos. Las cotas del Catastro y de la nube aérea no sustituyen una medición de campo.

## Dos cambios distintos

1. **Borde del material.** Las 24 ventanas sobre los dos lados de la calzada usan la línea de separación de [Ajuste_Trigo](../../Referencias/Ajuste_Trigo.json). En cada ventana se ajusta una superficie con pendientes a ambos lados y la posibilidad de un salto en la junta. El salto estimado va de −14,6 a +20,3 mm. Al cambiar la extensión, los retornos admitidos o la intensidad de corte la magnitud se mantiene por debajo de 25 mm. Es insuficiente para resolver un bordillo con este vuelo.
2. **Desnivel frente al edificio.** Algo más cerca del portal se detecta otra banda. En 13 secciones transversales, de s = 1 a 13 m, el modelo continuo estima una diferencia de unos 25,5 a 38,7 cm. Se trabaja con [197 retornos de clase 2](Control.csv) de septiembre de 2025, desde d = 2,52 a 5,40 m, descartando discrepancias superiores a 45 cm con la malla de base. La última columna contiene la altura de partida, antes de la corrección.

Para separar geometría de hipótesis se ajustaron dos superficies longitudinales de segundo grado unidas progresivamente o mediante uno a cinco saltos. El ancho, la localización y la pendiente de los extremos se dejan variar a lo largo del frente. Se aparta cada quinto grupo del muestreo y se repite el cálculo cinco veces, con una agrupación por abscisa y otra por distancia. Estos son los errores cuadráticos medios de predicción en mm del [cálculo completo](Resultados.json).

| Unión ensayada | Franjas de 66 cm a lo largo del frente | Bandas de 20 cm perpendiculares |
|---|---:|---:|
| Continua | 21,61 | 21,55 |
| Un salto | 37,07 | 45,09 |
| Dos | 27,94 | 32,35 |
| Tres | 25,98 | 27,71 |
| Cuatro | 21,82 | 21,52 |
| Cinco | 22,67 | 23,01 |

La diferencia entre la solución continua y cuatro saltos es demasiado pequeña para contar peldaños. La superficie navegable se ha ajustado sin introducir cantos. Para resolver la duda hay que distinguir tabicas de juntas horizontales en una toma próxima y medir el perfil desde los dos lados.

## Geometría y contacto

[Pie0551.json](Pie0551.json) sustituye 195 celdas, 48,75 m², con 781 vértices y 1.466 triángulos. La triangulación conserva los extremos de las 94 aristas exteriores. Interpola el modelo con un peso interior de 0,86 y anula la modificación en el contorno. El rango de corrección es de −8,23 a +10,89 cm. La cuadrícula de 50 cm se conserva por separado.

- [Malla.json](Malla.json) mide la distancia vertical entre los mismos 197 retornos y las caras reales del suelo. Su error cuadrático medio baja de 30,27 a 20,32 mm y el percentil 95 del valor absoluto de 64,36 a 47,53 mm. Mide el ajuste a estos datos y no la exactitud absoluta de la calle.
- [SinRecorte.json](SinRecorte.json) y [Paso.json](Paso.json) guardan 104 pruebas de cruce entre d = 1,83 y 5,76 m. Se prueba el camino en ambos sentidos, a pie y corriendo, en primera y tercera persona y con 60 pasos de simulación por segundo. En la segunda ejecución se completan 12.064 pasos de simulación sin bloqueo. Se recorta cada triángulo de la suela contra cada triángulo del terreno en planta para medir la separación, incluidos los contactos en el interior de las caras.
- En tercera persona se miden 5.818 apoyos. Ninguno supera los 0,2 mm de tolerancia de penetración o separación del contacto inferior. El mayor salto de altura entre dos pasos de simulación crece de 2,18 a 2,97 cm. El desplazamiento máximo de cámara pasa de 7,36 a 7,99 cm. El eje de la ruta blanca queda fuera de este recorte. Estas cifras son del prototipo y no del motor de Unreal.

## Qué se ha podido dibujar

La [foto F05](https://commons.wikimedia.org/wiki/File:Casa_consistorial_de_Sep%C3%BAlveda.jpg), de Rastrojo, 11/10/2025, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), muestra las juntas cerca de la puerta. [Óptica](Optica.json) conserva la procedencia, la huella del original de 4000 × 2252 y los parámetros para una copia íntegra de 1280 × 721. Se ha supuesto un campo horizontal a partir de los 23 mm equivalentes del EXIF. Se ajustan los 40 vértices de los huecos con una focal de 850,54 píxeles y se repite la solución con un margen del 5 % en la focal. La altura del ojo de esta toma es de unos 1,78 m. Su cámara es distinta de las vistas peatonales a 1,65 m.

[Juntas.json](Juntas.json) contiene 78 marcas del fotograma original. Los píxeles anotados se desplazan por (1040, 2001) antes de aplicar la escala. Los rayos se intersectan con la superficie de 50 cm para estimar la distancia de cada hilada a la fachada. En las siete lecturas medianas se obtienen 0,329, 0,857, 1,298, 1,726, 2,125, 2,584 y 3,201 m. El último tramo se comprueba después sobre la malla modificada de Blender. Las distancias son aproximadas y dependen de la misma fotografía que se usa para la cámara.

En **33 piezas** se ven ambas juntas laterales. El ancho mediano proyectado es de 0,744 m entre juntas, con percentiles 10 y 90 de 0,404 y 1,009 m. Los extremos ocultos y las bandas fuera del cuadro se rellenan con variación determinista de la textura, sin crear aristas físicas. [Losas.json](Losas.json) incluye 326 rectángulos con margen para recorte. El último valor de cada fila es 1 cuando se aprecian ambos límites y 0 en las piezas supuestas. El módulo de la junta de 12 mm, el desgaste, el color y los 6 mm de escala de relieve visual son decisiones provisionales. La foto no se proyecta en el juego. La interpretación de juntas y las vistas que incorporan la fotografía conservan su atribución y CC BY-SA 4.0.

## Repetición

Desde la raíz del proyecto con las fuentes restauradas, Node, las dependencias de `PrototipoWeb`, NumPy y SciPy. Para recalcular los datos del vuelo se necesita el [recorte de la nube](../../Nube/LEEME.md). Con `Resultados.json` y `Control.csv` ya presentes se puede empezar en el segundo comando.

```sh
python Arte/Trigo/Firme/medir.py /tmp/nube.npz
python Arte/Trigo/Firme/recortar.py
python Arte/Trigo/Firme/optica.py
python Arte/Trigo/Firme/despiece.py
node Herramientas/losas.mjs
node PrototipoWeb/build.mjs
node Arte/Trigo/Firme/andar.mjs --guardar
python Arte/Trigo/Firme/lamina.py
python Pruebas/losas.py Repeticion
```

La lámina se genera con ReportLab, PyMuPDF y la familia Open Sans. La variable `FUENTES` permite indicar el directorio de las variantes TTF Regular, Bold y ExtraBold. El último ensayo requiere Playwright y Chromium. [Capturas AB](../../../Pruebas/Web/T01/AB) y [AC](../../../Pruebas/Web/T01/AC) aíslan el material. La versión AD añade el ajuste de [balcón y herrajes](../../Referencias/Optica551/LEEME.md).

Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Huella de la Dirección General del Catastro. [Inventario de fuentes](../../../Docs/Fuentes.md).
