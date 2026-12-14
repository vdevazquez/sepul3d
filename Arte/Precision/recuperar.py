"""Recupera LAZ del directorio público de ITACyL y verifica bytes y SHA-256."""
import argparse, hashlib, json
from pathlib import Path
from urllib.request import urlopen
from tempfile import NamedTemporaryFile
from shutil import copyfileobj

ROOT = 'https://ftp.itacyl.es/cartografia/02_Altimetria/023_LIDAR/2025/H50_0431/'
def comprobar(ruta,entrada):
    with ruta.open('rb') as src:
        sha=hashlib.file_digest(src,'sha256').hexdigest()
    if sha!=entrada['sha256'] or ruta.stat().st_size!=entrada['bytes']:
        raise ValueError(f'Copia distinta de la usada en el estudio. Revise {entrada["nombre"]}.')

def recuperar(destino,entrada):
    nombre=entrada['nombre']
    url=entrada['url']
    if Path(nombre).name!=nombre or not nombre.endswith('.laz') or url!=ROOT+nombre:
        raise ValueError('URL o nombre no previsto')
    ruta=destino/nombre
    if not ruta.exists():
        with NamedTemporaryFile(dir=destino,delete=False) as auxiliar:
            tmp=Path(auxiliar.name)
            try:
                with urlopen(url,timeout=120) as src:
                    copyfileobj(src,auxiliar)
                auxiliar.close()
                comprobar(tmp,entrada)
                ruta.hardlink_to(tmp)
            finally:
                auxiliar.close()
                tmp.unlink(missing_ok=True)
    comprobar(ruta,entrada)
    print(f'{nombre} verificado',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destino',type=Path)
    args=p.parse_args()
    args.destino.mkdir(exist_ok=True,parents=True)
    for entrada in json.loads(Path(__file__).with_name('Teselas_2025.json').read_text(encoding='utf-8')):
        recuperar(args.destino,entrada)
