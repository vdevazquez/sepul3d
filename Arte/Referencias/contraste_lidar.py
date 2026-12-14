"""Contraste con PNOA LiDAR 2025, ITACyL y SCNE. NPZ local o LAZ de tesela 437/4573."""
import sys,json,csv
from pathlib import Path
import numpy as np
raiz=Path(__file__).resolve().parent
src=Path(sys.argv[2]) if len(sys.argv)>2 else raiz.parents[2]/'Original'
P=json.loads((src/'Base_Sepulveda/Volumenes_Catastro.json').read_text(encoding='utf-8'))
path=Path(sys.argv[1])
if path.suffix=='.npz':
    D=np.load(path)
else:
    import laspy
    nube=laspy.read(path)
    mask=(nube.x>437110)&(nube.x<437290)&(nube.y>4572055)&(nube.y<4572210)
    D=dict(x=np.array(nube.x)[mask]-437250,y=np.array(nube.y)[mask]-4572050,z=np.array(nube.z)[mask]-900,c=np.array(nube.classification)[mask])
def local(id,base):
    A,B=np.array(P[id][1][0][1]),np.array(P[id][1][0][0])
    t=(B-A)/np.linalg.norm(B-A)
    n=np.array([-t[1],t[0]])
    x,y=((np.column_stack((D['x'],D['y']))-A)@np.column_stack((t,n))).T
    ii=(x>-9)&(x<32)&(y>-9)&(y<28)
    return x[ii],y[ii],D['z'][ii]-base,D['c'][ii]
def medida(nombre,x0,x1,y0,y1,z0,z1):
    m=(x>=x0)&(x<=x1)&(y>=y0)&(y<=y1)&(z>=z0)&(z<=z1)
    valores=np.quantile(z[m],[.05,.5,.95,1])
    print(id,nombre,m.sum(),valores.round(3))
    writer.writerow([id,nombre,base,x0,x1,y0,y1,z0,z1,m.sum(),(c[m]==2).sum(),(c[m]==6).sum(),*valores.round(3)])
with (raiz/'LiDAR.csv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f,delimiter=';')
    writer.writerow(['Parte_orientacion','componente','base_z','x0','x1','y0','y1','z0','z1','retornos','clase_suelo','clase_edificio','p05','p50','p95','maximo'])
    id,base=394,110
    x,y,z,c=local(id,base)
    medida('torre_hasta_cumbrera',11,16,15,19.5,20,28)
    medida('torre_alero',17.2,17.74,14,20,20,25)
    medida('nave_cumbrera',1,17,5.94,6.53,12,16)
    medida('nave_alero',1,17,-.41,.2,11,14)
    medida('abside_cumbrera',18.8,20.4,5.65,7,8,13)
    medida('abside_alero',24.64,25.09,4,8,7,13)
    medida('portico_alero',1,17,-4.59,-4.05,3,8)
    medida('portico_superior',1,17,-1.23,-.64,4,8)
    id,base=586,80
    x,y,z,c=local(id,base)
    medida('torre_hasta_cumbrera',14,19,-.4,4.4,17,25)
    medida('torre_alero',14,19,-1.6,-.99,17,25)
    medida('nave_cumbrera',-3,13,6.36,9.3,9,13)
    medida('frente_alero',1,12,-.32,.19,4,8)
    medida('frente_superior',3,12,4,4.56,6,9)
    medida('calzada',4,10,-3.89,-3.16,-.6,2.1)
    medida('murete',4,10,-3,-2.16,1.3,2.36)
    medida('paso_rebajado',5.3,8.4,-2.05,-.36,-.6,.45)
