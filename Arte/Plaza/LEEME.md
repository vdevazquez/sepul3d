# Plaza de España · El aparejo de las zonas oscuras

Los bancos permiten mirar al oeste, hacia la antigua Cárcel, en `Pruebas/Web/Plaza/AF/Regidor.jpg`. Las carpetas AE y AF repiten la misma cámara en siete puntos. En AF se sustituyó el material que usaba módulos de 10,9 × 18,6 cm por los dos tamaños de ensayo de la tabla.

| Paño | Tamaño medio ensayado | Evidencia y límites |
|---|---|---|
| P01, zona central | 16 × 24 cm | F01, febrero de 2025. En 24 variantes, separación dominante de 22,7 a 26,4 cm. Nueve trazos claros sugieren anchos de 15,8 a 17,8 cm según cámara. |
| P05, al sur | 15 × 22 cm | F02, agosto de 2012. Diez intervalos en dirección de la plaza y cinco transversales. Entre seis ópticas, las medianas cambian de 12,6 a 15,8 cm y de 20,2 a 22,5 cm. La tercera variante de focal de los alzados aislados da el menor ancho. |

La profundidad aparente de las juntas cambia con la sombra y la perspectiva. Las líneas que se interrumpen pueden reunir varias piezas. El resultado estima orientación y escala media. Ninguna de las piedras ha sido levantada individualmente. Hay que medir la posición de las roturas de aparejo, los remates, el ancho de las juntas y las reparaciones recientes, en especial junto al quiosco. En `../Geometria/Planeamiento` constan actuaciones municipales posteriores al vuelo de 2025.

## Cómo se obtuvo la escala

El origen para la trama de esta plaza es E 437306,50, N 4572027,75 m, ETRS89 / UTM 30N. U crece hacia el extremo oriental, V hacia el frente sur. Los ejes ortonormales son los de `../Referencias/Ajuste_P04.json`. Las máscaras del suelo proceden de `../Geometria/firmes.json`. Se preservan rasantes, perímetros, normales físicas y colisión en ambos paños.

En la imagen de la Cárcel se detectan segmentos de contraste oscuro en la franja iluminada. Se ensayan los umbrales 18, 25 y 32, cuatro calibraciones de cámara y dos hipótesis de superficie para proyectar las juntas. La primera combina umbral 18, cámara 0 y suelo de malla. De 321 segmentos, 292 se orientan a menos de 20° del eje U. El ángulo mediano da −0,366°. Las 24 medianas quedan entre −1,538° y +1,611°. El pico de separación se busca entre 5 y 40 cm al comparar líneas próximas en U. Su mediana da 24,6 cm. El primer ensayo ofrece 24,4 cm.

En la toma del norte los quince tramos se marcan a mano. La cámara 3 incluye referencias a bancos y esquina además de alzados. Da 15,14 y 21,59 cm. La precisión de los números sirve para reproducir el cálculo y comparar las cámaras. La fiabilidad física sigue pendiente de comprobación en la plaza.

`Contraste.json` conserva fuentes, huellas digitales de los originales, observaciones de píxel, cámaras y distribuciones. Para recalcular, guardar las imágenes de las dos entradas `url_original` de ese fichero como `castillo-original.jpg` y `norte-original.jpg` en una carpeta propia. Con los datos del proyecto restaurados, ejecutar desde su raíz.

```sh
python Arte/Plaza/contraste.py <carpeta_con_originales>
node Herramientas/losas.mjs --plaza
node PrototipoWeb/build.mjs
MESA=1 python Pruebas/plaza_firme.py Comprobacion
```

El primer comando requiere NumPy, Pillow y SciPy. La prueba requiere Chromium y Playwright. `Modulos.json` orienta una tesela de 24 filas y 16 columnas con dos escalas en metros. Se genera en `PrototipoWeb/adoquin.js` mediante semilla fija 18701998. Los tonos, el desgaste, el escalonamiento de hileras y el relieve máximo de 7,5 mm son sintéticos. El mortero de unos 6 mm se representa en la textura. El dibujo no añade desniveles al paso de Elvira.

Los tres mapas PNG se generan con el mismo código que el jugador web. `Color` se lee como sRGB y tanto `Rugosidad` como `Altura` se leen en lineal. La prueba de AF comprueba los datos antes de enviarlos a WebGL, la posición de cámara y la coincidencia de vértices e índices con AE. El mayor error de coordenada de textura es de 0,00133 píxeles a 1024². Blender y el conversor de Unreal tienen sus propias pruebas de coordenadas. Falta validar el material en el editor de Unreal.

## Referencias

- [F01 · Castillo de Fernán González, Sepúlveda](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg), Jl FilpoC, 18 de febrero de 2025, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [F02 · CañónDelRiaza20120818173534SAM 0819](https://commons.wikimedia.org/wiki/File:Ca%C3%B1%C3%B3nDelRiaza20120818173534SAM_0819.jpg), Rowanwindwhistler, 18 de agosto de 2012, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- El comparador fotográfico utiliza copias reducidas con autor y licencia. El material del juego se ha dibujado por procedimiento, sin incluir píxeles de las fotos.
- Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Ortofoto PNOA MA julio de 2023, IGN, CC BY 4.0 scne.es.
