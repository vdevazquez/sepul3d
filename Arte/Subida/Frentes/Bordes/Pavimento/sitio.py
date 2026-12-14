"""Intersecar con la geometría del juego la pantalla del recorrido de El Salvador."""
from pathlib import Path
import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon
from scipy.spatial import cKDTree
import sys,json,hashlib
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
from contraste import M,Nube,Tramo,leer,resumen,norma
from rayos import A,etiqueta,ctypes,subprocess,tempfile
def guardar(p,v):(R/p).write_text(json.dumps(v,ensure_ascii=False,indent=1,default=lambda t:t.tolist())+'\n')
def nativo():
    with tempfile.TemporaryDirectory() as d:
        dll=Path(d)/'proyeccion.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(A.base/'proyeccion.cpp'),'-o',str(dll)],check=True)
        A.mundo=m=A.Escena(ctypes.CDLL(str(dll)))
        A.ver_banco()
    return m
def raster(m,nombre):
    datos=A.leer(R.parent/'Cierre/Vistas_nativo.json')
    k=next(e for r in datos['recorridos']for e in r['estaciones']if e['id']==nombre)
    x,y,z,yaw,pitch=k['pose'];width,height=1024,576
    codigos=m.k
    m.k=np.arange(len(codigos),dtype=np.int32)+1
    try: cara,inv,c,f=m.ver([x,y,z],yaw,pitch,width,height,datos['fovVertical'],82.)
    finally:m.k=codigos
    ids=codigos[cara-1].copy()
    ids[cara==0]=0
    ii,jj=np.indices((height,width));origin,der,arriba,frente=c
    u=(jj+.5-width/2)/f;v=(height/2-ii-.5)/f
    dir=frente[None,None,:]+u[:,:,None]*der+v[:,:,None]*arriba
    xyz=origin+dir/np.where(inv>0,inv,np.nan)[:,:,None]
    return ids,xyz,cara,m.t,k
def tomar(w,m,nombre,muestras):
    ids,xyz,cara,malla,pose=raster(m,nombre)
    eje=Tramo(M.eje)
    suelo=Polygon(M.leer(R/'Firme_anterior.json')[0]['puntos'])
    puntos=[]
    for clave,x,y in muestras:
        q=xyz[y,x];i=ids[y,x]
        if not i:print(clave,'Sin intersección a 82 m');continue
        s,e=eje.se(q[None,:2])
        d=norma(w.xy-q[:2]);zona=d<=.8
        k=np.argmin(d+1.e5*(w.c!=2))
        t=malla[cara[y,x]-1]
        ABC=np.cross(t[1]-t[0],t[2]-t[0])
        alfa=np.rad2deg(np.arctan2(np.linalg.norm(ABC[:2]),abs(ABC[2])))
        b=dict(id=clave,pixel=[x,y],superficie=etiqueta(i),xyz=q.round(4),s_m=round(float(s[0]),3),e_m=round(float(e[0]),3),
               dentro_es01=bool(contains_xy(suelo,*q[:2])),pendiente_grados=round(float(alfa),2),entorno_80cm=w.clase(zona),clase2_distancia_m=round(float(d[k]),4),clase2_xyz=w.v[k,:3].round(4),cota_relativa_m=round(float(w.z[k]-q[2]),4))
        print(clave,b['superficie'],q.round(3),b['s_m'],b['e_m'],b['pendiente_grados'],b['entorno_80cm'].get('clases'),b['clase2_distancia_m'])
        puntos.append(b)
    return dict(pk_m=pose['pk_m'],pose=pose['pose'],puntos=puntos)
if __name__=='__main__':
    nube=Nube(sys.argv[1]);m=nativo();datos={}
    for id,q in [('PI26',[('borde_suelo',591,232),('costado_cercano',775,274),('costado_medio',773,227),('costado_alto',703,194),('corte_1',857,182),('corte_2',940,185),('esquina_torre',837,162),('esquina_abside',701,164),('cuerpo',795,130),('pavimento',618,180),('corona',619,170)]),
                 ('PI22',[('borde_abside',285,173),('corte_aparente',397,195),('bajo_corte',411,244),('entrada',189,175),('curva',203,225),('salida_lateral',309,316),('pretil',95,258)])]:
        datos[id]=tomar(nube,m,id,q)
    if '--guardar'in sys.argv:guardar('Vistas.json',datos)
