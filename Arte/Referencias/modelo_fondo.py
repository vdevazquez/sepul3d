"""Construye las doce cubiertas aprobadas con la revisión de altura, sin añadir huecos."""
from pathlib import Path
import sys,os,runpy
sys.dont_write_bytecode=True
os.environ['NOMBRE_FONDO']='Fondo_ensayo'
runpy.run_path(str(Path(__file__).resolve().parent/'Lucernarios/Fondo/modelo.py'),run_name='__main__')
