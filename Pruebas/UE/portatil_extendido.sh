#!/usr/bin/env bash
# Complemento del control básico de Herramientas/portatil.sh. Todo se ejecuta
# con archivos del ZIP de editor, incluso sin Blender, Three.js ni Unreal.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONDONTWRITEBYTECODE=1
export LC_ALL=C.UTF-8
BIN="$(mktemp /tmp/sepulveda-prueba-XXXXXX)"
DATOS="$(mktemp /tmp/sepulveda-muestra-XXXXXX)"
TRAZA="$(mktemp /tmp/sepulveda-cabo-XXXXXX)"
trap 'unlink "$BIN"; unlink "$DATOS"; unlink "$TRAZA"' EXIT
COMPILADOR="${CXX:-g++}"
case "${1:-}" in
    ""|--detalle) ;;
    *) echo 'Usa portatil_extendido.sh o portatil_extendido.sh --detalle' >&2; exit 2 ;;
esac
python3 Pruebas/UE/primer_ensayo.py --prueba
for tarea in teclas diario; do
    python3 "Pruebas/UE/$tarea.py"
done
for tarea in testera flanco soportal levante fernan espera tabicas voces entrada fueros recorrido cordon vision rotulos estaciones; do
    "$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
        -ISource/Sepulveda "Pruebas/UE/$tarea.cpp" -o "$BIN"
    case "$tarea" in
        recorrido)
            "$BIN" --traza "$TRAZA" < Pruebas/UE/contactos.txt > "$DATOS"
            if test "${1:-}" = --detalle; then cat "$DATOS"
            else grep -E '(^[0-9]+ OK |^.+ 60 Hz ·)' "$DATOS"; fi ;;
        cordon) "$BIN" "$TRAZA" ;;
        vision) "$BIN" --prismas ;;
        estaciones) "$BIN" "$DATOS" ;;
        *) "$BIN" ;;
    esac
done
