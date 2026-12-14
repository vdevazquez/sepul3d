# El ramal al dar la vuelta con S2

[Comparar las vistas](Ramal.html) · [Registro a 30 y 60 Hz](Control.json) · [Posiciones y rayos de cámara](Encuadres.json) · [Maniobras de flanco](../LEEME.md)

Al rodear a la mula, el tramo recto entre la mano izquierda y la anilla podía atravesar la saya y el saco. En la versión U, incorporada a H05, la cuerda se apoya en volúmenes que siguen el movimiento de las articulaciones, la carga y el aparejo. Al acercarse a una pared, Elvira recoge el antebrazo. Al soltar el ramal se conserva la forma del cabo, se quita el nudo interno que menos acorta la línea y los nueve tramos libres caen por gravedad. Se mantienen los diez tramos de dibujo de la versión anterior, el número de triángulos y el estado de la misión.

## Qué cambia en pantalla

Con la partida 05 de plano 8, al volver hacia el Trigo con S2, el animal pasa por detrás de Elvira. Se conserva el encuadre en tercera persona y se comparan dos dibujos del mismo instante. La [cámara](Encuadres.json) incluye posición de origen EPSG 25830, matrices de Three.js, vector de visión y proyección. Las tomas se numeran por tic de física a 60 Hz, con imagen cada dos tics.

| Tic | Situación | Píxeles del ramal anterior | Píxeles de U en la prueba AP2 |
|---:|---|---:|---:|
| 66 | Acercamiento | [332](CalleU/s2_0066_A.jpg) | [657](CalleU/s2_0066_B.jpg) |
| 176 | Giro con el saco entre ambos | [1.060](CalleU/s2_0176_A.jpg) | [1.818](CalleU/s2_0176_B.jpg) |
| 282 | La mula vuelve al paso | [215](CalleU/s2_0282_A.jpg) | [523](CalleU/s2_0282_B.jpg) |

La captura de cada lado se contrasta con otro dibujo idéntico ocultando los tramos de cuerda. El píxel cuenta si cambia 12 unidades o más en un canal RGB. Son píxeles del búfer WebGL de 1280 × 720 antes de comprimir el JPEG. Se comprueban posiciones de ambos personajes, ojo de cámara, mano, anilla, tramos y seis matrices de apoyo. A cada lado solo se aplican los giros de manga, antebrazo y la línea de cuerda correspondientes.

La [variante intermedia P](CalleP/s2_0176_B.jpg) dejaba una inflexión que parecía sostenerse en el aire. En ese instante el cambio de dirección en el primer nudo bajó de 42,51° a 0,45° y en el segundo de 19,51° a 15,83°. [CalleP](CalleP/Registro.json) contiene también cuatro pruebas al retroceder, tres al soltar y retomar y una junto al muro. La prueba AP2 parte de la versión anterior y coloca las poses alternativas. La prueba [H05](CalleH05/Registro.json) parte de U ya compilada y reconstruye la anterior para la comparación. En ambas series A es la postura anterior y B es la candidata. Los seis JPEG de H05 coinciden byte por byte con las capturas de U en AP2. Se contrastaron los controles del [comparador](Vista.json) a 1.330, 1.024, 767 y 375 píxeles de ancho.

## Controles de contacto

El conteo es por cuadro con al menos una intersección del **eje** de un tramo con los triángulos animados de Elvira o la mula. Un mismo cuadro puede incluir varios contactos. Se descarta el acople con la anilla hasta 57 mm y la zona de agarre de la mano hasta 82 mm mientras está atada. Para las paredes se cruza el eje con las aristas de colisión a su altura. Para el suelo se descuenta un radio de 12 mm y se evalúan los extremos, los cruces con aristas de la malla y muestras separadas por un máximo de 1 cm. Las medidas de eje no garantizan hueco para el diámetro en todo el recorrido.

La física y la cámara avanzan siempre a 60 Hz. Se repite cada guion completo con dibujo a 30 y a 60 Hz. A 30 Hz se dibujan solo las parejas completas de tics de cada guion. Los denominadores incluyen los cuadros sin cuerda en pantalla. La columna «Con cuerda» permite medir la fracción respecto a los visibles.

| Dibujo | Maniobra | Cuadros | Con cuerda | Antes | U | U contra muro | U bajo suelo |
|---|---|---:|---:|---:|---:|---:|---:|
| 30 Hz | Marcha, toma y retroceso | 4.216 | 3.949 | 972 | 1 | 0 | 0 |
| 30 Hz | Giros cerrados | 1.239 | 953 | 500 | 28 | 0 | 0 |
| 30 Hz | Presión junto a muros | 6.400 | 5.796 | 3.189 | **1.040** | 59 | 93 |
| 60 Hz | Marcha, toma y retroceso | 8.433 | 7.898 | 1.939 | 3 | 0 | 0 |
| 60 Hz | Giros cerrados | 2.480 | 1.907 | 997 | 55 | 0 | 0 |
| 60 Hz | Presión junto a muros | 12.816 | 11.610 | 6.395 | **2.215** | 130 | 208 |

