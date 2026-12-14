#!/usr/bin/env bash
# Vista A/B desde las cámaras de Blender y Three.js. No requiere instalar el motor.
set -euo pipefail
cd "$(dirname "$0")/../.."
BIN="$(mktemp /tmp/sepulveda-camaras-XXXXXX)"
DATOS="$(mktemp /tmp/sepulveda-visibilidad-XXXXXX)"
trap 'unlink "$BIN" && unlink "$DATOS"' EXIT
COMPILADOR="${CXX:-g++}"
"$COMPILADOR" -std=c++20 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -O3 -ISource/Sepulveda Pruebas/UE/estaciones.cpp -o "$BIN"
"$BIN" "$DATOS"
python3 Pruebas/UE/oclusiones.py "$DATOS" "$@"
