# Rendimiento del quinto hito

Las mediciones de la [visita libre](Villa.md) se registran aparte. Esta página conserva las del [quinto hito](https://github.com/vdevazquez/sepul3d/tree/74e47cbfce227f9ff6b97aae701e9efa92e003ba).

**En este servidor la presentación interactiva queda por debajo de 30 fps.** En la prueba web pesan especialmente los píxeles que dibuja el procesador. El controlador de movimiento trabaja a 60 Hz de simulación. En un cuadro lento puede tener que calcular varios pasos y el juego limita a 0,24 s el avance de una iteración de pantalla. En una máquina muy lenta, una marcha de 107,45 s simulados puede durar bastante más.

## Medición sin capturas

Versión jugable **b12390f76c11**. Chromium 156.0.8078.79, WebGL 2 en ANGLE con Mesa llvmpipe LLVM 19.1.7 de 256 bits. Linux x86-64 en máquina virtual con procesador AMD EPYC 9V74, cuota de cuatro núcleos y memoria de 16 GiB. No se encontró dispositivo en /dev/dri. No se ejecutó Blender en estas pasadas. Se reservaron los recursos del proyecto para las mediciones. Es un entorno compartido.

Cada enlace lleva los tiempos individuales, cortes de secuencia, resolución, opciones y datos del navegador. Los tiempos son milisegundos entre cuadros. El porcentaje se calcula sobre las 120 muestras de cada fila. La columna de memoria es el máximo observado del montón de JavaScript en MiB. Los perfiles normal y medio conservan sombras solares y materiales completos. Ahorro usa luz por vértice en materiales compatibles, apaga las sombras solares, conserva las sombras de contacto y reduce a 768 × 432 la imagen bajo una interfaz de 1280 × 720.

| Pasada y resolución interna | fps medios | Mediana | P95 | P99 | Máximo | > 16,67 ms | > 33,33 ms | JS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Azogue · 1920 × 1080](../Pruebas/Rendimiento/H05_1080p_ruta_ventanas.json) | 1,056 | 920,05 | 1.238,3 | 1.377,3 | 1.508,7 | 100 % | 100 % | 290,6 |
| [Subida · 1920 × 1080](../Pruebas/Rendimiento/H05_1080p_subida_ventanas.json) | 1,134 | 836,90 | 1.431,8 | 1.593,2 | 1.616,0 | 100 % | 100 % | 298,7 |
| [Azogue · 1280 × 720](../Pruebas/Rendimiento/H05_medio_ruta_ventanas.json) | 1,781 | 537,40 | 712,7 | 824,0 | 945,5 | 100 % | 100 % | 331,0 |
| [Subida · 1280 × 720](../Pruebas/Rendimiento/H05_medio_subida_ventanas.json) | 1,939 | 463,05 | 863,0 | 994,4 | 1.074,6 | 100 % | 100 % | 345,4 |
| [Azogue · Ahorro](../Pruebas/Rendimiento/H05_ligero_ruta_ventanas.json) | 11,999 | 79,00 | 116,4 | 210,9 | 235,5 | 99,17 % | 99,17 % | 348,8 |
| [Subida · Ahorro](../Pruebas/Rendimiento/H05_ligero_subida_ventanas.json) | 10,349 | 83,50 | 166,7 | 203,1 | 408,1 | 100 % | 100 % | 352,4 |

### Qué se cronometró

[El banco de pruebas](../Pruebas/rendimiento.py) abre una sesión por perfil y espera las 45 mallas. El tiempo desde el lanzamiento del navegador hasta ese punto osciló entre 11,75 y 15,94 s. Incluye el arranque y la inyección local del archivo. La carga se excluye de la tabla. Siguen ocho cuadros de calentamiento, más cuatro al situar cada ventana.

- Seis ventanas de veinte cuadros consecutivos, un paso de 1/60 s por imagen. El trayecto del Azogue se observa desde 0, 14,75, 41,25, 48, 75 y 97,25 s. La Subida desde 0, 27, 51, 80, 113 y 144 s. Se excluye el tiempo de avance hasta cada ventana. Los resultados muestrean esos intervalos. Los recorridos enteros se verifican por separado.
- La media en fps es 1.000 divididos por la media de milisegundos. Los percentiles se obtienen por rango más próximo superior. Con 120 muestras, el percentil 99 es la segunda mayor duración. Los campos de memoria se consultaron cada doce cuadros, al principio y al final. Varían con la recogida de basura y excluyen el resto de procesos.
- El contador de envío de JavaScript incluye simulación, actualización de figuras, preparación de dibujo y las esperas que impone WebGL. Sus medianas son 914,70 y 829,90 ms en 1080p, 532,85 y 458,80 en 720p, y 10,35 y 11,90 en Ahorro, en orden Azogue y Subida. No se puede atribuir todo ese tiempo al control de los personajes.

