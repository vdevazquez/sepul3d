"""Cuatro paradas de la calle Barbacana en una página sin conexión."""
import base64,hashlib,json,sys,zipfile
from pathlib import Path
src,dst=map(Path,sys.argv[1:3])
d=json.loads((src/'contacto.json').read_text(encoding='utf-8'))
assert not d['errores'] and len(d['capturas'])==12
assert all(m[1]==-2 for m in d['escena']['capas'])
detalle=[]
imagenes={}
for segundo in [60,61,69,79]:
    i=segundo*60
    f=next(v for v in d['capturas']if v['pasos']==i)
    r={'t':segundo,'s':round(f['s'],2),'xy':f['actores']['elvira']['centro'][:2]}
    for k in ('A','B'):
        img=(src/f'{i:04d}_{k}.png').read_bytes()
        h=hashlib.sha256(img).hexdigest()
        imagenes[h]='data:image/png;base64,'+base64.b64encode(img).decode()
        r[k]=[h,f[k]['pixeles']]
    detalle.append(r)
assert detalle[0]['A']==detalle[0]['B']
assert all(r['A'][1]<r['B'][1]/6 for r in detalle[1:])
plantilla=Path(__file__).with_name('sombras.html').read_text(encoding='utf-8')
r=plantilla.replace('/*DATOS*/',json.dumps([detalle,imagenes,d['html']],separators=(',',':'))).encode()
dst.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(dst,'w')as z:
    info=zipfile.ZipInfo('Barbacana_los_pies.html',(2026,12,14,0,0,0))
    z.writestr(info,r,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    z.writestr(zipfile.ZipInfo('Mediciones.json',(2026,12,14,0,0,0)),(src/'contacto.json').read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
print(len(r),dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest())
