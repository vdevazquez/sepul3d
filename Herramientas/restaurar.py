"""Reunir los recursos del repositorio con comprobación de contenido y sin sustituir el trabajo local."""
from __future__ import annotations
from pathlib import Path, PurePosixPath
import argparse, zipfile, json, shutil, tempfile, hashlib, re, sys
from reunir import digest, reunir

BASE=Path(__file__).resolve().parents[1]
def sha(a):
    return hashlib.sha256(a).hexdigest()

def segura(nombre):
    p=PurePosixPath(nombre)
    if not p.parts or p.is_absolute() or any(q in ('..','.') or ':' in q or '\\' in q or q.startswith('.') for q in p.parts):
        raise ValueError(f'Nombre incompatible {nombre!r}')
    return p

def guardar(raiz,nombre,stream,esperado):
    # Se abre cada fichero de destino una sola vez en modo exclusivo.
    dest=raiz/segura(nombre)
    if dest.is_symlink() or any(p.is_symlink() for p in dest.parents if p!=raiz and p.is_relative_to(raiz)):
        raise ValueError('Se encontró un enlace en '+str(dest))
    if dest.exists():
        if digest(dest)!=esperado:
            raise FileExistsError('Copia local diferente. Se conserva '+str(dest))
        return 0
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryFile(dir=dest.parent) as tmp:
        a=hashlib.sha256()
        for bloque in iter(lambda:stream.read(1<<20),b''):
            a.update(bloque); tmp.write(bloque)
        if a.hexdigest()!=esperado:
            raise ValueError('Contenido distinto de la huella registrada en '+nombre)
        tmp.seek(0)
        with dest.open('xb') as f:shutil.copyfileobj(tmp,f)
    return 1

def instalar(archivo,base,modo='desarrollo',solo=False):
    nombres=[]
    with zipfile.ZipFile(archivo) as z:
        prefix='Sepulveda/' if modo=='unreal' else ''
        manifiesto=prefix+'CONTENIDO.sha256'
        for linea in z.read(manifiesto).decode('utf-8').splitlines():
            esperado,name=linea.split('  ',1)
            segura(name)
            if not re.fullmatch('[0-9a-f]{64}',esperado):raise ValueError('Firma incorrecta')
            if modo=='unreal' and not (name.startswith('Content/Datos/') and name.endswith('.spl') or
                  name=='BaseOriginal/Base_Sepulveda/PNOA.jpg' or
                  name.startswith('Content/Historia/') and name.endswith('.jpg') or
                  name.startswith('Pruebas/UE/') and name.endswith(('.png','.tga','.wav'))):continue
            if modo=='desarrollo' and not name.startswith(('Arte/','BaseOriginal/','Pruebas/','Docs/','PrototipoWeb/')):
                raise ValueError('Ruta de recurso inesperada '+name)
            if modo=='blender' and not name.endswith('.blend'):continue
            if modo=='video' and not name.startswith('Pruebas/Tomas/'):continue
            nombres.append((name,esperado))
        if not nombres or len(nombres)!=len({a for a,_ in nombres}):raise ValueError('Contenido inesperado')
        nuevos=0
        for name,esperado in nombres:
            if solo:
                if digest(base/name)!=esperado:raise ValueError('Falta o no coincide '+name)
            else:
                with z.open(prefix+name) as f:nuevos+=guardar(base,name,f,esperado)
        if 'BaseOriginal/Base_Sepulveda/Sepulveda.blend' in dict(nombres):
            ref='BaseOriginal/Base_Sepulveda/Sepulveda.blend'
            copia='Arte/Geometria/Copia.blend'
            if solo:
                if digest(base/copia)!=dict(nombres)[ref]:raise ValueError(copia)
            else:
                with (base/ref).open('rb') as f:nuevos+=guardar(base,copia,f,dict(nombres)[ref])
            nombres.append((copia,dict(nombres)[ref]))
        return len(nombres),nuevos

def instalar_juego(base,verificar):
    import io
    from ediciones import ediciones
    instalados=0
    archivos=ediciones(BASE)
    for nombre,edicion in archivos.items():
        h=nombre+'.html'
        path='PrototipoWeb/'+h
        datos=edicion[h]
        if verificar:
            if digest(base/path)!=sha(datos):raise ValueError(path)
        else:
            instalados+=guardar(base,path,io.BytesIO(datos),sha(datos))
    return len(archivos),instalados

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destino',type=Path,default=BASE,help='Raíz de destino. Por omisión se trabaja en la copia del repositorio.')
    for q,h in [('web','Datos de origen, mallas de juego, fotos permitidas y visor jugable'),('blender','Estudio integrado y archivos de taller'),('unreal','Datos .spl, folios del Fuero y ortofoto para el editor'),('pruebas','Archivos de apoyo, imágenes y controles'),('videos','Recorridos de prueba disponibles'),('todo','Todos los grupos disponibles')]:
        parser.add_argument('--'+q,action='store_true',help=h)
    parser.add_argument('--verificar',action='store_true',help='Verifica lo ya extraído, sin escribir en la copia')
    cfg=parser.parse_args()
    base=cfg.destino.resolve()
    want={k for k in ('web','blender','unreal','pruebas','videos') if cfg.todo or getattr(cfg,k)}
    if not want:want={'web'}
    registro=json.loads((BASE/'Datos/Recursos.json').read_text(encoding='utf-8'))
    lotes=[a for a in registro['lotes'] if a['grupo'] in want]
    if 'unreal' in want:lotes.append({'ruta':'Unreal/Sepulveda_UE5.zip','grupo':'unreal'})
    total=nuevos=0
    if 'web' in want:
        total,nuevos=instalar_juego(base,cfg.verificar)
    # Solo hace falta el ZIP temporal del lote que se está comprobando.
    # Liberarlo al terminar evita acumular todos los volúmenes reunidos.
    for q in lotes:
        with tempfile.TemporaryDirectory(prefix='sepulveda_') as temp:
            f=BASE/segura(q['ruta'])
            if q.get('dividido',q['grupo']=='unreal'):
                f=reunir(f.with_name(f.name+'.json'),Path(temp))
            if 'sha256' in q and digest(f)!=q['sha256']:raise ValueError('Archivo distinto de la entrega '+str(f))
            modo='unreal' if q['grupo']=='unreal' else 'video' if q['grupo']=='videos' else 'desarrollo'
            n,m=instalar(f,base,modo,cfg.verificar)
            print(f'{f.name} comprobado. {n} ficheros, {m} añadidos.',flush=True)
            total+=n;nuevos+=m
    print(f'{total} archivos comprobados en {base}. {nuevos} añadidos. Se han respetado las copias existentes.')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,zipfile.BadZipFile) as e:
        print('No se pudo completar la comprobación.',e,file=sys.stderr)
        sys.exit(1)
