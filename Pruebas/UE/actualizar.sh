#!/usr/bin/env bash
# Reconstruir las copias de ejecución después de cambios en GLB, controles o fuentes compartidas.
set -euo pipefail
cd "$(dirname "$0")/../.."
for parte in integrar recinto levante caliza adoquin jardin calzadas manuscrito rutas implantacion pasos recursos inventario ; do
    python3 "Pruebas/UE/$parte.py"
done
python3 Pruebas/UE/contacto.py > Pruebas/UE/contactos.txt
bash Pruebas/UE/estaciones.sh
if command -v node >/dev/null && node -e 'process.exit(process.versions.node.split(".")[0] >= 22 ? 0 : 1)' ; then
    if [ -d PrototipoWeb/node_modules/three ]; then node Pruebas/UE/tejidos.mjs; fi
    node Pruebas/UE/paridad.mjs
    node Pruebas/UE/lateral.mjs
    node Pruebas/UE/proximidad.mjs
    node Pruebas/UE/llegada.mjs
    node Pruebas/UE/testera.mjs
    node Pruebas/UE/flanco.mjs
    node Pruebas/UE/auxilio.mjs
    node Pruebas/UE/soportal.mjs
    node Pruebas/UE/levante.mjs
    node Pruebas/UE/activar.mjs
    node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/paramento.mjs
    node Pruebas/UE/rescate.mjs
    node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON Pruebas/UE/fueros.mjs
fi
bash Pruebas/UE/medir.sh
# El índice de sumas que consulta Preparar.ps1 solo cambia si pasa la suite completa.
informe="$(mktemp /tmp/sepulveda-informe-XXXXXX)"
trap 'unlink "$informe"' EXIT
bash Pruebas/UE/verificar.sh | tee "$informe"
cp "$informe" Pruebas/UE/resultados.txt