**Marcha.** Son ocho secuencias de [guiones.mjs](../guiones.mjs). Incluyen la conducción normal, la vuelta de S2, la espera, un giro de cámara con suelta y nueva toma, el acercamiento, la marcha atrás y el Azogue en ambos sentidos. El único cruce a 30 Hz y los tres a 60 Hz corresponden a S2 y a la palma o los dedos de la mano izquierda. La distancia máxima al anclaje es 82,28 y 82,58 mm, respectivamente.

**Giros cerrados.** Las tres secuencias restantes obligan a rodear al animal, invertir el rumbo o retroceder a mitad de la conducción asistida. Los cruces se concentran en la saya y en el otro brazo. En los once guiones combinados pasan de 1.472 a 29 en 5.455 cuadros a 30 Hz y de 2.936 a 58 en 10.913 cuadros a 60 Hz. Los dos últimos recuentos equivalen al 0,592 % de los cuadros visibles, sin cruce con la mula, el suelo o las paredes. Las 13 órdenes se aceptan.

**Presión extrema.** El control independiente de [16 rincones y dos maniobras por punto](../Lugares.json) da 1.040 de 6.400 cuadros a 30 Hz y 2.215 de 12.816 a 60 Hz. Sobre las muestras con cuerda visible son el 17,94 % y el 19,08 %. La postura de mano cruza la pared en 335 cuadros de la referencia a 30 Hz y en cero con U. La mayor parte de los contactos con el suelo aparece en los dos casos del [desnivel junto al 0571](../Talud/Perfil.html), donde los extremos llegan a ocupar niveles distintos. Se aceptan 31 órdenes y se rechaza una retoma en peldaños, conforme al [control específico](../Peldaños/Escalera.json).

## Continuidad y límites

Se compararon 12.804 matrices a 30 Hz y 25.626 a 60 Hz, agrupando los cuatro cascos y las dos botas. Coinciden sus firmas en siete secuencias. Las 41 verificaciones de pausa de cada frecuencia repiten la postura sin avance lógico ni deriva. La mayor distancia numérica entre cabos que deben coincidir queda por debajo de 10⁻¹⁰ m.

La forma se calcula en el dibujo. El trazado anterior influye en el siguiente y la frecuencia afecta al resultado, en especial al apretar contra una pared. Hay giros bruscos y cruces residuales en las maniobras extremas. En los once guiones, el máximo desplazamiento de un nudo descontando el movimiento de los dos extremos aumenta de 4,47 a 8,75 cm por cuadro a 30 Hz y de 2,30 a 4,52 cm a 60 Hz. El tramo sostenido puede variar de longitud. No se transmite fuerza al animal, ni se conserva la forma instantánea del ramal en una partida guardada. Las medidas de frecuencia son pasos fijos de simulación, no rendimientos de GPU.

## Repetición

Desde `Pruebas/Figuras`, con Node 24, Three.js y Python. `control.py` verifica las firmas y reconstruye el resumen desde los JSON entregados. La partida utilizada es [05 de plano 8](../Peldaños/05.json), SHA-256 que comienza por `dacc6c00`. La variante U se genera desde la [anterior](../../../Carga/ramal.mjs) y los fragmentos locales. La función de giro del motor se mantiene idéntica al comparar A con B.

```bash
set -e
d=Continuidad/Hilo/Flanco/Cordon
python -B "$d/control.py"
env ENSAYO=U python -B "$d/preparar.py"
env DIBUJO=30 bash "$d/repetir.sh"
env DIBUJO=60 ACTIVO=1 bash "$d/repetir.sh"
python -B "$d/control.py"
```

La opción `ACTIVO=1` verifica la firma del ramal de producción antes de repetir la prueba. Si se ha pasado a una revisión posterior, se omite para utilizar las copias del banco. En ese caso se puede reconstruir también la versión exacta de `figuras.js` con los dos scripts indicados en [Flanco](../LEEME.md) y pasar `FIGURAS=/tmp/figurasRemiendo.js`. La comparación del navegador H05 se obtiene así, con una copia del HTML de esa entrega, Chromium con WebGL2 y Playwright.

```bash
env JUEGO=/tmp/JuegoH05.html MESA=1 LP_NUM_THREADS=1 \
    POSES=Poses05.json ALTERNATIVA=U SERIE=CalleH05 INVERTIR=1 \
    TOMAS='{"s2":[66,176,282]}' python -B "$d/calle.py"
python -B "$d/ver.py"
```

El ensayo gráfico usa la interfaz de diagnóstico local de la página. El comparador entregado abre directamente dentro del árbol de archivos sin ejecutar Python ni usar la red.
