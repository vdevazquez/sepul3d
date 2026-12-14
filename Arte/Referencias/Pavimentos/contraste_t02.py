"""Cotejo de la orilla de T02 con dos campañas LiDAR. No se crean colisiones.
python contraste_t02.py [PNOA_437_4573.laz serie_anterior_436_4574.laz] [--salida ruta.json]
"""
from medir_t02 import D,P,Polygon,contorno,uv,xy,franja,dispersión,leer,guardar,r,res
from base import suelo,campanas
from shapely import contains_xy
import numpy as np
from pathlib import Path
import argparse
c=leer(D/'Mediciones.json')
puestos=leer(P/'PrototipoWeb/lugares.json')
nominal=np.array([v['xyz_candidato_m'][:2]for v in leer(D.parent/'Contraste_mobiliario.json')['no_fijar'][-5:]])
pies=np.asarray(c['frente']['jardineras']['pie_xy_m'])
def medir(n):
    p=uv(n[:,:2])
    z=n[:,2]-suelo(*n[:,:2].T)
    en=contains_xy(Polygon(contorno),*p.T)
    sobre=en&(z>.18)&(z<1.8)
    piso=en&(abs(z)<.09)
    intervalo=franja(p[piso])[1]
    out=dict(dentro=int(en.sum()),en_intervalo_suelo=int(piso.sum()),elevados=int(sobre.sum()))
    if n.shape[1]>=8:
        out['intensidad_suelo']={}
        for a,b in [(0,.3),(.3,1.9),(1.9,6.8)]:
            j=(intervalo>=a)&(intervalo<b)
            out['intensidad_suelo'][f'{a} a {b} m']=dispersión(n[piso,7][j]) if j.any()else None
    d=np.linalg.norm(n[:,None,:2]-pies,axis=2)
    d0=np.linalg.norm(n[:,None,:2]-nominal,axis=2)
    altos=(z>.18)&(z<1.8)
    out.update(lectura_antes_a_60cm=(d0[altos]<.60).sum(axis=0).tolist(),
        lectura_revisada_a_60cm=(d[altos]<.60).sum(axis=0).tolist(),
        distancia_menor_revisada_m=res(d[altos].min(axis=0)),
        altura_por_pie_m=[dispersión(z[altos&(col<.60)])if (altos&(col<.60)).any()else None for col in d.T])
    if n.shape[1]>=8:
        elevados=n[altos&(d.min(axis=1)<.60)]
        dobles=elevados[(elevados[:,5]==1)&(elevados[:,6]==2)]
        pares=[]
        for fila in dobles:
            g=np.where((n[:,4]==fila[4])&(n[:,5]==2))[0]
            if len(g)==1:pares.append(z[g[0]])
        out.update(elevados_a_60cm=len(elevados),primeros_de_dos=len(dobles),segundo_en_9cm_de_suelo=int(sum(abs(np.array(pares))<.09)))
    return out
def programa(fuentes,n25,n18):
    cand=np.array([o['jardineras_uv_m']for o in c['opuesta']['candidatos']if o['usar']])
    vec=np.linalg.norm(xy(cand)[:,:,None,:]-pies,axis=3)
    out=dict(
        origen=fuentes,lectura='Pies aparentes en 2016 con y sin el control de orilla. Radio de cotejo 0,60 m y altura 0,18 a 1,80 m sobre suelo2025. En el control de 2018 se usa la misma superficie de referencia.',
        limite='Encuentro por proximidad. La ausencia de ecos no demuestra retirada. Un eco elevado tampoco identifica el objeto. Ubicación y permanencia de jardineras de la Cárcel sin certificar.',
        **{'2025':medir(n25)})
    if n18 is not None:out['2018']=medir(n18)
    out['opuesta']=dict(n=len(cand),pie_izquierdo_distancia_J5_m=dispersión(vec[:,0,4]),pie_derecho_distancia_J4_m=dispersión(vec[:,1,3]))
    out['juego']={k:dict(distancias_m=res(np.linalg.norm(pies-v,axis=1)),xy=v)for k,v in puestos.items()if k in ('ines','puesto')}
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('teselas',type=Path,nargs='*')
    p.add_argument('--salida',type=Path)
    opt=p.parse_args()
    if len(opt.teselas) not in (0,2):p.error('Indicar ambas teselas o ninguna')
    h,y,src=campanas(opt.teselas,[10,43,-49.99,-23])
    out=programa(src,h,y)
    dest=opt.salida or D/('ContrasteLAZ.json' if opt.teselas else 'ContrasteCM.json')
    guardar(dest,out)
    print(out['2025'],out['juego'])
