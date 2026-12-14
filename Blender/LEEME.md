# Abrir la villa en Blender 4.3

## Montaje completo

En Windows descarga y extrae el repositorio en una ruta corta. Ejecuta **Montar_Villa.cmd** en esta carpeta. Abre **Sepulveda_Villa/Arte/Villa/Estudio_Villa.blend**. Mantén juntos los directorios. El archivo principal enlaza el centro, el Figón, La Peña, el Castrón, Ortigales y los pares de Alfonso VI y lee seis ortofotos externas. El instalador conserva la carpeta de una ejecución anterior.

Con Python 3.11 o posterior, en cualquier plataforma, ejecuta desde la raíz de la copia de desarrollo lo siguiente.

```sh
python Herramientas/restaurar.py --web --blender
python Herramientas/restaurar.py --web --blender --verificar
blender --disable-autoexec Arte/Villa/Estudio_Villa.blend
```

Elige una cámara en el esquema de la escena y pulsa Ctrl + 0 del teclado numérico para activarla. Activa la vista renderizada o pulsa F12 para ver la ortofoto, el follaje y los materiales. El sombreado sólido sirve para revisar geometría. **V** identifica las cámaras de vuelo y **P** las de paseo. La línea de tiempo solo sirve de índice de cámaras.

| Encuadre en la visita | Cámara de vuelo | Cámara a pie |
|---|---|---|
| Casco y cenital de la villa | V00 y V01 | P00 y P01 |
| Plaza del Trigo y Plaza de España | V02 y V03 | P02 y P03 |
| Barbacana, Azogue y Museo | V04 a V06 | P04 a P06 |
| Subida El Salvador, iglesia y Castillo | V07 a V09 | P07 a P09 |
| La Peña y el mirador | V10 y V11 | P10 y P11 |
| Santiago y Siete Llaves | V12 y V13 | P12 y P13 |
| Figón y campanario de La Peña | V14 y V15 | P14 y P15 |
| Escalera y rampa del Campo de la Virgen | V16 y V17 | P16 y P17 |
| Plaza del Castrón y sus dos frentes | V18 a V20 | P18 a P20 |
| Plaza de Ortigales, acera alta, calle inferior y rampa | V21 a V24 | P21 a P24 |
| Pasarelas de Alfonso VI 23, 7 y 3 y el Vado | V25 a V28 | P25 a P28 |
| Arcos del 2, escalera del 4 y taller del 6 | V29 a V31 | P29 a P31 |
| Llegada al 4, portón y costado del 6 y garaje del 2 | V32 a V35 | P32 a P35 |

Todas las estaciones y direcciones están en el [inventario del montaje](../Arte/Villa/Estudio_Villa.json). Los puntos de pie pueden usar la entrada de una calle próxima. La vegetación se interpreta a partir de grupos de retornos. En el navegador hay varios niveles de detalle. En Blender cada grupo se guarda con un nivel concreto. En los cortados de la hoz aún se estiran zonas de la ortofoto. Quedan diferencias de relieve aparente y tono entre materiales de ambos programas.

El [registro de reapertura](../Pruebas/Visita/H07/Montaje.json) comprende seis bibliotecas, 119 referencias de imagen y 72 cámaras. La malla del centro que se usa en este montaje retira los tres volúmenes reemplazados por los portales de Alfonso VI. Las [direcciones de la teja](../Arte/Villa/Canales/Estudio.json) proceden de los mismos planos que en el navegador. Se conserva intacta la versión central autónoma. La luz y el muestreo de cada motor pueden alterar los colores.

| Vista desde la Barbacana en Blender | Vista en el navegador |
|---|---|
| ![V04 en Blender](../Docs/Capturas/Villa/V04.png) | ![Barbacana desde el aire](../Docs/Capturas/Villa/BarbacanaAire.jpg) |

Para comprobar dependencias, cámaras, terreno y geometría en el proyecto restaurado, ejecuta el primer comando. El segundo genera dos imágenes de control.

```sh
blender -b Arte/Villa/Estudio_Villa.blend -t 2 --python-exit-code 1 --python Arte/Villa/verificar.py -- Revisar
blender -b Arte/Villa/Estudio_Villa.blend -t 2 --python-exit-code 1 --python Arte/Villa/verificar.py -- Revisar P02 V10
```

## Estudio del centro

El montaje autónomo del centro se conserva en **Arte/Geometria/Estudio_Sepulveda.blend**. En Windows se puede extraer solo este archivo mediante **Reunir.cmd**. Quedará en **Villa/Arte/Geometria/**. El estudio usa las cámaras C de la geometría central y tiene sus propias superficies de investigación. Algunas capas del navegador se han revisado después. [Más detalle sobre las diferencias](../Docs/Villa.md).

## Orientación

Pulsa 7 en el teclado numérico para ver la planta, con norte hacia arriba. Elige una cámara C en el esquema de la escena y pulsa Ctrl + 0 del teclado numérico para tomarla como cámara activa. En el cuaderno del juego se puede localizar el mismo código. Las tomas C48 y C76 tienen ajustes ópticos de fotografía. La vista aérea C17 queda fuera del repertorio peatonal. Las 111 vistas peatonales exportadas usan un ojo a 1,65 m del apoyo.

Las unidades son metros. X crece al este y Y al norte. Suma 437250 a X, 4572050 a Y y 900 a Z para recuperar EPSG 25830 y cota. El plegado de texturas sobre el terreno no establece su fecha ni su exactitud. Las superficies, los tonos y los elementos sin confirmación de campo se explican en [Geometría](../Docs/Geometria.md). [Recursos.json](Recursos.json) registra las imágenes y los anexos de las escenas revisadas, incluidas las fuentes DejaVu del estudio del perfil.

Para comparar con la base original, tras restaurar los grupos web y blender abre `Arte/Geometria/Copia.blend` y `BaseOriginal/Mapa_Sepulveda.html`. Con una huella seleccionada en el mapa busca su clave `Parte_XXXX` en Blender. Una misma casa puede reunir varias partes.