## Qué cuesta dibujar la entrada de la plaza

En una prueba independiente se avanzaron 885 pasos de 1/60 s hasta el segundo 14,75, siempre a las 09.00 del juego. Se fijaron punto de vista, proyección y escena. Cada condición se midió seis veces y luego otras seis en orden inverso, tras tres cuadros de calentamiento en cada visita. Para esperar al resultado del controlador gráfico se leyó un píxel central al final de cada dibujo. Es una medida síncrona de dibujo y lectura. No es intercambiable con los tiempos entre cuadros.

| Búfer | Material y sol con MSAA | Material y sol sin MSAA | Sin sombra solar con MSAA | Sin sombra solar sin MSAA | Difusa en contexto MSAA | Difusa en contexto sin MSAA |
|---|---:|---:|---:|---:|---:|---:|
| 1920 × 1080 | 1.005,60 | 317,00 | 819,60 | 272,15 | 160,75 | 154,05 |
| 1152 × 648 | 513,35 | 171,30 | 455,60 | 141,35 | 103,30 | 97,85 |
| 768 × 432 | 346,50 | 137,10 | 268,50 | 112,40 | 85,65 | 85,00 |

Medianas en ms. [Con suavizado de bordes MSAA](../Pruebas/Rendimiento/H05_factores.json) y [sin él](../Pruebas/Rendimiento/H05_factores_simple.json). Con material completo y sol, a 1080p se observa una reducción del 68,5 % al desactivar MSAA en este servidor. La pasada de color sigue mostrando 215.494 triángulos en 338 envíos. El modo difuso ya dibuja en una superficie intermedia sin muestreo múltiple cuando el navegador dispone de MSAA. En ese caso añade dos triángulos para presentar la imagen. En este ensayo se fuerza cada tamaño de búfer tras elegir el material para estudiar por separado los dos factores.

La preparación de los primeros 885 pasos, antes de dibujar y sin componer los cuadros intermedios, tardó 233,6 y 219,1 ms en las dos sesiones. Esta observación solo cubre el avance de la prueba y sus cálculos auxiliares. Cada fotograma jugable también hace trabajo de animación, interfaz, sonido, dibujo y presentación.

## Repetición

Tras restaurar el juego y preparar el [entorno](Entorno.md), en Bash desde la raíz del proyecto.

```bash
export MESA=1 ETIQUETA=Repeticion_
for camino in ruta subida
do
  python Pruebas/rendimiento.py 1080p 120 "$camino" --ventanas
  python Pruebas/rendimiento.py medio 120 "$camino" --ventanas
  OPCIONES='?qa=1&ahorro=1' python Pruebas/rendimiento.py ligero 120 "$camino" --ventanas
done
python Pruebas/factores.py --version Repeticion
python Pruebas/factores.py --version Repeticion --sin-msaa
```

Para observar todos los pasos de una ruta a 60 Hz, la opción `--continua` admite un límite mayor que su duración, por ejemplo 6.600 cuadros para `ruta` y 9.000 para `subida`. La cadencia del vídeo exportado se comprueba [con otros instrumentos](../Pruebas/Tomas/LEEME.md).

## Pendiente en el equipo de destino

GPU física, VRAM, tiempo de GPU, memoria total del cliente, control con mando físico, coste en Unreal y tirones de carga en el mapa nativo **sin medir**. Repetir con Unreal Insights y los mapas L_Vacio, L_Recursos, L_PasoLab y L_Subida tras generar los recursos. Conservar las dos pasadas independientes, sin grabación durante la medida. Registrar modelo de equipo, versión del motor, resolución interna, reescalado, sombras, geometría, P95, P99 y cuadros por encima de los presupuestos de 16,67 y 33,33 ms. La prioridad al optimizar es conservar el trazado y la silueta del pueblo.
