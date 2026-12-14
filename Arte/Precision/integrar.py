"""Replica en el directorio de carga únicamente los modelos aprobados.
python integrar.py --comprobar
python integrar.py --aplicar
El recorte del suelo y los paños visuales se cargan desde sus propias carpetas.
"""
from pathlib import Path
import argparse,hashlib,json,shutil
D=Path(__file__).resolve().parent
aprobados={'Merlones':'Paso591/Merlones','Fueros':'Fueros'}
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def revisar(nombre,sub,aplicar):
    fuente=D/sub
    stem=nombre+'_ensayo'
    meta=json.loads((fuente/(stem+'.json')).read_text(encoding='utf-8'))
    assert not meta['sobre_parte']and not meta['sustituye_visual']
    assert (fuente/(stem+'.glb')).stat().st_size==meta['malla']['bytes']
    assert meta['mobiliario']=='mobiliario_'+nombre.lower()+'.json'
    for archivo in [meta['mobiliario'],stem+'.json',stem+'.glb']:
        origen=fuente/archivo
        destino=D/archivo
        if nombre=='Fueros' and archivo==stem+'.json':
            # Perfil y recorte tienen un único original en el expediente del pretil.
            traslado=meta.copy()
            for clave in ('perfil','superficie'):
                traslado[clave]=str((fuente/meta[clave]).relative_to(D))
                assert (D/traslado[clave]).is_file()
            if aplicar:destino.write_text(json.dumps(traslado,ensure_ascii=False,indent=2),encoding='utf-8')
            assert json.loads(destino.read_text(encoding='utf-8'))==traslado
        else:
            if aplicar and (not destino.is_file()or sha(origen)!=sha(destino)):
                shutil.copyfile(origen,destino)
            assert destino.is_file()and sha(origen)==sha(destino),(origen,destino)
        print(archivo,sha(destino))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    opts=parser.add_mutually_exclusive_group()
    opts.add_argument('--comprobar',action='store_true')
    opts.add_argument('--aplicar',action='store_true')
    args=parser.parse_args()
    for nombre,sub in aprobados.items():revisar(nombre,sub,args.aplicar)
    otros=[p.name for p in D.glob('*_ensayo.*')if p.stem.split('_',1)[0]not in aprobados]
    assert not otros,otros
