# Casa Consistorial · Plaza del Trigo 1

[Comparar fotografía y alzados](Contraste.html) · [Malla anterior](Anterior.glb) · [Estudio en Blender](Casa_contraste.blend) · [Malla de la revisión](Casa_contraste.glb) · [Mediciones](Comparacion.json)

Se conserva la planta 0551 y su altura de apoyo. La revisión se limita a elementos de pared. La foto del 11 de octubre de 2025 y los retornos aéreos del 13 de septiembre indican que el balcón se dibujó demasiado alto. Al bajar el tablero y revisar el hierro superior, los remates de las astas, el alumbrado y los relieves, la mediana del error en los 23 puntos modificados pasa de 10,10 a 1,45 píxeles desde la cámara F05. **Las mediciones emplean la misma fotografía que guió el ajuste.** Para conocer los vuelos y las cotas reales hacen falta vistas laterales y un levantamiento independiente.

## Qué mirar en la comparación

- **Balcón central.** El labio venía a 981,038 m sobre el nivel del mar. Nueve retornos en la ventana del balcón dan una mediana de 980,937 m, con cuartiles de 980,879 y 980,947 m. La lectura de la foto, si se deja el vuelo en 0,84 m, sitúa el labio aproximadamente en 980,88 m. Se ensaya 980,930 m, aún sobre el umbral. El pasamanos baja de 982,078 a 981,938 m y conserva los retornos laterales. El despiece y las volutas son aproximaciones.
- **Luminarias.** La parte alta de ambos remates sube 13,2 cm. La cubierta se escalona y se ajustan el brazo, el pie de pared y las varillas de conexión. En el área de los dos faroles no se identifica ningún eco en la ventana escogida. El vuelo sigue siendo una hipótesis.
- **Astas y paños.** Se distinguen tres astas de inclinación desigual y las telas recogidas. En la toma se ven una forma blanca y roja con un motivo violáceo, un paño rojo y amarillo y otro granate. El paño central cae hacia la izquierda del anclaje en la imagen. Se ensayan pequeños herrajes de cabeza y pliegues estáticos. Tres ecos altos sobre el balcón se proyectan sobre la tela de la izquierda y la central. La nube no determina las puntas ni la forma de los pliegues. Dos tiestos pequeños con ramas asoman tras la barandilla.
- **Relieves.** A los dos lados de la balconera se observan dos cartelas coronadas, campos cuartelados, torres, figuras de león y roleos. El paño izquierdo y el granate ocultan parte de los motivos. La interpretación resume los volúmenes y conserva la piedra sin asignar colores heráldicos. Quedan por medir talla, profundidad y partes ocultas.
- **Placa y rejas bajas.** Se ve un 1 oscuro sobre fondo claro con filetes alrededor. Se trazó en geometría sin recurrir a una fuente tipográfica. En cada una de las cuatro rejas se distinguen siete barrotes verticales interiores y dos travesaños, con puntos de encuentro visibles. El contraste sustituye la distribución previa de ocho. El diámetro y las uniones siguen pendientes.
- **Cables.** Se distinguen grupos de servicios verticales junto a las bajantes y un tramo que llega por la derecha desde la pared contigua. Apenas se ven sus extremos. La cornisa no permite confirmar un tendido completo de lado a lado. Se conservan las conducciones conocidas sin prolongarlas por continuidad supuesta. Tampoco se atribuyen al Ayuntamiento antenas o chimeneas cuya base oculta el tejado.
- **Partes fijas.** El alero y su canalón, los diez huecos, las carpinterías, las dos bancadas y las dos jardineras de plaza conservan sus posiciones y dimensiones. El número de obstáculos sigue siendo cuatro. Se conserva el [archivo de huellas](../mobiliario_trigo.json).

El laboratorio separa ambas escenas de la escena general para aislar las diferencias de geometría. El fondo uniforme, la superficie de estudio y los vacíos laterales no describen el tejido urbano. La vista completa se comprueba por separado en el montaje de la villa.

## Cuánto cambia la proyección

La [cámara nominal](../../Trigo/Firme/Optica.json) se mantuvo en todos los ensayos visuales. Los puntos se miden en el fotograma de 1280 × 721. La columna final mide la distancia al punto más alejado de cada grupo tras la revisión.

| Zona | Puntos | Mediana anterior, px | Mediana de la revisión, px | Máximo de la revisión, px |
|---|---:|---:|---:|---:|
| Balcón y ménsulas | 8 | 10,96 | 3,10 | 5,38 |
| Lámparas y apoyos | 6 | 8,57 | 1,02 | 1,88 |
| Escudos | 4 | 9,07 | 1,45 | 2,32 |
| Puntas de mástil | 3 | 22,03 | 1,55 | 2,01 |
| Tiestos de balcón | 2 | 10,80 | 0,79 | 1,20 |
| Total ajustado | 23 | 10,10 | 1,45 | 5,38 |
| Todos los exteriores, incluidos los 20 fijos | 43 | 9,18 | 2,36 | 30,79 |

