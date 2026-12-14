# Casa del Regidor · Plaza de España 1

La cámara C108 del [estudio de Blender](../../Estudio_Sepulveda.blend) mira desde la plaza a la puerta de la casa. La C109 recoge la esquina con la Plaza del Trigo. En el [Atlas](../../Atlas.html), se llega por «PZ ESPAÑA 1» y por la arista F0542-00-029. La cota del ojo se toma 1,65 m por encima de la rasante de ensayo. El relieve, la talla, el color y los textos siguen pendientes de comprobación en la calle.

## Lectura de la puerta y la esfera

Las fotos [de la Casa del Regidor](https://commons.wikimedia.org/wiki/File:Fachada_de_la_Casa_del_Regidor,_Sep%C3%BAlveda.jpg) y [del Castillo](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg) son de Jl FilpoC, 18/02/2025, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Lectura.json](Lectura.json) recoge sus dimensiones, las huellas SHA-256, los puntos leídos a mano y los planos de referencia. Se comparten el estudio interpretativo y sus capturas bajo la misma licencia. No se incluyen los dos originales a resolución completa.

| Observación | Antes, sobre la variante E | En la versión actual |
|---|---|---|
| 1 oscuro junto al dintel | [A](Vistas/Uno_A.png) | [B](Vistas/Uno_B.png) |
| Ubicación de la placa | [A](Vistas/Portada_A.png) | [B](Vistas/Portada_B.png) |
| Placa de piedra | [A](Vistas/Inscripcion_A.png) | [B](Vistas/Inscripcion_B.png) |
| Nombre de plaza en la vuelta | [A](Vistas/Calle_A.png) | [B](Vistas/Calle_B.png) |
| Cuatro en la esfera | [A](Vistas/Horas_A.png) | [B](Vistas/Horas_B.png) |

Estas diez imágenes son renders de control del lote aislado con la misma óptica dentro de cada pareja. Las focales de 31 a 278 mm sirven para inspeccionar el detalle. [Vistas.json](Vistas.json) conserva las poses y los primeros impactos sobre las mallas.

Dos lectores distinguieron en las fotos el **1 oscuro sobre fondo claro** a la izquierda exterior del dintel. Se aprecia en el mismo lado de la puerta en [la crónica de El Pregonero del 07/12/2026](https://elpregonerodesepulveda.es/index.php/92-noticias/11475-sepulveda-encendio-su-navidad). La fecha corresponde a la publicación. Información obtenida de la web de la Asociación Cultural «Arco de la Villa» de Sepúlveda.

La posición se estima en el plano de F0540-00-010. U comienza en la esquina izquierda de la casa y Z es la cota menos 900 m. Una homografía sobre las esquinas de la fachada dio 32,5 cm de discrepancia horizontal y 4,9 cm vertical entre las dos fotos. Al usar las esquinas inmediatas del vano las diferencias bajan a 1,7 y 3,0 cm. Se ensayaron 729 combinaciones por imagen al mover dos píxeles los cuatro lados del vano y las dos coordenadas del centro leído de la placa. Ambas fotos comparten el mismo vano de referencia. Un error de la carpintería o de su retranqueo afectaría a las dos medidas.

Se ensaya una placa cuadrada de 159 mm en U 4,314 m y Z 82,124 m. Su centro queda a 2,783 m en planta del punto de dirección DGC de Plaza de España 1. Se conserva ese punto oficial. La rotulación **PLAZA DEL TRIGO** está sobre el paño que vuelve por el lateral. En la placa de piedra de la portada se representan las líneas «Sepúlveda», «Villa del», «CORDERO» y «ASADO» con letra sencilla. No se completan el dibujo ornamental, el emblema ni la letra pequeña.

Los cuatro palos del numeral **IIII** están orientados a 120° desde arriba en sentido horario. En los dos originales se midieron cortes entre 0,63 y 0,72 del radio de la esfera. En los ocho perfiles aparecen cuatro trazos al umbral de luminancia 128. [Esfera.json](Esfera.json) registra también las lecturas a 96 y 160. El cierre y la separación de los extremos tienen mayor incertidumbre.

## Qué cambia en el modelo

[Contraste.json](Contraste.json) compara triángulos por posición, normal, color, UV y orientación, sin depender de su orden de exportación. Se mantienen 59.840 triángulos de E y se retiran 36 del antiguo IV. Se añaden 72 al IIII, 64 a la placa del número, 1.788 a la inscripción de piedra y 604 al nombre de calle. Quedan **62.368 triángulos en nueve primitivas**. Las secciones y el perfil coinciden. El vano, el dintel, los soportes de las dos inscripciones, las colisiones y la posición de las agujas se conservan.

Desde la carpeta `Arte/Geometria`, con Blender 4.3.2, Python, NumPy, Pillow y SciPy, se pueden regenerar estos controles. Las dos rutas JPEG apuntan a los originales completos de Wikimedia, en el orden indicado.

```bash
python3 Castillo/Portal1/lectura.py
python3 Castillo/Portal1/esfera.py "$REGIDOR_JPEG" "$CASTILLO_JPEG"
blender -b --factory-startup -t 1 --python-exit-code 1 -P Castillo/Portal1/modelo.py
for control in perfil secciones control_uv
do
    python3 "Castillo/$control.py" Castillo/Portal1/Casa_del_Regidor.glb
done
python3 Castillo/Portal1/contraste.py
blender -b --factory-startup -t 1 --python-exit-code 1 -P Castillo/Portal1/vistas.py
blender -b --factory-startup -t 1 --python-exit-code 1 -P modelo_castillo.py
```

La última orden revisa las firmas y coloca la copia de trabajo en la carpeta de geometría. Para reconstruir el estudio completo se siguen [las instrucciones del proyecto](../../../../Docs/Geometria.md#reproducir-la-geometría).
