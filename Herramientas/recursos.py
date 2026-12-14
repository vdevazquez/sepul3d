"""Genera los lotes de recursos comprobables a partir de una copia de producción."""
from pathlib import Path
import hashlib, json, zipfile, struct, os, sys, subprocess, argparse, csv
from collections import defaultdict
from functools import lru_cache
BASE=Path(__file__).resolve().parents[1]
SUM=BASE/'Datos/Recursos.json'

def sha(data):return hashlib.sha256(data).hexdigest()
def ruta(f):return f.relative_to(BASE).as_posix()
@lru_cache(maxsize=1)
def ilustraciones():
    return set((BASE/'Herramientas/Ilustraciones.txt').read_text(encoding='utf-8').splitlines())
def lista(s):
    # Solo se incluyen las imágenes de Wikimedia registradas y permitidas.
    with (BASE/'Arte/Referencias/Fotografias.csv').open(encoding='utf-8-sig',newline='') as stream:
        fotos=list(csv.DictReader(stream,delimiter=';'))
    if len(fotos)<28:raise ValueError('Faltan fichas de fotografía')
    for item in fotos:
        f=BASE/'Arte/Referencias'/item['archivo']
        if not (f.parent==BASE/'Arte/Referencias/Fotografias' and f.suffix=='.jpg' and sha(f.read_bytes())==item['sha256']):
            raise ValueError(f'Comprobar fotografía o permisos de {f.name}')
        yield 'web','Datos/Fotografias',f
    # El dossier y los textos de dirección pertenecen al encargo y se dejan fuera del repositorio.
    for nombre in ('Calles_OSM.json','Control_de_campo.csv','Crear_maqueta.py','Hitos_OSM.json','Hoces_MDT25.tif','LEEME.md','MDT05.json','MDT05.tif','PNOA.jpg','Volumenes_Catastro.json'):
        yield 'web','Datos/Cartografia',BASE/'BaseOriginal/Base_Sepulveda'/nombre
    yield 'web','Datos/Cartografia',BASE/'BaseOriginal/Mapa_Sepulveda.html'
    yield 'blender','Blender/Referencia',BASE/'BaseOriginal/Base_Sepulveda/Sepulveda.blend'
    yield 'blender','Blender/Estudio',BASE/'Arte/Geometria/Estudio_Sepulveda.blend'
    from lotes import seleccion_arte,seleccion_prueba
    for raiz,accion in [('Arte',seleccion_arte),('Pruebas',seleccion_prueba)]:
        for f in sorted((BASE/raiz).rglob('*')):
            if not permitido(f):continue
            spec=accion(BASE,f)
            if spec:yield (spec[0],spec[1],f)
            elif ruta(f) in ilustraciones():yield 'pruebas','Evidencias/Ilustraciones',f
    for f in sorted((BASE/'Pruebas/Tomas/Distribucion').glob('Sepulveda_*.mp4')):
        if permitido(f):yield 'videos','Videos/'+f.stem,f
def permitido(f):
    if f.parent==BASE/'Arte/Subida/MapaCyL1' and f.name in ('LEEME.md','contraste_privado.py','prueba_sintetica.py'):
        return f.is_file() and not f.is_symlink()
    if '/Flanco/Cordon/' in f.as_posix() and any('/Cordon/'+i+'/' in f.as_posix() for i in 'ABCDEFGHIJKLMNOQRST'):return False
    return not any(x.startswith('.')or x in ('__pycache__','Temporal','tmp','Privado','Descargas','DGC','node_modules','Originales','CTU','MapaCyL1') for x in f.relative_to(BASE).parts) and f.is_file() and not f.is_symlink()

def agregar(z,nom,data):
    zi=zipfile.ZipInfo(nom,date_time=(2026,12,14,0,0,0));zi.create_system=3
    zi.external_attr=0o100644<<16
    z.writestr(zi,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)

def construir(grupo,clave,files):
    path=BASE/(clave+'.zip')
    path.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(path,'w') as z:
        firmas=[]
        for f in sorted(files):
            if f.is_symlink()or not f.is_file():raise ValueError(f)
            data=f.read_bytes()
            firmas.append(sha(data)+'  '+ruta(f)+'\n')
            agregar(z,ruta(f),data)
        agregar(z,'CONTENIDO.sha256',''.join(firmas).encode('utf-8'))
        agregar(z,'LEEME.txt',('SEPÚLVEDA — EL PESO DEL AGUA\n\n'+
           'Sepúlveda de hoy. Una historia de 1300.\n\n'+
           'Lote '+clave+'. Utiliza Herramientas/restaurar.py desde la raíz de la copia de desarrollo.\n'+
           'Modelo y estudios provisionales. Derechos de fotografías, fechas, cambios y alcance en Docs/Fuentes.md y Arte/Referencias/Fotografias.csv.\n\n'+
           'IGN · Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es, LiDAR-PNOA-cob2 2017 CC-BY 4.0 scne.es, PNOA MA 2023, PNOA expeditas 2025, MDT05 y MDT25 CC BY 4.0.\n'+
           '© Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © Dirección General del Catastro. Datos sin carácter oficial.\n'+
           '© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n').encode())
        if clave=='Datos/Fotografias':
            agregar(z,'Fotografias.csv',(BASE/'Arte/Referencias/Fotografias.csv').read_bytes())
    with zipfile.ZipFile(path) as z:
        f=z.testzip()
        if f:raise ValueError(f)
    tam=path.stat().st_size
    dividido=tam>7_200_000
    if dividido:
        subprocess.run([sys.executable,str(BASE/'Herramientas/dividir.py'),str(path)],check=True)
    return dict(ruta=ruta(path),grupo=grupo,bytes=tam,sha256=sha(path.read_bytes()),dividido=dividido,archivos=len(files))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lista',action='store_true')
    parser.add_argument('--grupo',action='append')
    cfg=parser.parse_args()
    grupos=defaultdict(list);todos=set()
    for tipo,k,f in lista(cfg):
        if f in todos:raise ValueError('Duplicado '+str(f))
        grupos[tipo,k].append(f)
        todos.add(f)
    lotes=[];prev={}
    if SUM.exists():prev={q['ruta']:q for q in json.loads(SUM.read_text())['lotes']}
    for (tipo,k),files in sorted(grupos.items()):
        if cfg.lista:
            print(tipo,k,len(files),round(sum(f.stat().st_size for f in files)/1e6,2))
        elif not cfg.grupo or tipo in cfg.grupo or k in cfg.grupo:
            lote=construir(tipo,k,files)
            print(lote['ruta'],lote['bytes'],flush=True)
            lotes.append(lote)
        elif k+'.zip' in prev:lotes.append(prev[k+'.zip'])
    if not cfg.lista:
        contenido={'version':1,'nota':'Archivos auxiliares de la escena y pruebas. Los grupos se pueden restaurar por separado. Sin descargas de red.','lotes':lotes}
        SUM.write_text(json.dumps(contenido,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
if __name__=='__main__':main()
