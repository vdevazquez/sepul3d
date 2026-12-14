# Repetir las mediciones de la escalera alta

Trabajar desde `Arte/Subida/Recta`. Los mandatos siguientes escriben en un directorio temporal. La entrega conserva los resultados de partida. Para comparar con otra revisión conviene usar una segunda carpeta temporal.

Se usaron Linux, Python 3.12 con NumPy, SciPy, Pillow, Matplotlib, Shapely 2, laspy con lector LAZ, ezc3d 1.6.3 y Playwright, Node 24.22.3, Three.js y esbuild de `PrototipoWeb/package-lock.json`, Blender 4.3.2 y Chromium 156. La prueba necesita las dependencias de la carpeta web ya instaladas. Para leer el informe y abrir el archivo de Blender bastan los resultados distribuidos.

```sh
export RECTA_OUT="$(mktemp -d)"
export LADERA_TMP="$RECTA_OUT/vuelos"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GOMAXPROCS=1
mkdir -p "$LADERA_TMP"
```

## Modelos y vistas con las mediciones distribuidas

El archivo de Blender se genera desde las mediciones de esta carpeta y la malla de terreno del proyecto. Se exportan seis GLB. El segundo mandato verifica las cámaras y coteja los seis modelos de Blender con sus GLB reimportados. El tercero carga la escena común en memoria y modifica copias de las mallas. Guarda únicamente las imágenes de las cámaras indicadas en `$RECTA_OUT/Capturas`. Los nombres de los sectores y objetos de la escena se verifican antes del renderizado.

```sh
blender -b --factory-startup -t 1 --python-exit-code 4 -P estudio_blender.py
blender -b --factory-startup -t 1 --python-exit-code 4 -P reabrir.py
MUESTRAS=9 PORCENTAJE=65 blender -b ../../Geometria/Estudio_Sepulveda.blend -t 1 \
  --python-exit-code 4 -P render_recta.py -- R04_PICO R03_PICO R01_N10 C106_N10
```

La primera parte de una clave es la cámara y la segunda es el conjunto visible. Se admiten BASE, N09, N10, N11, PANO y PICO. PANO muestra el paño sin el remate esférico y PICO lo añade. La reapertura en otra versión de Blender puede cambiar las sumas por variaciones de exportación. Las dimensiones, los totales de triángulos y los controles en `Taller.json` permiten cotejar la entrega. Para reutilizar los GLB distribuidos se puede pasar directamente al HTML sin exportar de nuevo.

```sh
node montar.mjs
RESUMEN=1 ANCHO=680 LP_NUM_THREADS=1 python vistas_recta.py
```

Se abre `$RECTA_OUT/El_Salvador.html` directamente en un navegador con WebGL 2. La prueba automática entrega el contenido en memoria y deniega el resto de solicitudes. `CHROMIUM` acepta la ruta local del ejecutable. En la prueba sin antialias se obtienen ocho vistas, las pulsaciones de botones, teclado, cambio de sentido, pausa y tres tamaños de página. Para la serie completa de veinte vistas ejecutar `ANCHO=1152 python vistas_recta.py` en otra carpeta de salida. `MSAA=1` solicita multisampling. La entrega contiene las ocho vistas de la prueba final y cuatro imágenes separadas de Blender.

Las instrucciones de la comparación de cuerpo entero sobre la pendiente y sobre diez módulos se encuentran en [Cuerpo.md](Cuerpo.md).

## Ensayo de simulación y control de cámara

`congelar.py` copia a un directorio nuevo las dependencias de los módulos del juego para poder contrastar dos soluciones sobre la misma base, incluso mientras se trabaja en otras áreas del proyecto. El destino debe quedar fuera del proyecto. Las bibliotecas instaladas en node_modules se comparten mediante un enlace y no se modifican. Para registrar una revisión nueva se usa la variable `S` dentro del grupo entre paréntesis. De este modo los cálculos de Blender, la preparación del visor y las mediciones de suelo conservan su propio origen.

