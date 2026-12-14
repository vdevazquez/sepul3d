#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
BIN="$(mktemp /tmp/sepulveda-nucleo-XXXXXX)"
trap 'unlink "$BIN"' EXIT
COMPILADOR="${CXX:-g++}"
"$COMPILADOR" --version | head -n 1
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/nucleo.cpp -o "$BIN"
if command -v node >/dev/null && node -e 'process.exit(typeof require("node:module").registerHooks === "function" ? 0 : 1)' ; then
    if [ -d PrototipoWeb/node_modules/fzstd ]; then node --no-warnings Pruebas/UE/prismas_villa.mjs --comprobar; fi
    node Pruebas/UE/paridad.mjs --comprobar
    node Pruebas/UE/lateral.mjs --comprobar
    bash Pruebas/UE/viraje.sh --comprobar
    node Pruebas/UE/proximidad.mjs --comprobar
    node Pruebas/UE/llegada.mjs --comprobar
    node Pruebas/UE/testera.mjs --comprobar
    node Pruebas/UE/flanco.mjs --comprobar
    node Pruebas/UE/auxilio.mjs --comprobar
    node Pruebas/UE/soportal.mjs --comprobar
    node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/relieve.mjs
    node Pruebas/UE/levante.mjs --comprobar
    node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/fernan.mjs --comprobar
    node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/muretes.mjs --comprobar
    node Pruebas/UE/activar.mjs --comprobar
    if [ -d PrototipoWeb/node_modules/three ]; then
        node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/mangas.mjs --comprobar
        node Pruebas/UE/porte.mjs --comprobar
        node Pruebas/UE/costado.mjs --comprobar
    fi
    node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/paramento.mjs --comprobar
    node Pruebas/UE/rescate.mjs --comprobar
    node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/fueros.mjs --comprobar
    node Pruebas/UE/plaza.mjs
    node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/bandas.mjs
    node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/suelo.mjs
else
    echo "Se usa la muestra de paridad entregada. Hace falta Node 22.15+ para regenerarla."
fi
"$BIN" Content/Datos/Maqueta.spl
python3 Pruebas/UE/tablas.py
python3 Pruebas/UE/cordon.py --comprobar
python3 Pruebas/UE/verificar_tejidos.py
python3 Pruebas/UE/caliza.py --comprobar
python3 Pruebas/UE/mortero.py
python3 Pruebas/UE/adoquin.py --comprobar
python3 Pruebas/UE/panos.py --comprobar
python3 Pruebas/UE/jardin.py --comprobar
python3 Pruebas/UE/calzadas.py --comprobar
python3 Pruebas/UE/manuscrito.py --comprobar
python3 Pruebas/UE/integrar.py --comprobar
python3 Pruebas/UE/recinto.py --comprobar
python3 Pruebas/UE/levante.py --comprobar
python3 Pruebas/UE/rutas.py --comprobar
python3 Pruebas/UE/implantacion.py --comprobar
python3 Pruebas/UE/pasos.py --comprobar
python3 Pruebas/UE/recursos.py --comprobar
bash Pruebas/UE/maniobras.sh
bash Pruebas/UE/costado.sh
python3 Pruebas/UE/adaptador.py
python3 Pruebas/UE/paso_componente.py
python3 Pruebas/UE/paso_prenda.py
python3 Pruebas/UE/banco.py --prueba
python3 Pruebas/UE/cotejar_ruta.py --prueba
python3 Pruebas/UE/itinerarios.py --prueba
python3 Pruebas/UE/primer_ensayo.py --prueba
python3 Pruebas/UE/teclas.py
python3 Pruebas/UE/diario.py
python3 Pruebas/UE/mapas.py
python3 Pruebas/UE/materiales.py
python3 Pruebas/UE/paso_camara.py --comprobar
bash Pruebas/UE/estaciones.sh --comprobar
python3 Pruebas/UE/cotejar_vistas.py --prueba
python3 Pruebas/UE/inventario.py --comprobar
python3 Pruebas/UE/losas.py
python3 Pruebas/UE/apoyo0583.py
python3 Pruebas/UE/jamba.py
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/soportal.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/levante.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/fernan.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/muretes.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/espera.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/tabicas.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/voces.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/flanco.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/testera.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/entrada.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/fueros.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/recorrido.cpp -o "$BIN"
python3 Pruebas/UE/contacto.py | cmp Pruebas/UE/contactos.txt -
TRAZA="$(mktemp /tmp/sepulveda-cabo-XXXXXX)"
trap 'unlink "$BIN"; unlink "$TRAZA"' EXIT
"$BIN" --traza "$TRAZA" < Pruebas/UE/contactos.txt
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/cordon.cpp -o "$BIN"
"$BIN" "$TRAZA"
unlink "$TRAZA"
trap 'unlink "$BIN"' EXIT
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/vision.cpp -o "$BIN"
"$BIN" --prismas
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic -fno-exceptions -fno-rtti \
    -ISource/Sepulveda Pruebas/UE/rotulos.cpp -o "$BIN"
"$BIN"
"$COMPILADOR" -std=c++20 -O2 -Wall -Wextra -Wshadow -Werror -pedantic \
    -ISource/Sepulveda Pruebas/UE/escucha.cpp -o "$BIN"
WAV="$(mktemp /tmp/sepulveda-audio-XXXXXX)"
trap 'unlink "$BIN" && unlink "$WAV"' EXIT
"$BIN" "$WAV"
cmp Pruebas/UE/escucha.wav "$WAV"
