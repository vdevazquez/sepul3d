#!/usr/bin/env bash
# Prueba portátil con C++20. No requiere instalar Unreal, Node ni Three.js.
set -euo pipefail
cd "$(dirname "$0")/../.."
if (( $# > 1 )) || [[ $# -eq 1 && "$1" != "--sin-datos" ]]; then
    echo 'Uso: bash Pruebas/UE/maniobras.sh [--sin-datos]' >&2
    exit 2
fi
if [[ $# -eq 0 ]]; then
    for archivo in Content/Datos/{Maqueta,Suelo2025,Borde,Figuras,Movimientos}.spl Pruebas/UE/{prismas,porte}.txt; do
        if [[ ! -s "$archivo" ]]; then
            echo "Falta $archivo. La opción --sin-datos comprueba las reservas de misión sin cargar las mallas." >&2
            exit 1
        fi
    done
fi
programa="$(mktemp "${TMPDIR:-/tmp}/sepulveda-porte-XXXXXX")"
trap 'unlink "$programa"' EXIT
"${CXX:-g++}" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/porte.cpp -o "$programa"
"$programa" "$@"
