"""Genera el lote vigente sin modificar el control ni activar la variante de 0813."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Planeamiento.barbacana1 import construir
construir(integrar=True)
