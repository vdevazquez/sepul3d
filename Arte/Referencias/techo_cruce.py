"""Restitución local del alero y las vertientes del cruce frente al museo.
Lee huellas DGC 40227 y el vuelo LiDAR 437-4573 de 2025. El hueco interior se conserva.
No altera la rasante ni incorpora al juego los puntos brutos.
"""
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
from shapely import contains_xy
from scipy.spatial import Delaunay,cKDTree
import json,sys,hashlib,math
raiz=Path(__file__).resolve().parent
def cargar(path):
    if path.suffix=='.npz':
        d=np.load(path);return np.c_[d['x'],d['y'],d['z'],d['c']]
    import laspy
    d=laspy.read(path)
    x,y,z=(np.asarray(a)-k for a,k in zip([d.x,d.y,d.z],[437250,4572050,900]))
    mask=(x>-61)&(x<30)&(y>60)&(y<145)
    return np.c_[x[mask],y[mask],z[mask],np.asarray(d.classification)[mask]]
def triangulacion(poly,anillos,paso=.86):
    # Refinar el perímetro hasta que todas las aristas aparezcan en Delaunay.
    # Así se conserva la planta con sus entrantes y el vacío del patio.
    p=[]
    for anillo in anillos:
        q=[]
        for a,b in zip(anillo,np.roll(anillo,-1,axis=0)):
            n=math.ceil(np.linalg.norm(b-a)/paso)
            q.extend(a+(b-a)*t/n for t in range(n))
        p.append(q)
    xmin,ymin,xmax,ymax=poly.bounds
    malla=[]
    for j,y in enumerate(np.arange(ymin,ymax,paso*.8660254)):
        malla.extend([x,y]for x in np.arange(xmin+j%2*paso*.5,xmax,paso))
    interior=np.asarray(malla)
    interior=interior[contains_xy(poly.buffer(-paso*.63),*interior.T)]
    for _ in range(12):
        plan=np.vstack([*p,interior]);tri=Delaunay(plan).simplices
        aristas={tuple(sorted((i,j))) for a,b,c in tri for i,j in [(a,b),(b,c),(c,a)]}
        encaja=True;idx=0
        for h,q in enumerate(p):
            nuevo=[]
            for j,xy in enumerate(q):
                nuevo.append(xy)
                k=(j+1)%len(q)
                if tuple(sorted((idx+j,idx+k))) not in aristas:
                    nuevo.append((xy+q[k])*.5);encaja=False
            idx+=len(q);p[h]=nuevo
        if encaja:break
    else:raise ValueError('No se pudo conservar el contorno DGC')
    dentro=contains_xy(poly,*plan[tri].mean(axis=1).T)
    tri=tri[dentro]
    t=plan[tri];area=np.linalg.det(t[:,1:,:]-t[:,0:1,:])*.5
    tri,area=tri[area>1.e-10],area[area>1.e-10]
    assert min(area)>1.e-6 and abs(sum(area)-poly.area)<1.e-6
    lados=set()
    for a,b,c in tri:
        for i,j in [(a,b),(b,c),(c,a)]:
            if (j,i) in lados:lados.remove((j,i))
            else:lados.add((i,j))
    assert len(lados)==sum(map(len,p))
    return plan,tri,sorted(lados)
def superficie(zona,id,datos):
    anillos=[np.asarray(q)for q in zona[id][1]]
    poly=Polygon(anillos[0],anillos[1:])
    xy,tri,borde=triangulacion(poly,anillos)
    x,y,z,c=datos.T
    sub=datos[contains_xy(poly.buffer(-.095),x,y)]
    # La clasificación automática confunde aquí suelo y cubierta en la trasera.
    # Se retienen los ecos altos de cualquier clase en la banda de esta cubierta.
    lim=(89.54,94.08) if id==566 else (91.10,95.27)
    muestra=sub[(sub[:,2]>lim[0])&(sub[:,2]<lim[1])]
    K=cKDTree(muestra[:,:2]);dist,idx=K.query(xy,k=12)
    z=[]
    for pt,d,i in zip(xy,dist,idx):
        vec=muestra[i,:2]-pt
        b=np.c_[vec,np.ones_like(d)];h=muestra[i,2]
        r=1./(.20+d**2)
        w=r.copy()
        for _ in range(4):
            coef=np.linalg.lstsq(b*w[:,None],h*w,rcond=None)[0]
            slope=np.linalg.norm(coef[:2])
            if slope>.55:
                coef[:2]*=.55/slope
                coef[2]=np.median(h-vec@coef[:2])
            w=r*np.minimum(1,.125/np.maximum(np.abs(h-b@coef),.01))
        z.append(round(float(coef[2]),4))
    return dict(puntos=np.c_[xy,z].round(6).tolist(),limite=np.asarray(borde).tolist(),tri=tri.tolist(),
        area_DGC_m2=round(poly.area,4),minimo_z=min(z),maximo_z=max(z),
        ventana_z=list(lim),retornos_admitidos=len(muestra),
        clases={str(k):int(sum(muestra[:,3]==k))for k in range(1,8)},radio_max_vecino_m=round(float(dist[:,0].max()),3))
if __name__=='__main__':
    origen=Path(sys.argv[1]);base=Path(sys.argv[2])/'Base_Sepulveda/Volumenes_Catastro.json'
    partes=json.loads(base.read_text())
    datos=cargar(origen)
    salida={i:superficie(partes,i,datos) for i in [566,570]}
    for i,registro in salida.items():
        print(i,len(registro['tri']),{k:v for k,v in registro.items() if isinstance(v,(int,float,dict))})
    (raiz/'Techo_cruce.json').write_text(json.dumps(salida,ensure_ascii=False,separators=(',',':')))
