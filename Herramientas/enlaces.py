"""Comprobar vínculos locales de la documentación y de los visores en una copia completa.
Usa --inventario archivo-nulo para anticipar la distribución antes de extraer.
"""
from pathlib import Path
from urllib.parse import urlsplit,unquote
import argparse,os,sys,collections,re,json,zipfile
B=Path(__file__).resolve().parents[1]
def verificar(disponibles,explorar=False):
    fallos=collections.defaultdict(list);total=0;docs=0
    for r in sorted(disponibles):
        f=B/r
        if f.suffix not in ('.md','.html') or not f.is_file():continue
        if r.startswith(('BaseOriginal/','PrototipoWeb/')):continue
        s=f.read_text(encoding='utf-8-sig')
        docs+=1
        refs=[]
        if f.suffix=='.md':
            refs.extend(re.findall(r'\]\(<?([^\n) >]+)>?(?:\s+"[^"]*")?\)',s))
        # Se comprueban atributos HTML completos. Las rutas que arma el código
        # al ejecutarse necesitan además una prueba en navegador.
        refs.extend(re.findall(r"""\s(?:href|src)\s*=\s*["']([^"'<>]+)["'](?=[\s/>])""",s,re.I))
        if explorar and f.suffix=='.html':
            refs.extend(re.findall(r"""["']([^<>'"\n]+?\.(?:png|jpe?g|glb|pdf|webp|webm|mp4))["']""",s))
        for ref in sorted(set(refs)):
            if not ref or ref.startswith(('#','data:','https:','http:','mailto:','javascript:','/','blob:')) or len(ref)>350:continue
            if any(q in ref for q in ('{{','\u0060','{','[','+','*','\\')):continue
            try:u=unquote(urlsplit(ref).path)
            except ValueError:continue
            if not u:continue
            nombre=os.path.normpath(str(Path(r).parent/u)).replace(os.sep,'/')
            total+=1
            if nombre in disponibles or any(x.startswith(nombre+'/') for x in disponibles):continue
            fallos[nombre].append(r)
    print(docs,'documentos,',total,'vínculos literales examinados,',len(fallos),'destinos por revisar.')
    return fallos
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--inventario',type=Path)
    a.add_argument('--detalle',action='store_true')
    a.add_argument('--explorar',action='store_true',help='Incluye cadenas y fragmentos de código para revisión manual, también puede señalar títulos y nombres de créditos.')
    cfg=a.parse_args()
    if cfg.inventario:
        d=set(cfg.inventario.read_text(encoding='utf-8').split('\0'))
        for r in json.loads((B/'Datos/Recursos.json').read_text())['lotes']:
            with zipfile.ZipFile(B/r['ruta']) as z:d.update(z.namelist())
        with zipfile.ZipFile(B/'Unreal/Sepulveda_UE5.zip') as z:
            for v in z.namelist():
                if v.endswith(('.tga','.wav','.png','.jpg','.spl')):d.add(v.removeprefix('Sepulveda/'))
        d.update(['Arte/Geometria/Copia.blend','PrototipoWeb/Jugar.html','PrototipoWeb/Visitar.html'])
    else:
        d={p.relative_to(B).as_posix() for p in B.rglob('*') if p.is_file() and
           not any(k in p.parts for k in ('.git','node_modules','__pycache__','Temporal'))}
    malos=verificar(d,cfg.explorar)
    if cfg.detalle:
        for k,l in sorted(malos.items()):print(k,'←',', '.join(l))
    sys.exit(int(bool(malos)))
