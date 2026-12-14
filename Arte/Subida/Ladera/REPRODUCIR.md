# Repetir el estudio del margen

Trabajar desde `Arte/Subida/Ladera` de una copia local. Los mandatos siguientes guardan los resultados en un directorio temporal salvo cuando se indica una ruta distinta. Se probaron con Node 24.22.3, Three.js y esbuild de `PrototipoWeb/package-lock.json`, Python 3.12 con NumPy, SciPy, Pillow, Shapely 2, Matplotlib, laspy con lector LAZ y Playwright, Blender 4.3.2 y un compilador C++17 sobre Linux. Para consultar el proyecto basta con las fichas y los modelos ya entregados.

## Preparación

```sh
export LADERA_TMP="$(mktemp -d)"
export SALIDA="$LADERA_TMP/resultados"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GOMAXPROCS=1
mkdir -p "$SALIDA" "$LADERA_TMP/Indice"
```

### Guardados y activación

El control habitual usa el contenido de `PrototipoWeb/contornos.json`. Para simular la geometría anterior se quitan de ese mismo contenido los registros con identificadores Margen, Curva y Peana, sin tocar el archivo. El banco anterior comprueba la admisibilidad de cada posición antes de procesarla con la geometría actual.

```sh
node banco.mjs
node migrar.mjs --guardar
cmp Partidas.json "$SALIDA/Partidas.json"
node compuestas.mjs --guardar
node reanudar.mjs --guardar
node guardas.mjs --guardar
node activacion.mjs
```

Almacenar fuera del proyecto la salida de una comprobación abreviada con `node migrar.mjs --breve --guardar`. La abreviada no equivale al banco completo. `Partidas.json` proporciona a la prueba independiente de C++ la posición inicial, ambas cotas de apoyo y el estado esperado. `Guardas.json` selecciona puntos con los dos centros libres y al menos un caso de cuerda que interfiere ella sola. La prueba de navegador usa esos diez estados.

Para probar el HTML completo como entrada, indicar el archivo local en el siguiente mandato. El segundo argumento opcional `--chromium` permite cambiar el ejecutable. El programa solo guarda `Produccion.json` junto a los guiones si se añade `--guardar`.

```sh
python produccion.py /ruta/al/juego.html
```

### Cámara e índice de colisión

```sh
for variante in base muro protegida
do
  SALIDA="$LADERA_TMP" SIN_INDICE=1 node camaras.mjs "$variante"
  SALIDA="$LADERA_TMP" SIN_INDICE=1 node camaras.mjs "$variante" --adicional
  SALIDA="$LADERA_TMP/Indice" node camaras.mjs "$variante"
  SALIDA="$LADERA_TMP/Indice" node camaras.mjs "$variante" --adicional
done
python validacion.py
python plano.py
```

En `base` se retiran solo los prismas de Margen y el ajuste de lente. En `muro` se mantienen los prismas con la cámara anterior. En `protegida` se usa la cámara completa. `SIN_INDICE=1` reconstruye en memoria la función de proximidad anterior, sin el descarte por caja. La primera batería y el segundo pase tienen que conservar la traza de movimientos de la actriz y la traza de cámara, además de todas las incidencias. Los tiempos y las sumas del resto de módulos pueden variar con el entorno o la revisión. El plano lee las mediciones registradas en `Validacion.json` y `Rayos.json` de la entrega y los recorridos de la batería anterior. Para registrar una nueva comparación usar los dos informes obtenidos en la misma revisión.

Para comprobar exclusivamente las trazas de la variante activa contra las firmas de la entrega se puede ejecutar lo siguiente. El guion de cámaras conserva el catálogo nativo al detectar la huella de Margen.

```sh
mkdir -p "$LADERA_TMP/Integrada"
SALIDA="$LADERA_TMP/Integrada" node camaras.mjs protegida
SALIDA="$LADERA_TMP/Integrada" node camaras.mjs protegida --adicional
node integrada.mjs --guardar
```

El ensayo de marcha con y sin los cinco fragmentos de tabica se repite mediante `node perfil.mjs`. Este mandato escribe `Marcha.json` y `Marcha.json.gz` en la carpeta del estudio. Deja los resultados anteriores de `Tabicas` intactos. Para repetir el apoyo de S 77,25 m desde el plano anterior, usar `node paralela.mjs --guardar`.

