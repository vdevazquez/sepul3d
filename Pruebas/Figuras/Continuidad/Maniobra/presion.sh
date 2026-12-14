#!/bin/bash
set -eu
carpeta=$(cd "$(dirname "$0")" && pwd)
cd "$carpeta/../.."
d=Continuidad/Hilo/Flanco
web=../../PrototipoWeb
export ESCENA=AN5 VERSION=AN9 ACTIVO=1
export MOTOR="$web/motor.js" GEO="$web/geo.js" CONTACTO="$web/contactoMula.js"
export FIGURAS="$web/figuras.js" PARTIDA="$d/Peldaños/05.json"
export AMPLIAR=1 LADOS=1 SALTOS=1 EXTREMOS=1 MANOS=1
for fase in ${FASES:-Actual}; do
 export RAMAL="$web/ramal.js"
 if [ "$fase" = H05 ]; then export RAMAL="$carpeta/ramalH05.js.txt";fi
 if [ "$fase" = SinApertura ]; then export RAMAL="$carpeta/Presion/ramalD.js.txt";fi
 destino=${DESTINO:-$carpeta}
 mkdir -p "$destino/$fase"
 for DIBUJO in ${HZ:-30 60}; do
  export DIBUJO
  for caso in ${CASOS:-Juego Cordon Poses}; do
   export SALIDA="$destino/$fase/${caso}${DIBUJO}.json"
   echo "$SALIDA"
   if [ "$caso" = Poses ]; then
     nice -n7 node --import "./Continuidad/Maniobra/inicio.mjs" "$d/Cordon/poses.mjs"
   else
     if [ "$caso" = Juego ]; then export NORMAL=1;else unset NORMAL;fi
     nice -n7 node --import "./Continuidad/Maniobra/inicio.mjs" "$d/cordon.mjs"
   fi
  done
 done
done
