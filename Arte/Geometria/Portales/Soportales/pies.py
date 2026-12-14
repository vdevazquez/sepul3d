"""Comprobación geométrica de los soportes y de la luz de los soportales.
Se leen las mallas GLB y la colisión de la misma variante de ensayo.
"""
from pathlib import Path
import json,csv,hashlib,sys
import numpy as np
import shapely as sh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P=Path(__file__).resolve().parent
G=P.parents[1]
A=G.parent
D=A/'Referencias'
W=A.parent/'PrototipoWeb'
sys.path.insert(0,str(G))
from leer_glb import primitivas
def leer(r):return json.loads(r.read_text(encoding='utf8'))
def sha(r):return hashlib.sha256(r.read_bytes()).hexdigest()
def guardar(nombre,d):
    (P/nombre).write_text(json.dumps(d,ensure_ascii=False,indent=2,default=lambda a:a.item() if isinstance(a,np.generic) else a.tolist())+'\n',encoding='utf8')
def csvd(nombre,d):
    with (P/nombre).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=d[0].keys(),delimiter=';')
        w.writeheader();w.writerows(d)
partes=A.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'
dem=A/'Nube/suelo2025.json'
rejilla=np.array(leer(dem))
lector=leer(partes)
programas={str(k):sha(v) for k,v in [('volumenes',partes),('suelo',dem),('contornos',W/'contornos.json')]}
edificios={i:sh.Polygon(a[0],a[1:]).buffer(0) for i,(_,a,*resto) in enumerate(lector) if sh.box(63,-56,105,-3).intersects(sh.Polygon(a[0]))}
pilares=[]
componentes={}
trias={}
# La misma corrección local bajo el frente de España 18 que en Blender y Three.
# Se conserva la rejilla sin cambios fuera del perímetro y bajo los apoyos.
archivo_18=D/'Sur18/Pie0762.json'
programas['Sur18/Pie0762.json']=sha(archivo_18)
pie_18=leer(archivo_18)
celdas_18=np.array(pie_18['celdas'])@[611,1]
tri_18=np.array(pie_18['vertices'])[np.array(pie_18['triangulos'])[:,:3]]
cajas_18=sh.STRtree(sh.box(*tri_18[:,:,:2].min(axis=1).T,*tri_18[:,:,:2].max(axis=1).T))
def suelo(q):
    x,y=q[...,0],q[...,1]
    j,i=(152.5+x)*2,(152.5-y)*2
    b,a=j.astype(int),i.astype(int)
    v,u=j-b,i-a
    base=np.where(u+v<=1,rejilla[a,b]*(1-u-v)+rejilla[a+1,b]*u+rejilla[a,b+1]*v,
                    rejilla[a+1,b+1]*(u+v-1)+rejilla[a+1,b]*(1-v)+rejilla[a,b+1]*(1-u))
    id18=np.flatnonzero(np.isin(a*611+b,celdas_18))
    if len(id18):
        xy=np.column_stack([x.ravel()[id18],y.ravel()[id18]])
        idx,caras=cajas_18.query(sh.points(xy))
        v0,v1,v2=tri_18[caras].transpose(1,0,2)
        d1,d2=v1-v0,v2-v0
        det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]
        assert np.all(det>0.)
        e,n=(xy[idx]-v0[:,:2]).T
        a1=(e*d2[:,1]-n*d2[:,0])/det
        a2=(n*d1[:,0]-e*d1[:,1])/det
        validos=(a1>-.000001)&(a2>-.000001)&(a1+a2<1.000001)
        i=idx[validos]
        z=(v0[:,2]+d1[:,2]*a1+d2[:,2]*a2)[validos]
        assert len(np.unique(i))==len(id18)
        base.ravel()[id18[i]]=z
        assert np.max(np.abs(base.ravel()[id18[i]]-z))<.00001
    return base
def grupos(X,F):
    # Se unen vértices que glTF duplica por los cambios de normal o color.
    xyz,inv=np.unique(X.round(5),axis=0,return_inverse=True)
    tr=inv.reshape(-1)[F]
    grafo=coo_matrix((np.ones(3*len(tr)),(tr.ravel(),tr[:,[1,2,0]].ravel())),shape=(len(xyz),len(xyz)))
    n,lab=connected_components(grafo,directed=False)
    ids=np.argsort(lab);hh=np.cumsum(np.bincount(lab))
    return [xyz[g] for g in np.split(ids,hh[:-1])if len(g)>=4]
