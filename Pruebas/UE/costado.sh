#!/usr/bin/env bash
# Contraste portátil de la preparación de una carga o una entrega.
set -euo pipefail
if (( $# != 0 )) && { (( $# != 3 )) || [[ "$1" != "--partida" ]]; } &&
    { (( $# != 1 )) || [[ "$1" != "--mallas" && "$1" != "--mallas60" ]]; }; then
    echo 'Uso: bash Pruebas/UE/costado.sh [--mallas|--mallas60|--partida archivo.json cargarS1|cargarS2|descargarS1|descargarS2]' >&2
    exit 2
fi
if (( $# == 3 )); then
    archivo=$2
    [[ "$archivo" == /* ]] || archivo="$PWD/$archivo"
    if [[ ! -r "$archivo" ]]; then echo "No se puede leer $archivo" >&2; exit 2; fi
fi
cd "$(dirname "$0")/../.."
for recurso in Content/Datos/{Maqueta,Suelo2025,Borde,Figuras,Movimientos}.spl Pruebas/UE/{prismas,contactos}.txt; do
    if [[ ! -s "$recurso" ]]; then echo "Falta $recurso" >&2; exit 1; fi
done
programa="$(mktemp "${TMPDIR:-/tmp}/sepulveda-costado-XXXXXX")"
caso="$(mktemp "${TMPDIR:-/tmp}/sepulveda-patio-XXXXXX")"
trap 'unlink "$programa"; unlink "$caso"' EXIT
if (( $# == 3 )); then
    node Pruebas/UE/costado.mjs --partida "$archivo" "$3" >"$caso"
fi
"${CXX:-g++}" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/costado.cpp -o "$programa"
if (( $# == 3 )); then "$programa" "$caso"; else "$programa" "$@"; fi
