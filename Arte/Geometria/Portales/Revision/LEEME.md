# Dos perfiles de la Subida y el cierre de poniente

[Volver a las cámaras](../LEEME.md) · [Contraste de los perfiles](Contraste_04.json) · [Prueba de la reja](Poniente.json)

## Alternar las dos versiones en Blender

Abra [Estudio_Sepulveda.blend](../../Estudio_Sepulveda.blend). En el selector de escenas situado arriba a la derecha elija **03 · Ensayo arquitectónico · piloto** para la rasante continua. Cambie a **04 · Subida · cinco tabicas de ensayo** para ver la alternativa escalonada. La escena 04 se abre con la cámara C16 orientada hacia la bajada. Con el teclado numérico 0 se entra y se sale de su vista. Para regresar, seleccione de nuevo 03.

Los objetos de arquitectura están enlazados entre ambas escenas. En 04 se filtran por cara la rasante y el pavimento que atraviesan la zona sustituida. Se reemplazan 898 caras de terreno y 902 del material ES01 mediante el atributo de cara de control y un modificador de nodos de geometría. Al cambiar de escena se mantiene una sola superficie visible. El visor usa el escalonado como apariencia sobre la colisión continua del perfil. La versión 04 de Blender permite examinar el dibujo de este tramo de forma independiente.

| Encuadre común | Rasante continua de 03 | Lectura escalonada de 04 |
|---|---|---|
| Centro del camino | [Vista continua](Suelo_Centro_9_03.png) | [Cinco tabicas](Suelo_Centro_9_04.png) |
| Próximo al firme | [Vista continua](Suelo_Bota_9_03.png) | [Cinco tabicas](Suelo_Bota_9_04.png) |

La superficie de reemplazo consta de 5 222 triángulos y el recorte de ES01 de 5 006. Conserva el margen de dibujo vertical de 4 mm del material. Hay 70 lados de perímetro cotejados en precisión Float32. En el centro de las 5 002 caras de planta positiva, la diferencia vertical frente al perfil continuo va de −71,27 a +72,18 mm. Las otras 220 caras son verticales. La precisión numérica del cierre no determina las alturas reales. La comprobación en calle sigue pendiente.

Se pueden consultar los [parámetros](Tabicas_04.json), [las poses y huellas de las cuatro vistas](Vistas_04.json) y la [propuesta completa de la Subida](../../../Subida/Tabicas/Visible.json).

## Puerta de poniente

La [vista C96](../../Capturas/Piloto_C96.png) mira desde la plaza al lienzo F0396-00-000. La comparación de 03 con **Salvador_H06.glb** conserva los vértices del hierro y comprueba los trece perfiles verticales del acceso en el suelo. El pie horizontal está en Z local 111,478 m. La distancia extrema en sus centros varía entre una penetración de 21,69 mm y una holgura de 13,25 mm. Esta última se proyecta en unos 2,22 píxeles de la óptica C96. No se modelaron bisagras ni se elevó el suelo para disimular la diferencia. La galería sigue cerrada por la huella de control. El rayo central llega al hierro a unos 6,90 m. Una pequeña variación angular permite ver detrás de él.

La [lectura del frente](../../../Subida/Poniente/LEEME.md) distingue la profundidad provisional de la reja, el umbral inferido y la medida del ensamble. Fotografías de Rowanwindwhistler, 9 de septiembre de 2012, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), y apoyo altimétrico de PNOA LiDAR 2025. La adaptación y las fuentes completas están identificadas en la documentación de El Salvador.

## Volver a generar los controles

Desde Arte/Geometria, ejecute el primer comando después de pavimento.py. Tras integrar.py y antes de verificar el estudio, incorpore la escena con el segundo. Los siguientes vuelven a abrir el resultado y obtienen las pruebas de rasante, las dos parejas de imágenes y las ópticas.

```sh
python3 Portales/Revision/recorte_tabicas.py
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 4 -P Portales/Revision/tabicas_blender.py
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 4 -P Portales/Revision/tabicas_blender.py -- --solo-verificar
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 4 -P Portales/Revision/tabicas_vistas.py
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 4 -P Portales/Revision/optica.py
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 4 -P Portales/Revision/poniente.py
```

El [registro histórico de H05](H05.json) identifica el montaje y las firmas utilizados en C91P y en las vistas del testero de Trigo 2. Permanecen como antecedentes de esa versión.