def polo(k,num,id,c,part):
    vert=np.array(c['puntos'])
    a=vert.mean(0)
    e=vert[[1,3]]-vert[0];e=e/np.linalg.norm(e,axis=1)[:,None]
    dc=vert@e.T
    w,h=dc.max(0)-dc.min(0)
    z=suelo(a)
    boxes=[]
    for r in componentes[k]:
        if np.min(r[:,2])>z+3.5 or np.max(r[:,2])<z-.5:continue
        p=(r[:,:2]-a)@e.T
        if np.max(np.abs(p))>.6:continue
        mi,ma=p.min(0),p.max(0)
        center=.5*(mi+ma)
        # Separamos las arcadas superiores y el voladizo de cada fuste.
        if np.linalg.norm(center)>.035:continue
        tope={5:81.012,6:80.998,7:80.155,18:81.204,19:81.262,20:81.291}[num]
        if r[:,2].max()>tope+.0001:continue
        boxes.append([mi,ma,float(r[:,2].min()),float(r[:,2].max()),r])
    boxes.sort(key=lambda t:(t[2],t[3]))
    assert len(boxes)>=3,(id,len(boxes))
    projections=[]
    for mi,ma,z0,z1,xyz in boxes:
        p=sh.convex_hull(sh.MultiPoint(xyz[:,:2]));projections.append(p)
    def rebanada(alto):
        planos=[(mi,ma)for mi,ma,z0,z1,_ in boxes if z0<=alto<=z1]
        if not planos:return [None,None]
        return list(np.round(np.max([p[1]for p in planos],0)-np.min([p[0]for p in planos],0),4))
    z0=min(b[2]for b in boxes)
    z1=max(b[3]for b in boxes)
    # El zócalo puede constar de varias piedras y una espiga de anclaje.
    # Comparar la planta del apoyo con el contorno de colisión declarado.
    pie=sh.union_all([p for p,b in zip(projections,boxes) if b[2]<z+.12 and b[3]>z-.05])
    cuerpo=sh.union_all([p for p,b in zip(projections,boxes) if b[2]<z+1.84 and b[3]>z-.05])
    cabeza=sh.union_all([p for p,b in zip(projections,boxes) if b[2]<z1+.01 and b[3]>z1-.15])
    eje=sh.Polygon(vert);masc=sh.union_all([u for u,b in zip(projections,boxes)if b[2]<z0+.001])
    punt=np.array(masc.convex_hull.exterior.coords[:-1]);delta=suelo(punt)-z0
    cov=sh.union_all(list(edificios.values()))
    dgc=[i for i,p in edificios.items()if p.intersection(eje).area>1e-4]
    return dict(clave=id,portal=num,lote=k,pos=a.round(5).tolist(),parte=part,origen=vert.tolist(),z0=round(z0,5),z=round(float(z),5),z1=round(z1,5),
        alto=round(c['alto'],5),tope_colision=round(float(suelo(vert[0])+c['alto']),5),
        pie=rebanada(z+.03),fuste=rebanada(z+1.0),cabeza=rebanada(z1-(.1 if num<8 else .05)),
        ancho_colision=round(w,5),fondo_colision=round(h,5),n_piezas=len(boxes),dgc=dgc,
        sep_dgc=round(cov.distance(eje),5),dgc_m2=round(cov.intersection(eje).area,6),
        pie_sin_colision_m2=round(pie.difference(eje).area,6),
        cuerpo_sin_colision_m2=round(cuerpo.difference(eje).area,6),
        banda_colision_exterior_m=round(sh.hausdorff_distance(pie,eje),5),
        expuesto_max_mm=round(max(sh.Point(t).distance(eje)for t in cuerpo.convex_hull.exterior.coords)*1000,1),
        insercion_min_esquinas_m=round(float(delta.min()),5),insercion_max_esquinas_m=round(float(delta.max()),5),
        pie_xy=sh.get_coordinates(pie.convex_hull)[:-1], cuerpo_xy=sh.get_coordinates(cuerpo.convex_hull)[:-1],
        cabeza_xy=sh.get_coordinates(cabeza.convex_hull)[:-1])
def cargar():
    if pilares:return
    obst=leer(W/'contornos.json')
    for k,numeros,siglas in [('Soportales',[5]*4+[6]*2+[7]*3,'N'),('Sur18',[18]*2,'S'),('Sur19',[19]*3,'S'),('Sur24',[20]*2,'S')]:
        f=D/(k+'_ensayo.glb')
        programas[f.name]=sha(f)
        lista=list(primitivas(f))
        tri=np.concatenate([p[F]for _,p,_,_,_,F in lista])
        trias[k]=tri[tri[:,:,2].min(axis=1)<83.5]
        n,X,_,_,_,F=next(q for q in lista if q[0].startswith('Piedra'))
        mask=(X[F,2].min(axis=1)<82.6)
        componentes[k]=grupos(X,F[mask])
        path=D/leer(f.with_suffix('.json'))['mobiliario']
        programas[path.name]=sha(path)
        cajas=leer(path)
        assert [dict(p,id=k)for p in cajas]==[p for p in obst if p['id']==k]
        for i,num in enumerate(numeros):
            id=siglas+str(num).zfill(2)+'-'+str(i+1-numeros.index(num))
            r=polo(k,num,id,cajas[i],{5:832,6:831,7:829,18:762,19:759,20:757}[num])
            if id=='S19-3':r['parte']=758
            pilares.append(r)
if __name__=='__main__':
    cargar()
    for p in pilares:print(p["clave"],p["z0"],p["z"],p["z1"],p["tope_colision"],p["n_piezas"],p["insercion_min_esquinas_m"],p["expuesto_max_mm"],p["dgc"])
    campos=['clave','lote','portal','parte','z','z0','z1','tope_colision','ancho_colision','fondo_colision','sep_dgc','dgc_m2','n_piezas','pie_sin_colision_m2','cuerpo_sin_colision_m2','expuesto_max_mm','insercion_min_esquinas_m','insercion_max_esquinas_m']
    csvd('Pilares.csv',[{**{k:p[k] for k in campos},**{k+'_'+d+'_m':p[k][i]for k in ['pie','fuste','cabeza'] for i,d in enumerate(['ancho','fondo'])}} for p in pilares])
    guardar('Pilares.json',dict(sha256=programas,pilares=pilares))
