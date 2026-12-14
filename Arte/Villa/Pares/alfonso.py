"""Fachadas pares, calle de Alfonso VI. Marco medido en Ortigales."""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Ortigales'))
from medidas import *
fuera=Path(__file__).resolve().parent
def fuentes(r):return [np.load(r/(s+'.npy'))for s in ('eco3','eco18')]
idt=[579,580,581,787]
