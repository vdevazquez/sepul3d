# Casa del Regidor y torreones · piedra de Plaza de España 1

El [comparador de Blender](Comparar.html) alterna seis pares con la misma luz y cámara. A conserva el acabado del [control del portal](../Portal1/LEEME.md) y B muestra la [maqueta con los mapas propios](Fabrica.blend). Se puede empezar por «Baja» para seguir los tendeles junto a la puerta, por «Central» para leer los encuentros entre mampuestos o por «C100» para valorar la escala desde la plaza. Los seis pares se hicieron con el lote aislado. En el [montaje completo](../../Estudio_Sepulveda.blend), C71 y C72 pasan junto a la torre y C108 y C109 ante el portal.

El [lote del Castillo del Reloj](../../Castillo_ensayo.glb) conserva estos mapas y añade los [cuarterones de la puerta y la división del zócalo](../Carpinteria/LEEME.md). La comparación de materiales mantiene la madera anterior para aislar el efecto de la piedra.

## Qué se pudo medir

Las [dos fotografías](../Portal1/LEEME.md) de Jl FilpoC del 18 de febrero de 2025, licenciadas bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), muestran la fachada frontal y en escorzo. En [Observacion.json](Observacion.json) se guardan las coordenadas de 26 ventanas de medición, los resultados y las huellas SHA-256 de los dos originales. No se han trasladado píxeles de las fotos a la textura.

En la casa se anotaron tendeles y llagas visibles. [Hiladas.json](Hiladas.json) sitúa cada intervalo legible en el plano estimado del frente F0540-00-010. Los extremos de las ventanas de lectura pueden cortar una pieza. Para medir largos se cuentan solo intervalos interiores.

| Altura de la casa | Franjas leídas | Alto mediano | Intervalos interiores | Largo mediano |
|---|---:|---:|---:|---:|
| Planta baja | 11 | 27,4 cm | 72 | 37,7 cm |
| Primer piso | 4 | 26,5 cm | 9 | 35,4 cm |
| Segundo piso | 7 | 29,1 cm | 16 | 43,9 cm |

El generador suaviza los extremos dudosos y limita la junta a los tramos leídos. Da más contraste a la piedra de la planta baja y conserva el tono más claro de los pisos. La escala depende de la proyección sobre un plano. Algunas franjas pueden contener más de una hilada. Los vanos tapan parte del aparejo.

En los torreones se distinguen tramos cortos de hiladas con mampuestos alargados, rellenos más pequeños y mortero beige claro. Los huecos oscuros interrumpen la continuidad del mortero en algunos cantos. Una segunda lectura visual estimó de seis a ocho hiladas de alto y cuatro a seis piezas de ancho en una distancia equivalente al diámetro del reloj. Se ensayan 22 filas y 15 columnas en cuatro metros, con variación de posición, forma y cota en la superficie. La atenuación por contacto actúa sobre el lado más hundido. El mortero permanece claro entre vecinos a la misma altura. El dibujo es periódico y se repetirá en paños largos. El relieve, la distribución de piedras y pequeñas variaciones de tono siguen siendo hipótesis de material. Faltan imágenes de proximidad, medidas de profundidad y una restitución individual de las piezas.

## Contraste con los originales

Los alzados de Blender se midieron a 100 píxeles por metro. El filtro base de 8 mm y los fondos locales de 3 y 8 cm permiten cotejar cambios a escala parecida. El ángulo de color es la dirección del vector (R−G, G−B). La luma se estima en sRGB sobre una escala de 0 a 255. La tabla resume el promedio de diferencias absolutas entre las medianas de cada paño en los [alzados y las fotos](Medidas.json). Los grupos son tres plantas de la casa y dos torreones.

| Grupo | Luma A → B | Ángulo A → B | Contraste 3 cm A → B | Contraste 8 cm A → B |
|---|---:|---:|---:|---:|
| Casa del Regidor | 7,77 → 0,93 | 1,83° → 1,88° | 0,05086 → 0,00181 | 0,05781 → 0,00437 |
| Torreones | 28,84 → 12,52 | 2,02° → 1,54° | 0,15970 → 0,14040 | 0,18872 → 0,15578 |

La casa se aproxima a la luma y al contraste local de la referencia. Su diferencia media de ángulo de color aumenta 0,05°. En la torre se privilegió el mortero claro discontinuo frente al mayor contraste de una prueba que encerraba cada piedra con una junta oscura.

La [repetición con la cámara oblicua](Perspectiva/Optica.json) conserva la pose ajustada de 2025, comprueba los rayos sobre la piedra y ensaya dos direcciones de sol. Mantiene fijo el cielo y la energía. La iluminación de febrero es orientativa. Los [ocho recortes y sus medidas](Perspectiva/Medidas.json) permiten separar el efecto de la lente del cambio de luz. La diferencia entre ambas fotos muestra también la influencia de la orientación y la exposición.

En las tres ventanas de la toma oblicua la mediana de luma de los torreones es 159,09 en la foto y 159,58 en el ensayo de octubre. La fracción de superficie por debajo del 60 % de la luma local es del 23,6 % en la foto y del 8,0 % en ese ensayo. El modelo conserva menos contraste en las sombras. La fracción medida en la segunda fotografía es del 18,1 %.

