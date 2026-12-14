"""Contraste de las dos diagonales de suelo bajo cada apoyo de modelo_trigo.py.
No edita el modelo, su ubicación, las colisiones ni el terreno.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
raiz=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(raiz.parent))
from lectura_moviles import piso, suelo
from medir import segmento

def otra(x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=np.floor(i).astype(int),np.floor(j).astype(int)
    u,v=i-a,j-b
    return np.where(u>v,(1-u)*suelo[a,b]+(u-v)*suelo[a+1,b]+v*suelo[a+1,b+1],
                    (1-v)*suelo[a,b]+(v-u)*suelo[a,b+1]+u*suelo[a+1,b+1])
def medir():
    a,b=segmento(551,1);t=(b-a)/np.linalg.norm(b-a);n=np.r_[-t[1],t[0]]
    r=[]
    def muestra(k,x,y,prof=0,base=None):
        pos=a+x*t+y*n
        original=otra(*pos)
        h=piso(*pos)
        q=dict(objeto=k,punto_xyz_m=[*pos.round(5),round(float(original),6)],altura_corregida_m=round(float(h),6),cambio_mm=round(float(1000*(h-original)),3))
        if base is not None:
            v=pos+base[:,:1]*t+base[:,1:]*n
            # El máximo de diferencia de diagonales en una celda está en su centro.
            m=np.floor(pos*2.)/2.
            C=np.array([m+[i,j] for i in [-.25,.25,.75] for j in [-.25,.25,.75]])
            e=C-pos
            valido=(np.linalg.norm(e,axis=1)<=.379 if prof<.1 else
                   ((abs(e@t)<=.114)&(e@n<=.2)&(e@n>=-.197)))
            v=np.vstack([v,C[valido]])
            d=piso(*v.T)
            q['diagonales_maximo_absoluto_base_mm']=round(float(np.max(1000*abs(d-otra(*v.T)))),3)
            q['base_bajo_rasante_minimo_mm']=round(float(1000*(np.min(d)-original+prof)),3)
        r.append(q)
    xs,ys=np.meshgrid(np.linspace(-.114,.114,25),np.linspace(-.197,.2,41))
    banco=np.c_[xs.ravel(),ys.ravel()]
    val=np.linspace(-.379,.379,81);xs,ys=np.meshgrid(val,val)
    mask=xs**2+ys**2<=.379**2
    base=np.c_[xs[mask],ys[mask]]
    for i,(x,y) in enumerate([(3.237,-.395),(11.474,-.392)],1):
        muestra('Banco '+str(i),x,y)
        for j in [-1,1]:muestra('Apoyo '+str(j)+' del banco '+str(i),x+.445*j,y,.12,banco)
    for i,(x,y) in enumerate([(5.319,-.69),(9.287,-.704)],1):muestra('Jardinera '+str(i),x,y,.084,base)
    for i,(x,y) in enumerate([(1.129,-8.179),(8.327,-5.988),(7.119,-10.778)],1):muestra('Pie de cámara de estudio '+str(i),x,y)
    return dict(modelo_fuente=hashlib.sha256((raiz.parent/'modelo_trigo.py').read_bytes()).hexdigest(),
                criterio='En 0551 cada asiento y maceta usa la cota NO–SE de su centro. Sus pies independientes usan el centro de cada pie. El juego y este control aplican SO–NE. El cambio es la segunda menos la primera. La profundidad bajo rasante compara los apoyos actuales con el suelo de juego en malla de paso máximo 1 cm y en los centros de celda incluidos. La maceta usa el disco exterior a su polígono de apoyo.',
                anclajes=r)
if __name__=='__main__':
    data=medir()
    (raiz/'Apoyos_551.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for f in data['anclajes']:print(f['objeto'],f['cambio_mm'],f.get('diagonales_maximo_absoluto_base_mm',''),f.get('base_bajo_rasante_minimo_mm',''))
