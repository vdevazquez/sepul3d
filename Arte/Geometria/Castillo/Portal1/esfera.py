"""Verificar la lectura IIII en originales de Wikimedia. No genera ni redistribuye fotos.
Indicar los JPEG completos de regidor y castillo, en ese orden.
"""
from pathlib import Path
import sys, hashlib, json
from PIL import Image
from scipy.ndimage import map_coordinates
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def franjas(p,c,t):
    lum=np.asarray(Image.open(p).convert('L'))
    x,y,a,b=c
    co,si=np.cos(np.pi/6),.5
    k=np.linspace(-.19,.19,153)
    lecturas={}
    for r in [.60,.63,.66,.69,.72,.75,.78,.81,.84]:
        q=np.array([y+b*(si*r+co*k),x+a*(co*r-si*k)])
        gris=map_coordinates(lum,q,order=1)
        pares=np.where(np.diff(np.r_[False,gris<t,False]))[0].reshape(-1,2)
        centros=[round(float(k[i:j].mean()),5)for i,j in pares if j-i>2]
        lecturas[f'{r:.2f}']=dict(centros_u=centros,n=len(centros))
    return lecturas
reg=leer(D/'Lectura.json')
data={'sha256_lectura':sha(D/'Lectura.json'),
      'metodo':'Cuatro cortes comunes a ambas fotos entre 0,63 y 0,72 del radio de la esfera, más dos interiores y tres de borde. Se toma la radial en imagen a 30° por debajo de la horizontal derecha. U crece hacia las cinco. La elipse es aproximada y no corrige distorsión ni giro residual. Se muestrea de −0,19 a +0,19 cada 0,0025 de radio sobre la perpendicular, con interpolación bilineal. Se comparan rachas de al menos tres valores de luminancia inferiores a 128, y se ensayan también 96 y 160. Los empastes de los extremos del numeral son posibles.',
      'lectura':'Cuatro trazos con poca divergencia en la posición de las cuatro. Se conserva IIII en el ensayo. La anchura y cierres superior e inferior de los trazos quedan por medir.',
      'vistas':{}}
for i,(k,c)in enumerate([('regidor',[1299,684.3,106,99]),('castillo',[1333,1220,66.5,79])]):
    p=Path(sys.argv[i+1])
    assert sha(p)==reg['fotos'][k]['original_sha256']
    mediciones={str(u):franjas(p,c,u)for u in (96,128,160)}
    pasos=['0.63','0.66','0.69','0.72']
    assert all(mediciones['128'][r]['n']==4 for r in pasos)
    data['vistas'][k]={'centro_y_radios_px':c,'cortes':mediciones,
          'cuatro_trazos_en_cortes_comunes':{h:sum(m[r]['n']==4 for r in pasos)for h,m in mediciones.items()}}
    print(k,data['vistas'][k]['cuatro_trazos_en_cortes_comunes'])
(D/'Esfera.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
