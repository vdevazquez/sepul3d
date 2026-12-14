#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
BIN="$(mktemp /tmp/sepulveda-coste-XXXXXX)"
trap 'unlink "$BIN"' EXIT
COMPILADOR="${CXX:-g++}"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/coste.cpp -o "$BIN"
{
    "$COMPILADOR" --version | head -n 1
    if test -r /proc/cpuinfo ; then grep -m 1 'model name' /proc/cpuinfo ; fi
    sha256sum Content/Datos/Ensayos.spl Content/Datos/Movimientos.spl
    "$BIN"
} | tee Pruebas/UE/Coste.txt
