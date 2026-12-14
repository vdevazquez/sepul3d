"""Modelo integrado de la transición entre Trigo y Plaza de España.
El desarrollo inicial se conserva en Planeamiento/Control.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent.resolve()/'Planeamiento'))
from produccion_542 import promover
promover('Castillo')
