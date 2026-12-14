"""Rehacer H05 o H06 en un directorio temporal. No guarda sobre el modelo activo."""
from pathlib import Path
import tempfile, hashlib, os
def exportar(archivo,s,M,info):
    import taller
    glb=Path(archivo).with_suffix('.glb')
    papel=taller.root
    try:
        with tempfile.TemporaryDirectory(prefix='sepulveda_alfonso_') as temporal:
            taller.root=Path(temporal)
            render=os.environ.pop('RENDER',None)
            try:
                taller.write(s,M,info)
            finally:
                if render is not None:os.environ['RENDER']=render
            generado=taller.root/(M.name+'.glb')
            assert generado.read_bytes()==glb.read_bytes(),glb.name
            print('Control histórico reproducido',glb.name,hashlib.sha256(glb.read_bytes()).hexdigest())
    finally:
        taller.root=papel