### Patrón de hojas y reaperturas

```sh
node geometria.mjs > "$LADERA_TMP/Follaje.tmp.json"
node ../Frentes/Bordes/Copas/geometria.mjs Curva > "$LADERA_TMP/Cierre.tmp.json"
python eje_copas.py
python envolvente.py
cmp Techo.json "$SALIDA/Techo.json"
blender --background --factory-startup -t 1 --python-exit-code 1 --python margen_blender.py
export MURO_GLB="$SALIDA/Margen_ensayo.glb"
blender --background --factory-startup -t 1 --python-exit-code 1 --python verificar_margen.py
blender --background --factory-startup -t 1 --python-exit-code 1 --python follaje.py
blender --background --factory-startup -t 1 --python-exit-code 1 --python verificar_copas.py
```

La copia de Blender del murete incluye el apoyo de terreno y las tres vistas del estudio. Solo se exporta la pieza. El ramaje reutiliza los métodos de material y calado de `Frentes/Bordes/Copas/Curva/intercambio.py`. Los nombres de la colección y de las tres mallas comienzan por «Ramaje Margen». El archivo de intercambio es `RamajeMargen_UE.glb`. Las sumas de Blender recién guardado pueden diferir por metadatos. La verificación compara coordenadas, máscara y geometría.

### Capturas locales

Después de calcular las trazas de cámara y exportar el murete, ejecutar los siguientes mandatos. El guion usa un Chromium local en `/usr/bin/chromium`. Playwright responde en memoria al único URL de prueba y deniega las demás solicitudes.

```sh
node volcado.mjs
DESTINO="$SALIDA/Vistas" ANCHO=1280 SIMPLIFICAR=1 \
VISTAS="P73 P77 P81 P85 P83 V83 G79 G81 G85" python vistas_ladera.py
```

El registro `Capturas/Lectura.json` incluye doce tomas. Las cinco de P77 y P81 acompañan al proyecto. El resto se puede regenerar con el mandato anterior. Las parejas P77 y P81 conservan posición, luz, rumbo, lente y hora entre variantes. El modo Original oculta solo los cambios del estudio y muestra la máscara anterior de ES01. El modo Margen conserva el nuevo firme y el muro, sin la vegetación del último tramo. Conjunto muestra las tres capas. Los giros reproducen las cámaras registradas. Las vistas no se corrigen ni se componen después de la lectura del lienzo. Para medir solo los contactos sin navegador basta la prueba de rayos.

El [comparador](Comparar.html) abre las cinco vistas de la carpeta Capturas directamente. Para reunirlas en un solo archivo con el plano de resultados se puede ejecutar `python portatil.py "$SALIDA/Comparar_Margen.html"`.

### Fuentes de vuelo y contraste de rayos

Definir `LAZ25` y `LAZ18` con rutas absolutas locales a los archivos de los dos bloques referidos en [la ficha de fuentes](LEEME.md). En `ORTOS` indicar la carpeta de los tres recortes históricos `map_PNOA2014.png`, `map_PNOA2017.png` y `map_PNOA2020.png` utilizados en `Tabicas/Ortogonal.json`. Se verifica la suma de cada archivo. El estudio no publica estas nubes ni los tres recortes antiguos.

```sh
python vuelos.py
python apoyo.py
cmp Alineacion.json "$SALIDA/Alineacion.json"
cmp prismas_ladera.json "$SALIDA/prismas_ladera.json"
cmp ES01_ladera.json "$SALIDA/ES01_ladera.json"
python ramaje.py
cmp Ramaje.json "$SALIDA/Ramaje.json"
g++ -std=c++17 -O3 -fPIC -shared cruce.cpp -o "$LADERA_TMP/inter.tmp.so"
python proteccion.py
```

Las comparaciones de ajuste y redondeo presuponen las mismas versiones de NumPy, SciPy, Shapely y GEOS. `apoyo.py` parte de `Frentes/Bordes/Pavimento/Firme_estudio.json`, la máscara anterior intacta. La estimación no se alimenta de sus cambios posteriores. `ramaje.py` usa la geometría de entrega, por lo que la comprobación de las tres sumas previas importa al contrastar la reproducción. El ensayo de rayos necesita la malla de hojas extraída antes y el registro de cámaras. Si se omiten las trazas se limita a contrastar porosidad, gálibos y fachadas.

