#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
case "${1:-}" in
    ""|--coste|--camara) ;;
    *) echo "Usa medir.sh, medir.sh --coste o medir.sh --camara." >&2; exit 2 ;;
esac
BIN="$(mktemp /tmp/sepulveda-coste-XXXXXX)"
TRAZA="$(mktemp /tmp/sepulveda-marcha-XXXXXX)"
trap 'unlink "$BIN"; unlink "$TRAZA"' EXIT
COMPILADOR="${CXX:-g++}"
if [ "${1:-}" != --camara ]; then
    "$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
        -ISource/Sepulveda Pruebas/UE/coste.cpp -o "$BIN"
    {
        "$COMPILADOR" --version | head -n 1
        if test -r /proc/cpuinfo ; then grep -m 1 'model name' /proc/cpuinfo ; fi
        sha256sum Content/Datos/Ensayos.spl Content/Datos/Movimientos.spl Content/Datos/Suelo2025.spl Content/Datos/Borde.spl
        "$BIN"
    } | tee Pruebas/UE/Coste.txt
fi
if [ "${1:-}" = --coste ]; then exit 0; fi
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/recorrido.cpp -o "$BIN"
python3 Pruebas/UE/contacto.py | "$BIN" --traza "$TRAZA" >/dev/null
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/vision.cpp -o "$BIN"
{
    sha256sum Content/Datos/Maqueta.spl Content/Datos/Suelo2025.spl Content/Datos/Borde.spl Content/Datos/Ensayos.spl Pruebas/UE/prismas.txt Content/Datos/Figuras.spl Content/Datos/Movimientos.spl Content/Datos/Puntos.spl
    echo "$(sha256sum "$TRAZA" | cut -d' ' -f1)  Trayectorias temporales"
    "$BIN" "$TRAZA" --registro Pruebas/UE/Control.csv
    sha256sum Pruebas/UE/Control.csv
} | tee Pruebas/UE/Vision.txt
python3 Pruebas/UE/cotejar_ruta.py --prueba
python3 Pruebas/UE/paso_camara.py
