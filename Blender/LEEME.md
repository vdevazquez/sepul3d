# Abrir la villa en Blender

Para inspeccionar la escena en Windows, descarga y extrae el repositorio completo. En esta carpeta ejecuta `Reunir.cmd`. Comprueba las huellas SHA-256, une los fragmentos y extrae el estudio. Abre `Villa/Arte/Geometria/Estudio_Sepulveda.blend` con Blender 4.3 o posterior. Una carpeta Villa que ya existe se conserva. Guarda tus cambios en otro archivo. La primera generación no requiere conexión.

Con Python, en cualquier sistema, usa la raíz del repositorio y ejecuta

```sh
python Herramientas/restaurar.py --web --blender
python Herramientas/restaurar.py --web --blender --verificar
blender --disable-autoexec Arte/Geometria/Estudio_Sepulveda.blend
```

Si solo quieres el montaje, `python Herramientas/reunir.py Blender/Estudio.zip.json` reúne el ZIP tras comprobar cada parte. Al extraerlo se conserva la ruta `Arte/Geometria/Estudio_Sepulveda.blend`. El archivo de trabajo incorpora los materiales y mallas del estudio. La copia de referencia se entrega por separado.

## Orientación

Pulsa 7 en el teclado numérico para ver la planta, con norte hacia arriba. Elige una cámara C en el esquema de la escena y pulsa Ctrl + 0 del teclado numérico para tomarla como cámara activa. En el cuaderno del juego se puede localizar el mismo código. Las tomas C48 y C76 tienen ajustes ópticos de fotografía. La vista aérea C17 queda fuera del repertorio peatonal. Las noventa restantes usan un ojo a 1,65 m del apoyo.

Las unidades son metros. X crece al este y Y al norte. Suma 437250 a X, 4572050 a Y y 900 a Z para recuperar EPSG 25830 y cota. El plegado de texturas sobre el terreno no establece su fecha ni su exactitud. Las superficies, los tonos y los elementos sin confirmación de campo se explican en [Geometría](../Docs/Geometria.md). [Recursos.json](Recursos.json) registra las imágenes y los anexos de las escenas revisadas, incluidas las fuentes DejaVu del estudio del perfil.

Para comparar con la base original, tras restaurar los grupos web y blender abre `Arte/Geometria/Copia.blend` y `BaseOriginal/Mapa_Sepulveda.html`. Con una huella seleccionada en el mapa busca su clave `Parte_XXXX` en Blender. Una misma casa puede reunir varias partes.