Hay 21.504 triángulos con las mismas coordenadas de los tres vértices en el mismo orden. Las caras sin pareja de la malla anterior se sitúan en Z local 77,954 a 84,101 m y las nuevas, entre 77,954 y 83,921 m. A más de 22,6 cm del paño el cambio más bajo se produce en Z local 80,142 m. Las nuevas posiciones de contraste se cotejan con las caras del GLB. La distancia máxima es inferior a 0,01 mm en el archivo exportado. Esa última cifra solo comprueba que las anclas de cálculo se encuentran sobre la malla.

| Archivo | Triángulos | Primitivas | Función |
|---|---:|---:|---|
| [Anterior.glb](Anterior.glb) y [Blender](Anterior.blend) | 30.536 | 7 | Estado de partida del contraste |
| [Casa_contraste.glb](Casa_contraste.glb) y [Blender](Casa_contraste.blend) | 38.624 | 7 | Propuesta a la misma escala con una cámara F05 adicional |

La revisión se incorporó a [Trigo_ensayo](../Trigo_ensayo.json). El [archivo previo al nuevo estudio de cubierta](../Lucernarios/Anterior/Trigo.glb) empleó el bloque binario de esta propuesta sin cambios, SHA-256 `970c211eeaa2e7b46119023fdcf7f788eba59de828814d0864850e7a5d8965f6`. La cabecera glTF emplea el nombre del módulo de juego. El [archivo Blender de juego](../Trigo_ensayo.blend) conserva sus tres cámaras de trabajo y añade [cinco paños sobre el faldón](../Lucernarios/LEEME.md). Usar la copia en esta carpeta para la cámara F05. No insertar las copias del estudio sobre el módulo del juego. Ocupan el mismo espacio.

## Control óptico independiente

[Marcaciones](Marcas.json) · [Variantes de cámara](Consenso.json) · [Prueba de líneas](Radial.json)

Se leyó el original de 4000 × 2252 para revisar las marcas de la miniatura. Los ejes de imagen se miden desde el borde superior izquierdo hacia la derecha y hacia abajo. Se trasladan al centro del fotograma de trabajo con factor uniforme de 0,32. El redondeo de la altura de la miniatura puede modificar el eje vertical en hasta 0,18 px. Se conserva la proyección de [lectura_moviles.py](../lectura_moviles.py). La focal equivalente de la toma es 23 mm. En la hipótesis de anchura completa sobre sensor 4:3 y recorte vertical se obtiene 850,54 px. Se comparan variaciones de ±5 % y una focal libre con penalización.

**Control por eje.** De las 40 esquinas se excluyen las dos inferiores de la balconera central, ocultas por el vuelo. Las distancias medianas entre los otros 38 puntos de la nueva lectura y las marcas anteriores de [Trigo.csv](../Trigo.csv) son 1,50, 1,33, 1,60, 1,63 y 1,99 px para los cinco ejes de izquierda a derecha. La mayor discrepancia, 5,59 px, aparece en la esquina superior derecha del último vano bajo. Queda por distinguir el borde de la jamba del fondo de la carpintería. Se mantienen los huecos existentes.

**Corrección de correspondencia.** La marca del canalón izquierdo en (6, 54) px pertenece a la prolongación sobre el inmueble vecino. El empalme visible está aproximadamente en (158, 172) en el original y (50,56, 55,22) en la miniatura. La bajante entra más a la derecha. El pasamanos superior queda parcialmente oculto por las enseñas. Los centros de los asientos y de las elipses de las jardineras son lecturas de superficie. Por ello, las diez referencias de la toma nominal y estas 43 marcas no son una muestra intercambiable.

**Cámara de consenso.** Se compararon 34 anclas de elementos fijos, 38 esquinas y 9 observaciones reservadas de mobiliario y astas. El ajuste robusto pondera por familia para limitar la influencia del número de marcas. Se mantuvo la pose nominal en la comparación. La variante conjunta da 7,193 px de mediana para las 34 observaciones fijas frente a 7,199 en nominal, y 2,020 px para las 40 marcas anteriores frente a 1,848 en nominal. El ajuste exclusivo de los exteriores fijos eleva la cámara por encima de 2,2 m y perjudica el ajuste de las ventanas. Se registra también un ensayo omitiendo cada familia antes de ajustar.

