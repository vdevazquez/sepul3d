#!/usr/bin/env bash
# Contraste con los pasos del navegador, incluido el control bajo rozamiento.
set -euo pipefail
cd "$(dirname "$0")/../.."
BIN="$(mktemp /tmp/sepulveda-viraje-XXXXXX)"
trap 'unlink "$BIN"' EXIT
"${CXX:-g++}" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/viraje.cpp -o "$BIN"
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/viraje.mjs "$@" | "$BIN"
