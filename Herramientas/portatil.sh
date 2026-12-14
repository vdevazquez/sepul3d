#!/usr/bin/env bash
# Este ensayo usa solo el núcleo C++ y los archivos incluidos en el ZIP de Unreal.
set -euo pipefail
cd "$(dirname "$0")/.."
programa="$(mktemp /tmp/sepulveda-cpp-XXXXXX)"
trap 'unlink "$programa"' EXIT
if [ -f CONTENIDO.sha256 ]; then sha256sum --quiet -c CONTENIDO.sha256; fi
if command -v node > /dev/null && node -e 'process.exit(process.versions.node.split(".")[0] >= 22 ? 0 : 1)' ; then
 node Pruebas/UE/paridad.mjs --comprobar
fi
"${CXX:-g++}" -std=c++20 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti -O2 -ISource/Sepulveda Pruebas/UE/nucleo.cpp -o "$programa"
"$programa" Content/Datos/Maqueta.spl
