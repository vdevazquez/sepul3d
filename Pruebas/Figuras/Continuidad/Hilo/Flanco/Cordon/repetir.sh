#!/usr/bin/env bash
# Desde cualquier carpeta. Node 24, Three.js del proyecto e instantáneas locales.
set -eu
cd "$(dirname "$0")/../../../.."
d=Continuidad/Hilo/Flanco
web=../../PrototipoWeb
export ESCENA=AN5 VERSION=AN9
export MOTOR="$d/Peldaños/motor.js.txt" GEO="$d/geoSegmento7.js.txt" CONTACTO="$d/Peldaños/contactoMula.js.txt"
export FIGURAS="${FIGURAS:-$web/figuras.js}" PARTIDA="$d/Peldaños/05.json"
export AMPLIAR=1 LADOS=1 SALTOS=1 EXTREMOS=1 MANOS=1
DIBUJO=${DIBUJO:-60}
export DIBUJO
if [ "${ACTIVO:-}" = 1 ]
then
  export MOTOR="$web/motor.js" GEO="$web/geo.js" CONTACTO="$web/contactoMula.js"
fi
nom="Cordon/Dibujo$DIBUJO"
mkdir -p "$d/$nom"
for fase in ${FASES:-U Base}
do
  if [ "$fase" = U ]
  then
    export RAMAL="$d/Cordon/U/ramal.js.txt"
    if [ "${ACTIVO:-}" = 1 ]
    then
      cmp "$web/ramal.js" "$RAMAL"
      export RAMAL="$web/ramal.js"
    fi
  else
    export RAMAL=Continuidad/Carga/ramal.mjs
  fi
  for caso in ${CASOS:-Poses Juego Cordon}
  do
    if [ "$caso" = Poses ]
    then
      env SALIDA="Dibujo$DIBUJO/${fase}_Poses.json" node --import "./$d/bifurcar.mjs" "$d/Cordon/poses.mjs"
    else
      if [ "$caso" = Juego ]
      then export NORMAL=1
      else unset NORMAL
      fi
      env SALIDA="$nom/${fase}_${caso}.json" node --import "./$d/bifurcar.mjs" "$d/cordon.mjs"
    fi
  done
done
