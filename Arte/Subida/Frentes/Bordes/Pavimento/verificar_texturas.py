"""Verificar el archivo ya codificado y ambas convenciones de proyección."""
from pathlib import Path
from PIL import Image
import json,hashlib
from math import hypot
R=Path(__file__).resolve().parent
def leer(n):return json.loads((R/n).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def producto(q,v):return sum(i*j for i,j in zip(q,v))
def comprobar():
 t=leer('Texturas.json')
 px={}
 for nombre in ['rgb','altura']:
    a=t[nombre]
    arch=R/a['archivo']
    assert sha(arch.read_bytes())==a['sha256']
    with Image.open(arch)as im:
        assert im.size==(t['ancho_px'],t['alto_px'])
        assert sha(im.tobytes())==a['pixeles_sha256']
        assert im.mode==('RGB'if nombre=='rgb'else'L')
        if nombre=='altura':assert im.info['gamma']==1.
        else:assert im.info['srgb']==0
        px[nombre]=im.getextrema()
 def test(x,y):
    P=[x,y,1.]
    u,v=[producto(P,k)for k in t['uv_blender_desde_abajo']]
    a,b=[producto(P,k)for k in t['uv_png_desde_arriba']]
    assert 0<a<1 and 0<b<1 and abs(u-a)<1.e-12 and abs(1.-v-b)<1.e-12
    rm=[t['origen_xy'][i]+u*t['ancho_m']*t['eje_u'][i]+v*t['alto_m']*t['eje_v'][i]for i in range(2)]
    return [u,v,hypot(x-rm[0],y-rm[1])]
 puntos=[test(x,y)for x,y in leer('../../../firme.json')[0]['puntos']]
 puntos.extend(test(a[1],a[2])for a in leer('Bandas_estudio.json')['datos'])
 assert sha((R/'../../../firme.json').read_bytes())==t['mascara_sha256']
 assert sha((R/'Bandas_estudio.json').read_bytes())==t['secciones_sha256']
 assert sha((R/'canaleta.js').read_bytes())==t['shader_sha256']
 u,v,d=zip(*puntos)
 return dict(extremos=px,n_cotejados=len(puntos),u=[min(u),max(u)],v=[min(v),max(v)],error_invertir_proyeccion_m=max(d))
if __name__=='__main__':print(comprobar())
