#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
BIN="$(mktemp /tmp/sepulveda-nucleo-XXXXXX)"
trap 'unlink "$BIN"' EXIT
COMPILADOR="${CXX:-g++}"
"$COMPILADOR" --version | head -n 1
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/nucleo.cpp -o "$BIN"
if command -v node >/dev/null && node -e 'process.exit(process.versions.node.split(".")[0] >= 22 ? 0 : 1)' ; then
    node Pruebas/UE/paridad.mjs --comprobar
else
    echo "Se usa la muestra de paridad entregada. Hace falta Node 22.12+ para regenerarla."
fi
"$BIN" Content/Datos/Maqueta.spl
python3 Pruebas/UE/tablas.py
python3 Pruebas/UE/integrar.py --comprobar
python3 Pruebas/UE/rutas.py --comprobar
python3 Pruebas/UE/implantacion.py --comprobar
python3 Pruebas/UE/pasos.py --comprobar
python3 Pruebas/UE/recursos.py --comprobar
python3 Pruebas/UE/inventario.py --comprobar
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/recorrido.cpp -o "$BIN"
python3 Pruebas/UE/contacto.py | "$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic \
    -ISource/Sepulveda Pruebas/UE/escucha.cpp -o "$BIN"
WAV="$(mktemp /tmp/sepulveda-audio-XXXXXX)"
trap 'unlink "$BIN" && unlink "$WAV"' EXIT
"$BIN" "$WAV"
cmp Pruebas/UE/escucha.wav "$WAV"
