"""Reproduce el lote de ensayo sin alterar el activo ni almacenar dos escenas adicionales."""
from pathlib import Path
import os,runpy,sys,tempfile
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix='Regidor_')as tmp:
    os.environ['TALLER_REGIDOR']=tmp
    try:
        for fuente in ('puerta.py','basamento.py'):
            runpy.run_path(str(D/fuente),run_name='__main__')
    finally:
        del os.environ['TALLER_REGIDOR']
