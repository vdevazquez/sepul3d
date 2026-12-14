"""Contraste de las siluetas de julio de 2023 con LiDAR de septiembre de 2025.
Recibe las teselas 437-4573 y 437-4572, en ese orden. Conserva los 15 puntos.
"""
from pathlib import Path
import sys,hashlib,json
import numpy as np
raiz=Path(__file__).resolve().parents[3]
dest=Path(__file__).resolve().parent
def leer(path):return json.loads(path.read_text(encoding='utf8'))
def guardar(path,d):path.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
datos=leer(raiz/'Arte/Geometria/objetos_pnoa.json')
suelo=np.asarray(leer(raiz/'Arte/Nube/suelo2025.json'))
fichas=leer(raiz/'Arte/Precision/Teselas_2025.json')[:2]
def terreno(x,y):
    i=(x+152.5)*2;j=(152.5-y)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    if u+v<=1:return suelo[b,a]*(1-u-v)+suelo[b,a+1]*u+suelo[b+1,a]*v
    return suelo[b+1,a+1]*(u+v-1)+suelo[b,a+1]*(1-v)+suelo[b+1,a]*(1-u)
def cargar():
    import laspy
    partes=[]
    for p,ficha in zip(sys.argv[1:3],fichas,strict=True):
        with open(p,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==ficha['sha256']
        with laspy.open(p) as f:
            for a in f.chunk_iterator(500000):
                x=np.asarray(a.x)-437250;y=np.asarray(a.y)-4572050
                sel=(abs(x)<100)&(abs(y)<100)&(np.asarray(a.withheld)==0)&(np.asarray(a.classification)!=7)
                if not sel.any():continue
                partes.append(np.column_stack([x[sel],y[sel],np.asarray(a.z)[sel]-900,a.classification[sel],a.red[sel],a.nir[sel]]))
    return np.concatenate(partes)
def pct(v,q):return round(float(np.percentile(v,q)),2)
def calcular(nube):
    x,y,z,c,rojo,nir=nube.T[:6]
    ndvi=(nir-rojo)/np.maximum(1,nir+rojo)
    hallazgos=[];res={}
    for o in datos:
        clave=o['id'];x0,y0,L,W=o['x'],o['y'],o['largo'],o['ancho']
        angulo=np.deg2rad(o['azimut']);co=np.cos(angulo);si=np.sin(angulo)
        X=2*(co*(x-x0)-si*(y-y0))/W
        Z=-2*(si*(x-x0)+co*(y-y0))/L
        copa=o['tipo']=='copa'
        contorno=(X*X+Z*Z<1) if copa else ((np.abs(X)<=1)&(np.abs(Z)<=1))
        mask=contorno&(c!=12)
        z0=terreno(x0,y0);h=z-z0
        veg=mask&np.isin(c,[4,5])&(ndvi>.29)&(h>1.5)
        llegadas=int(veg.sum())
        apoyo=copa and llegadas>=24 and llegadas>=mask.sum()*.25
        perfil=None
        if not copa:
            res[clave]={'alto':{'P23-V01':1.44,'P23-V02':1.47,'P23-V03':1.46}[clave]}
        else:
            if apoyo:
                alto=pct(h[veg],95);base=round(max(1.38,min(alto*.54,pct(h[veg],5)*.81)),2)
                sector=np.floor((np.arctan2(Z[veg],X[veg])+np.pi/8)%(2*np.pi)*4/np.pi).astype(int)
                perfil=[pct(h[veg][sector==j],95) if (sector==j).sum()>=5 else None for j in range(8)]
            else:
                alto=round(min(L*.77,6.6)+L*.32,2)
                base=round(alto*.4,2)
            res[clave]={'alto':alto,'base':base,'sectores':perfil,'apoyo':bool(apoyo)}
        hallazgos.append(dict(id=clave,este=x0+437250,norte=y0+4572050,cotaCentro_m=round(900+z0,3),
            muestras=int(mask.sum()),ndviMediano=pct(ndvi[mask],50),clases={str(int(k)):int(sum(c[mask]==k))for k in np.unique(c[mask])},
            retornosFiltrados=llegadas,percentilesVegetacion_05_50_95_m=[pct(h[veg],q)for q in (5,50,95)] if llegadas else None,
            p95Todos_m=pct(h[mask],95),modelo=res[clave]))
    guardar(dest/'contraste.json',dict(teselas=[t['nombre']for t in fichas],fecha='2025-09-13',
        metodo='Contorno aparente PNOA MA julio de 2023. Cotas respecto del centro de la malla de terreno. Se excluyen retirados, clases 7 y 12. Indicador exploratorio en clases 4 y 5 con NDVI superior a 0,29 y altura sobre la cota central superior a 1,5 m. Se usa el percentil 95 con al menos 24 puntos filtrados y un 25 % de la muestra. Los coches emplean alturas de diseño. Las copas sin apoyo conservan el ensayo volumétrico de 2023.',objetos=hallazgos))
    guardar(raiz/'PrototipoWeb/cotasVuelo.json',res)
if __name__=='__main__':calcular(cargar())
