# Reproducción del frente de poniente

Trabajar en una copia del proyecto, dentro de esta carpeta. Cada generador sustituye su salida. `integrar.py` parte del estudio de conjunto ya incluido, por lo que basta este comando para regenerar la selección H06 en Blender 4.3.2. La reapertura y el contraste con el GLB se realizan en el mismo proceso.

```sh
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python integrar.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python encuadre_h06.py
```

## Entradas para reconstruir las mediciones

Las fuentes en bruto se consultan en rutas locales y no se incluyen en esta carpeta. Utilizar Python 3.11 o superior con NumPy, SciPy, Pillow y laspy con soporte LAZ. `FOTOS_PONIENTE` designa el directorio con los dos archivos íntegros de Wikimedia bajo sus títulos originales, filas 17 y 19 de [Fuentes.csv](../Frentes/Bordes/Pavimento/OpticaPuertas/Fuentes.csv). Se contrasta la huella SHA-256 antes de muestrear. Las calibraciones y el primer estudio tridimensional se leen de la misma carpeta OpticaPuertas.

* `LAZ25` es el [bloque 437-4573 del vuelo de 2025](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462).
* `LAZ18` es el [bloque 436-4574 de la segunda cobertura](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10302473).
* `NUBE25` es una ruta propia de escritura con extensión .npy, preferiblemente en un directorio de trabajo separado. Se comprueba la huella del LAZ durante la extracción. El fichero auxiliar se utiliza únicamente para el cálculo local.

```sh
export OPENBLAS_NUM_THREADS=1
export RAYON_NUM_THREADS=1
python -B ../Frentes/Bordes/Pavimento/extraer_ampliado.py "$LAZ25" "$NUBE25"
python -B bandas_h.py
python -B escala.py
python -B barrotes.py
python -B cruce.py
python -B anclajes.py
python -B vertical_o.py
python -B anclaje_control.py
python -B contacto_o.py
python -B datos_poniente.py
python -B fachada_o.py
```

Las ventanas de lectura son manuales. `bandas_h.py` ajusta cuatro rectas de máximo contraste horizontal con pérdida de Cauchy. `escala.py` compara la trama por encima y debajo del remate y registra el efecto de variar su profundidad en `escalas.json`. `barrotes.py`, `cruce.py` y `anclajes.py` separan los máximos interiores de los bordes del hueco, cruzan los rayos y caracterizan las interrupciones de las bandas.

`vertical_o.py` guarda en `vertical_o.json` los cuatro emparejamientos y las 14 calibraciones. `anclaje_control.py` estudia la proyección de pulsos múltiples y `contacto_o.py` consulta directamente ambos LAZ. `datos_poniente.py` prepara la geometría de las pruebas A y B. `fachada_o.py` comprueba la profundidad por pulsos de fachada. La repetición en un directorio separado reprodujo byte a byte las cuatro salidas numéricas de cálculo.

## Regeneración de las pruebas de Blender

```sh
for etapa in poniente_blender.py reabrir.py renderizar.py poniente_conjunto.py encuadre.py integrar.py encuadre_h06.py
do
  blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python "$etapa" || exit 1
done
```

El archivo incluido `Poniente_cierre.blend` procede de la primera generación de A y B. Para repetir el renderizado se desactiva la eliminación de ruido en Cycles porque la instalación de ensayo carece de ese módulo. Las escenas guardadas de nuevo en otro entorno pueden variar de huella por metadatos, versión y configuración. Revisar el número de caras y la distancia de reimportación en los controles de cada ejecución. La comprobación independiente del GLB C se incluye en [Tabicas/reabrir.py](../Tabicas/reabrir.py) y requiere conservar la estructura de carpetas.