[El control de continuidad](Perspectiva/Aparejo.json) compara claros encerrados, áreas oscuras conexas y dirección de bordes a varios umbrales. Una sombra, una veta y una junta pueden producir el mismo registro. La escala se estima según el diámetro aparente de cada torre y cambia con la curvatura. La exposición, enfoque, revelado, compresión y respuesta del sensor se desconocen. Estos resultados no certifican el color físico ni la rugosidad de la piedra.

## Archivos y motores

[Contraste.json](Contraste.json) compara los 62.368 triángulos orientados por posición y normal con la versión de [Portal1](../Portal1/Casa_del_Regidor.glb). No se movieron vértices ni se modificó la colisión. Los demás materiales mantienen sus colores y UV. Se separó la sillería del portal en una primitiva adicional. El [GLB de diez primitivas](Fabrica.glb) contiene UV y colores de vértice. Al abrir solo el GLB en un visor externo, los mapas especiales requieren asociar los PNG indicados en las fichas. Para la lectura directa en Blender conviene abrir el archivo de trabajo con las imágenes empaquetadas.

| Material | Dimensiones | Recorrido UV | Relieve de iluminación |
|---|---|---|---|
| [Sillería · Regidor](Regidor/Mapas.json) | 9,9381 × 10,53 m | Sin repetición. U desde la esquina de Plaza del Trigo y V de Blender igual a (Z−77,26)/10,53. | 0,035 m |
| [Mampostería · Castillo](Torreones/Mapas.json) | 4 × 4 m | Periódico. Se divide el desarrollo en metros por cuatro. V del glTF en las caras verticales equivale a (80−Z)/4. | 0,083 m |

La cota local Z se expresa en metros sobre 900 m. En el primer material se identificaron 354 bloques y 116 tramos de moldura. La franja del atlas situada bajo la plaza da piedra sin junta a las molduras y al zócalo. Las 62.380 muestras de UV entre ambos materiales tienen una discrepancia menor de 0,00025 píxeles después de la exportación.

Cada mapa de 1.024 × 1.024 tiene el origen en la esquina superior izquierda de glTF. El color RGB8 es **lineal**. Se multiplica por el color del vértice, que ya incluye el coeficiente de la ficha convertido a lineal. La altura L8 actúa en el sombreado. En la torre se aplica un filtro periódico de desviación 4,10 mm para limitar los saltos de las normales. El [ensayo de normales](Normales.json) aproxima la reconstrucción de Z a partir de X e Y cuantizadas a ocho bits sobre 2.097.152 muestras. En ambos mapas Z se mantiene positiva. La desviación máxima es de 0,44° en la casa y de 1,79° en los torreones. Falta contrastar los resultados tras la compresión y el sombreado real de Unreal.

En Three.js, [paramento.js](paramento.js) aplica el material por nombre completo. Se puede añadir otro paramento mediante una ficha, una función que genere color y altura y una ficha ligera opcional. La entrada es una UV glTF ya normalizada. [Lectura.json](Lectura.json) comprueba la misma secuencia de texeles que en los PNG al tamaño completo. La opción de 512 × 512 mantiene la escala y simplifica el grano. Los dos materiales requieren conjuntamente 10 MiB de datos de color RGBA y altura a resolución completa o 2,5 MiB en ligero, sin contar niveles de reducción, copias ni coste de generación.

## Repetir las pruebas

Ejecutar desde `Arte/Geometria`. Para revisar la lectura de las fotos hacen falta los JPEG originales completos de Wikimedia Commons, con las huellas de [Lectura.json](../Portal1/Lectura.json). Si se parte de Observacion.json y Hiladas.json entregados, los mapas y las vistas se pueden generar sin esos originales. Se usaron Blender 4.3.2, Node 24, Python, NumPy, Pillow, SciPy y Playwright con Chromium.

```bash
D=Castillo/Materiales
python3 "$D/observacion.py" "$REGIDOR_JPEG" "$CASTILLO_JPEG"
python3 "$D/hiladas.py"
node "$D/mapas.mjs"
python3 "$D/normales.py"
blender -b --factory-startup -t 1 --python-exit-code 1 -P "$D/modelo.py"
python3 "$D/contraste.py"
node "$D/lectura.mjs"
for control in perfil control_uv secciones
do
    python3 "Castillo/$control.py" "$D/Fabrica.glb"
done
blender -b --factory-startup -t 1 --python-exit-code 1 -P "$D/vistas.py"
python3 "$D/medidas.py"
blender -b --factory-startup -t 1 --python-exit-code 1 -P "$D/perspectiva.py"
python3 "$D/contraluz.py"
python3 "$D/aparejo.py" "$REGIDOR_JPEG" "$CASTILLO_JPEG"
python3 "$D/comparar.py"
python3 "$D/prueba_lector.py"
```

Para llevar la comparación en un solo archivo se puede ejecutar `python3 Castillo/Materiales/comparar.py --autonomo /tmp/Regidor_y_torreones.html`. La [prueba del lector](Prueba_lector.json) recorre las seis parejas en las versiones local y autónoma, en ventana de escritorio y de móvil, sin consultar servidores externos.
