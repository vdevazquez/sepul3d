"""Regenera el lote vigente de Barbacana desde la envolvente, observaciones y controles B1 y B9."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
g=Path(__file__).resolve().parent
sys.path.insert(0,str(g))
from Barbacana.Nueve.alzados import barbacana
barbacana(g,"Barbacana_ensayo")
