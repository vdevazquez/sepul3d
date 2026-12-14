#!/usr/bin/env bash
# Reconstruir las copias de ejecución después de cambios en GLB, controles o fuentes compartidas.
set -euo pipefail
cd "$(dirname "$0")/../.."
for parte in integrar rutas implantacion pasos recursos inventario ; do
    python3 "Pruebas/UE/$parte.py"
done
if command -v node >/dev/null && node -e 'process.exit(process.versions.node.split(".")[0] >= 22 ? 0 : 1)' ; then
    node Pruebas/UE/paridad.mjs
fi
bash Pruebas/UE/verificar.sh | tee Pruebas/UE/resultados.txt
bash Pruebas/UE/medir.sh
