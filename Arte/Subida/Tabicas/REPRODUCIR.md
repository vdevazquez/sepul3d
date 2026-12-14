# Cómo repetir la prueba

Usar una copia del proyecto respetando la estructura de carpetas. Los programas de cálculo escriben en su propia carpeta y pueden sustituir archivos de la copia. La malla de producción depende de `Visible.json`. Todos los comandos parten de `Arte/Subida/Tabicas`.

## Regenerar los puntos y la malla

La prueba usa Python 3.12, NumPy, SciPy, Shapely 2 con triangulación restringida y Pillow. Las fuentes numéricas locales están en [Planeamiento](../Planeamiento/) y [Pavimento](../Frentes/Bordes/Pavimento/). `datos.py` comprueba las huellas de `Suelo.csv.gz` y `Claridad.csv.gz`. `malla.py` verifica la del perfil integrado, 567e74d713e916ee645775e0206f2b08818eaf2b73ae28ecc2cf3a914f381d1a.

```sh
export OPENBLAS_NUM_THREADS=1
export RAYON_NUM_THREADS=1
python -B modelo.py
python -B respaldo.py
python -B ortos.py
python -B malla.py
python -B distancias.py
python -B series.py
```

La opción de malla empleada por defecto es `{"regular":1.0,"trans":0.24}`. La variable `MALLA` permite ensayar otras opciones en una copia. La SHA-256 de la salida elegida es 279fbe488d0214aeef5b6b7fdebd7abe597aadd03e78cdeb46bf1689ae3349c1. Las huellas de las fuentes y el control del perímetro están en [Prueba_visible.json](Prueba_visible.json). Las cifras de `Series_prueba.json` se comparan por geometría, el tiempo de ejecución depende del equipo.

**Contrastes externos.** Para repetir la lectura de los vuelos de 2018, indicar en `LAZ18` la ruta del [bloque original 436-4574](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10302473) y disponer de laspy con soporte LAZ. La huella esperada es 459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900. Para repetir el contraste de la perspectiva, asignar a `FOTO30` la copia de 960 × 1440 identificada en la fila 30 de [Fuentes.csv](../Frentes/Bordes/Pavimento/OpticaPuertas/Fuentes.csv). Se comprueba el SHA-256 del fichero. El cálculo utiliza las lecturas anotadas en `pelayo.py` y las cámaras de OpticaPuertas.

```sh
python -B dos_fechas.py
python -B pelayo.py
python -B controles.py
```

El cotejo se ha repetido a partir del vuelo de 2018, las tablas locales y la copia de la foto. Coinciden byte a byte `Respaldo.json`, `Ortogonal.json`, `Visible.json`, `Prueba_visible.json`, `Distancias.json`, `Fechas_2018.json`, `Orientacion_base.json` y `Camara_con_banda.json`. El LAZ de 2018 y la imagen original se mantienen fuera del estudio.

## Blender

```sh
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python taller.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python reabrir.py
```

El taller lee `RGB.png`, `Altura.png` y `Texturas.json` del pavimento, las cotas del perfil y los índices de los retornos contrastados. La segunda orden importa el GLB y comprueba posiciones y UV. Si existe el estudio de poniente, también se comprueba su pieza C y se actualiza allí el JSON de reapertura.

## Motor e interpolación

Usar Node 24 con las dependencias declaradas en `PrototipoWeb`. La carga nativa no modifica los archivos del juego.

```sh
node selector.mjs
node rayos.mjs
node caminar.mjs
INTEGRADO=1 APOYO=sombra node medir_apoyo.mjs
INTEGRADO=1 APOYO=intacto node --import ./continuo.mjs medir_apoyo.mjs
for prueba in visible intacto forzar
do
  CAPA="$prueba" INTEGRADO=1 node --import ./enlazar.mjs faces.mjs || exit 1
done
```

`selector.mjs` carga el motor sin parche en cuatro contextos aislados. `caminar.mjs` compara filas completas de los mismos recorridos con y sin el selector. Cada ejecución comprueba que las fuentes no hayan cambiado durante la prueba. `medir_apoyo.mjs` utiliza los zapatos de Elvira del motor, el cálculo de pisadas y la sombra. `RASTRO=1` guarda también el detalle de cada postura.

Los controles negativos y alternativas anteriores pueden repetirse por separado. `APOYO=simple` mantiene las botas sobre el perfil anterior y cambia el dibujo. `raiz` eleva todo el cuerpo al pisar cada canto. `completo` separa los pies de la altura de raíz y conserva la sombra inicial. `sombra` reproduce el montaje definitivo. Para estos casos se ejecuta, por ejemplo, `APOYO=simple node --import ./carga.mjs medir_apoyo.mjs`. En el programa de prueba actualizado la última muestra aislada de la vista de talón utiliza el rumbo diagonal exacto de la captura. Las pruebas iniciales, salvo `sombra`, la calcularon paralela al eje. Esa variación cambia los valores de la fila `muestra`, sin modificar los resúmenes de la prueba nativa del perfil continuo.

## Capturas, comparador y copia portátil

[Comparar.html](Comparar.html) abre las capturas enlazadas, sin descargar datos. El generador de la versión portátil conserva los PNG íntegros y selecciona las primeras parejas que caben en 9 900 000 bytes. La copia probada contiene cinco parejas y un único HTML dentro del ZIP. Para comprobar el resultado local se usa Playwright y Chromium. La variable `CHROMIUM` permite indicar el ejecutable. Se comprueban los mismos bytes en memoria, con el resto de las peticiones bloqueadas.

```sh
python -B comparar.py
python -B visor.py --zip "$DIRECTORIO_PROPIO/Sepulveda_Subida.zip"
python -B validar_visor.py "$DIRECTORIO_PROPIO/Sepulveda_Subida.zip"
```

Para repetir la obtención de capturas con el motor actual, usar `DESTINO` apuntando a un directorio existente de trabajo separado. El volcado es de inspección. Mantiene las capas numéricas sin empaquetar y añade una consulta de altura para las poses. Cada GLB se recompone por el mismo orden de columnas del juego. `vistas_apoyo.py` usa una ruta simulada en memoria, sin servidor ni conexiones de red. Las parejas originales enlazadas no se sustituyen si se indica un destino diferente.

```sh
export DESTINO="$DIRECTORIO_PROPIO/contraste"
mkdir -p "$DESTINO"
node volcado_sombra.mjs
python -B vistas_apoyo.py
```

Los informes de dibujo corresponden a Chromium 156 y al dispositivo SwiftShader por software. La cámara de inspección y el recorrido guiado se especifican en `vista.js`. Los tiempos de cuadro son orientativos. Las mediciones de la simulación del proyecto se realizan por separado.

Una vez obtenidas las 14 imágenes en el destino separado, `python -B cotejar_h06.py "$DESTINO"` las compara con las 14 capturas del ensayo de partida. El informe conserva los hashes y registra incluso las diferencias de un solo píxel.