**Óptica residual.** Un ajuste radial de división sobre los puntos de cinco alineaciones da un coeficiente de 0,06276. La raíz del error cuadrático medio respecto a una recta en el canalón pasa de 2,76 a 0,69 px. Dejando fuera el canalón del ajuste del coeficiente, queda en 0,78 px. Los dinteles altos y los alféizares también muestran curvatura. La construcción, el propio drenaje, la perspectiva de elementos situados a distinta profundidad y las correcciones internas de la cámara impiden deducir una calibración definitiva. El cálculo actúa solo sobre coordenadas de control. Las fotos y las cámaras de juego se conservan.

## Comprobaciones con LiDAR

[Grupos, ventanas, sensibilidad y cotas](Alturas.json) · [Apoyos y diagonales del terreno](../Trigo7/Apoyos_551.json)

Se adopta s desde el extremo oriental, d positivo hacia la plaza y Z local, en metros. Las coordenadas Blender proceden de ETRS89 / UTM 30N con X = E − 437250, Y = N − 4572050 y Z = H − 900. Las teselas se unen al milímetro y se conservan todas las clases. El nombre de cada grupo indica el área explorada. La pertenencia de un retorno a una ventana no identifica por sí sola el objeto.

- **Plano de pared.** Restando las ventanas de cada piso y una banda de 6,5 cm a cada lado, se observan 15 retornos en planta baja con mediana d −0,239 m y 24 arriba con mediana −0,316 m. Puede haber un desfase entre el paño y el contorno DGC. La oblicuidad, la penetración en molduras y la posición de las ventanas pueden sesgar la muestra. No se altera la planta por este indicio.
- **Alero.** Se obtienen 29 ecos con mediana de 984,801 m. La diferencia vertical entre rayo de cámara y faldón cambia en mediana solo 11 mm por cada metro de variación del vuelo d. Esta vista no puede establecer el saliente real por intersección con el plano de cubierta. Se conserva la cota anterior.
- **Bancos.** Cuatro retornos de cada zona dan medianas de 977,729 m y 977,619 m. Las cotas del modelo están a menos de 23 mm de esas medianas. No se identifica el punto central del asiento por la nube. La discrepancia lateral de la bancada izquierda requiere observarla desde otra dirección.
- **Jardineras bajas.** Hay un único retorno en cada franja de la pieza de piedra y otras observaciones compatibles con follaje. La fotografía es posterior al vuelo. No se justifica mover las colisiones por esas muestras.

## Reproducción y atribución

Desde esta carpeta, con Blender 4.3.2, Python 3, NumPy, SciPy, laspy y lazrs. Sustituir las dos rutas por las [teselas documentadas](../../Precision/Teselas_2025.json). Las marcas numéricas se incluyen en [puntos.py](puntos.py). Los archivos de control no requieren volver a descargar la fotografía.

```sh
norte=/ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz
sur=/ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4572_NPC01.laz
python poses.py
python alturas.py "$norte" "$sur"
python radial.py
blender -b --factory-startup --python-exit-code 1 --python modelo_candidato.py
python comparar.py
MUESTRAS=12 blender -t 1 -b Casa_contraste.blend --python-exit-code 1 --python vistas.py
python lamina.py
python prueba.py
```

El [ensayo en Chromium](Prueba.json) usó Playwright para recorrer tres parejas de imágenes y ocho zonas en 1440 × 1080 y 390 × 844. Se revisaron las 23 marcas, el acceso con teclado y el toque simulado. [Captura del comparador](Comparador.png) · [Puntos del balcón](Marcas.png).

La [vista C76 en el montaje](../../Geometria/Capturas/Piloto_C76.png) incluye las losas de T01. La conversión de la cámara nominal al espacio de Blender discrepa un máximo de 0,0066 píxeles en sus diez controles. Esta cifra describe la conversión matemática. Siguen sin coincidir los cuarterones de las hojas de la puerta, el cierre parcial de las cuatro ventanas altas, la altura aparente de las plantas y el giro de la bajante derecha. El estado de apertura de las ventanas y el porte de las plantas son variables.

[Casa consistorial de Sepúlveda](https://commons.wikimedia.org/wiki/File:Casa_consistorial_de_Sep%C3%BAlveda.jpg), Rastrojo, 11/10/2025, Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Ficha de la miniatura íntegra](../Fotografias.csv). En el proyecto se conserva la miniatura autorizada y la lectura geométrica, sin copiar el original ni sus metadatos personales. La comparación y las vistas derivadas se comparten bajo la misma licencia. No se aplica la fotografía sobre las superficies. Las vistas de Blender usan el mismo filtro de ruido en ambas versiones, guiado por el color base y normales del propio render.

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © Dirección General del Catastro, producto derivado sin carácter oficial. [Fuentes generales](../../../Docs/Fuentes.md).