```sh
python congelar.py "$RECTA_OUT/base"
(
  export S="$RECTA_OUT/base/Arte/Subida"
  node andar.mjs --guardar
  node prueba_api.mjs --guardar
  node botas.mjs --guardar
  node cadencia.mjs --guardar
  node impulsos.mjs --guardar
  ENFOQUE='{}' node impulsos.mjs --guardar
  node comparar_camara.mjs --completo --guardar
  node comparar_camara.mjs --adicional --guardar
)
```

El [inventario de la copia de referencia](Suma_ensayo.json) contiene las sumas de los módulos de simulación de la revisión probada. `andar.mjs` detiene el registro si los archivos que consulta cambian durante la ejecución. El visor y algunas pruebas de diagnóstico anteriores se hicieron en la revisión previa. Cada control incluye su identificación. Para comparar dos versiones del motor conviene mantener iguales las medidas, el perfil y las mallas de la escalera.

La batería de cámara guarda las estadísticas de cada recorrido y grupo en `Giros_recta.json` y `Giros_adicionales.json`. La opción `--detalle` escribe además las posiciones de cada paso en un archivo GZip. La prueba adicional usa la semilla 4765. Los parámetros opcionales de `enfoque.mjs` se pueden pasar a `comparar_camara.mjs` en el objeto JSON de `ENFOQUE`. El controlador se cambia en memoria. Las comparaciones conservan la misma posición y orientación del personaje.

`botas.mjs` y `cadencia.mjs` prueban la figura del visor y el soporte a través del punto de entrada de la revisión registrada. El control central adicional requiere la versión que incorpora `locomocion.js` y la llamada `suelo.escalera`, identificada por sus sumas en [Enlace.json](Enlace.json). En esa revisión usar `node cadencia.mjs --enlace --guardar`. Esta última prueba no inserta el solucionador del visor en la figura. Pasa el perfil de gradas directamente a la versión que admite la nueva interfaz.

## Fuentes de vuelo y observaciones fotográficas

Definir `LAZ25` y `LAZ18` con las dos rutas absolutas locales citadas en [Ladera](../Ladera/LEEME.md). `ZIP_CP` apunta al paquete de parcelas del municipio 40227 citado en [la medición de desembarco](../medicion_desembarco.json). `FOTO30_ORIGINAL` y `FOTO4_ORIGINAL` apuntan a los archivos originales de las dos fotografías enlazadas en [la ficha](LEEME.md). Las direcciones, dimensiones y sumas están en [Trazos.json](Trazos.json). Se comprueba cada fuente antes de medir. Los LAZ, las fotos completas y el paquete CP quedan fuera de la entrega.

```sh
python ../Ladera/vuelos.py
python perfil.py
python terraza.py
python jardin.py
python apoyo_jardin.py
python canto.py
python foto.py
python perspectiva.py
python doble.py
python plano.py
```

Si ya existen `campos25.npy` y `campos18.npy` obtenidos por el mismo recorte, se puede indicar esa carpeta en `LADERA_TMP` y omitir el primer mandato. Para comprobar solo la perspectiva bastan las mediciones ya distribuidas y los mandatos `python perspectiva.py` y `python doble.py`. El guion del informe usa las dos nubes. Las cifras de mínimos y redondeos pueden variar con las versiones de las bibliotecas científicas.

## Referencias de apoyo y flexión

El [procedimiento de movimiento](../../../Pruebas/Movimiento/LEEME.md) describe la lectura de la base CMU. Se necesita una carpeta de trabajo `CMU` con los originales ASF de 83 y 143 y los archivos AMC y C3D de las tomas 83_27, 83_35 y 143_17. La ruta debe ser absoluta. Las sumas están en [Pasos_CMU.json](Pasos_CMU.json).

```sh
python ../../../Pruebas/Movimiento/cinematica.py "$CMU" --solo 83_27 83_35 143_17
python tomar_pasos.py --probar
python tomar_pasos.py
```

El segundo mandato muestra todas las estancias de los pies antes de seleccionar las subidas. El tercero compara las mediciones de posición, frecuencia, ángulos y velocidades. La salida contiene cifras agregadas. Los datos originales y los archivos NPZ se conservan únicamente en la carpeta de trabajo.

