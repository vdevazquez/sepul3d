# La costura, el rastro y la cabeza de la mula

[Primera llegada](Vista/tercera_espera_164_HUD.jpg) · [Rótulo corregido](Rotulo/tercera_espera_164_HUD.jpg) · [Costura de cerca](Costura/Calle/seguir_562_despues.jpg) · [Ensayo de giro](Flanco/LEEME.md) · [Ramal en mano](Flanco/Cordon/LEEME.md)

El animal entra desde Los Fueros. Unos granos caen del remiendo y dejan una pista en la calzada. Los dos sacos de la misión siguen en el corral, disponibles para cargarlos más tarde. Los registros distinguen el remiendo del aparejo y los sacos S1 y S2.

## El acercamiento

El primer banco cubre 12 segundos de juego, con un paso de física y cámara por tic de 1/60 s y una muestra de dibujo cada dos tics. Se comparan la vista de tercera persona, la suave, la primera persona y su modo suave. El control de profundidad entre Elvira y la mula usa los triángulos de las figuras y una rejilla de 640 × 360. Aísla la interposición entre ambas, sin contar pantalla, rótulos u oclusiones del resto de edificios.

1. [Guion](Guion/Resumen.json) conserva 16 recorridos de espera, marcha, carrera y retoma. Con el acercamiento frontal, la mula tapaba por completo la proyección de cabeza y tocado de Elvira en tercera persona durante varios intervalos a partir del tic 562. En primera se ocultaba pese a seguir en campo durante 88 muestras de cada modo.
2. [Cápsula](Capsula/Resumen.json) y [ramal flojo](RamalFlojo/Resumen.json) repiten el acercamiento con las cuatro cámaras. Ahora las cuatro series pasan sin ocultación de la mula en campo y sin interposición sobre la cabeza de Elvira en tercera. La toma se intenta en el tic 480 y la suelta en el 612.
3. [El perfil](Perfil.json) recoge alturas y alcances del cuello, la testera y las orejas en siete situaciones de reposo, paso y carga. En las nueve maniobras de [AN7](AN7/Maniobras.json) y [AN8](AN8/Maniobras.json), los vértices de esas partes mantuvieron al menos 11,85 y 11,27 cm en planta respecto al disco de Elvira. Es una medida de vértices. Para las caras completas y la anchura de los sacos se añadió el [control de flanco](Flanco/LEEME.md).

## Ver la pista

[Vista](Vista/tomas.json) contiene 23 tomas de AN6 y [Rotulo](Rotulo/tomas.json) ocho de AN8. Los píxeles se cuentan en WebGL a 1280 × 720 con el mundo detenido, dibujando la misma vista con y sin el grupo de granos. Las cajas de texto y el rectángulo que contiene el trazo de anclaje se prueban aparte. Una caja puede incluir espacio transparente.

* En AN6 el rótulo del trigo cubría los ocho píxeles de grano en vuelo del tic 164. A los 350 tapaba 11 de 44 píxeles de suelo.
* En AN8 los 318 píxeles de grano en vuelo de las seis vistas medibles quedan fuera tanto de las etiquetas como de la caja del anclaje. Se conserva la pista del suelo. En tercera el rótulo todavía cubre 10 de 89 píxeles de grano caído en el tic 448 y en primera 8 de 247 en el 456. La caja del trazo alcanza también algunos píxeles del suelo.
* [Costura en la calle](Costura/Calle/Registro.json) conserva cinco comparaciones de AN9. Con **V** al principio, flecha derecha desde el tic 512 hasta el 547 y flecha abajo entre el 512 y el 530, se siguen a la vez el remiendo y el trigo. La vista del tic 562 da 654 píxeles de cambio por el remiendo y 325 por los granos en el aire. Si la mirada permanece fija en primera persona, el animal ya ha salido de campo en ese instante.

## Exportación del remiendo

El hilo y las puntadas siguen la matriz del lomo. La salida del grano se fija en el aparejo con origen local (0,353, 1,130, 0,255) m. La [verificación geométrica](Costura/Control.json) conserva los 4.479 vértices y 6.096 triángulos anteriores, incluidas posiciones, normales, color e índices. El remiendo añade 118 vértices, 136 triángulos y una malla visible. La mula completa tiene 4.597 vértices y 6.232 triángulos. El rango 18 de [la exportación](../../GLB/mula.glb) repite la transformación del primero en las 32 claves de [su ciclo](../../GLB/mula.json). En los 1.800 tics del ensayo, las 37.800 matrices anteriores, el agarre y todos los apoyos dan la misma firma.

La pieza es una interpretación narrativa original. La salida de semillas y la simulación del hilo no constituyen una reconstrucción de un aparejo histórico documentado.

## Repetición

Desde `Pruebas/Figuras`. Se requieren Node 24, Three.js y Python. Las reconstrucciones usan solo copias en el directorio temporal. `resumen.py` comprueba firmas de fuentes y de cada toma guardada.

```bash
set -e
d=Continuidad/Hilo
python -B "$d/resumen.py" Guion Capsula RamalFlojo Vista Rotulo
python -B Continuidad/Carpo/preparar.py
python -B "$d/Costura/preparar.py"
export ESCENA=AN5 FIGURAS=/tmp/figurasCandidato.js
env VERSION=AN5 SERIE=Guion node --import "./$d/fijar.mjs" "$d/ensayo.mjs"
for v in AN7 AN8
do
  serie=Capsula
  if [ "$v" = AN8 ]
  then serie=RamalFlojo
  fi
  env VERSION="$v" SERIE="$serie" CASOS=ramal node --import "./$d/fijar.mjs" "$d/ensayo.mjs"
  env VERSION="$v" node --import "./$d/fijar.mjs" "$d/maniobras.mjs"
done
env FIGURAS=/tmp/figurasCandidato.js node --import "./$d/Costura/copia.mjs" "$d/perfil.mjs"
carpeta=$(mktemp -d)
for tarea in exportar ciclos
do
  env FIGURAS_GLB="$carpeta/" node --import "./$d/Costura/copia.mjs" "$tarea.mjs" mula
done
env GLB_A="$carpeta" GLB_B="$PWD/GLB" FIGURAS=/tmp/figurasRemiendo.js node "$d/Costura/control.mjs"
```

Las compilaciones intermedias completas no se vuelven a empaquetar. Las capturas se conservan con la firma de la compilación de referencia. Para otro HTML local con acceso de prueba, se puede usar `vistas.py` con `JUEGO` apuntando al HTML, `SERIE` con una carpeta nueva, `TOMAS` con el objeto correspondiente de [planes.json](planes.json) y `RAYA=1` al medir el anclaje. `Costura/calle.py` usa las mismas variables de página y carpeta. Se requiere Playwright con Chromium y WebGL2. Las comparaciones con la versión cerrada del ramal están en [Cordon](Flanco/Cordon/LEEME.md).
