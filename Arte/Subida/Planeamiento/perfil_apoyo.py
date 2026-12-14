"""Contraste de una corrección local y continua del firme. Solo escribe en Planeamiento.
No hay tabicas ni geometría derivada de las imágenes del Plan Especial.
"""
from pathlib import Path
import numpy as np
from datos_subida import *
from contrastar_subida import matriz,elegir,buscar,mejor,medir_error
import collections,math,sys
import shapely as sg
from scipy.spatial import Delaunay,cKDTree
from scipy.sparse import csr_matrix
from matplotlib.tri import Triangulation
sys.path.insert(0,str(P))
from pie0530 import antigua

# E y S se refieren al último segmento orientado en ascenso.
SVENT=[77.50,78.12,87.10,87.85]
EVENT=[.10,.66,1.64,2.2]
PREVIOS=[P/'Desembarco.json',P/'PiePretil.json',P/'Pie0530B.json',
          P.parent/'Nube/Pie0584.json',P.parent/'Nube/Borde.json',P.parent/'Precision/Terraza/Pie0817.json',
          P.parent/'Trigo/Firme/Pie0551.json']

def suave(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)

def region():
    a,b=SVENT[0],SVENT[-1]
    c,d=EVENT[0],EVENT[-1]
    core=sg.Polygon([mundo(s,e)for s,e in [(a,c),(b,c),(b,d),(a,d)]])
    xmin,ymin,xmax,ymax=core.bounds
    boxes=[]
    cells=[]
    for i in range(math.floor(305-2*ymax)-1,math.ceil(305-2*ymin)+1):
        for j in range(math.floor(305+2*xmin)-1,math.ceil(305+2*xmax)+1):
            box=sg.box(.5*j-152.5,152.5-.5*i-.5,.5*j-152,152.5-.5*i)
            if core.intersects(box):
                cells.append((i,j))
                boxes.append(box)
    reg=sg.union_all(boxes)
    assert not reg.interiors and abs(reg.intersection(core).area-core.area)<1.e-7
    for p in PREVIOS:
        assert set(cells).isdisjoint(set(tuple(u) for u in leer(p)['celdas'])), p
    return cells,reg

def plantilla(N):
    # Subdivisión de cada triángulo original por separado. Sin nuevos puntos en el borde.
    cells,reg=region()
    boundary=list(reg.exterior.coords)[:-1]
    assert all(math.isclose(math.dist(a,b),.50)for a,b in zip(boundary,boundary[1:]+boundary[:1]))
    origen=[]
    ids={}
    def insertar(t):
        k=tuple(int(j) for j in t)
        if k not in ids:
            ids[k]=len(origen)
            origen.append(k)
        return ids[k]
    excluir=set()
    for a,b in zip(boundary,boundary[1:]+boundary[:1]):
        p=np.array(a)*2*N
        delta=(np.array(b)-np.array(a))*2
        for i in range(1,N):
            excluir.add(tuple(np.rint(p+i*delta).astype(int)))
    offsets=np.array([[a,b]for a in range(N+1)for b in range(N+1-a)])
    faces=[]
    cache={}
    for i,j in cells:
        o=np.array([j-305,305-i])*N
        for q in [o+offsets*[1,-1],o+[N,-N]+offsets*[-1,1]]:
            dv=tuple(i for i,t in enumerate(q) if tuple(t) not in excluir)
            pts=q[list(dv)]
            ix=np.array([insertar(pt)for pt in pts])
            if dv not in cache:
                cache[dv]=Delaunay(pts-pts[0]).simplices if len(dv)>3 else np.array([[0,1,2]])
            for a,b,c in cache[dv]:
                x1,x2=pts[b]-pts[a],pts[c]-pts[a]
                area=x1[0]*x2[1]-x1[1]*x2[0]
                assert area!=0
                faces.append((ix[a],ix[b],ix[c]) if area>0 else (ix[a],ix[c],ix[b]))
    xy=np.array(origen)/(2.*N)
    faces=np.array(faces,int)
    def ind(p):
        return ids[tuple(np.rint(np.array(p)*2*N).astype(int))]
    bord=np.array([ind(p)for p in boundary])
    ref={tuple(sorted((i,j)))for i,j in zip(bord,np.roll(bord,-1))}
    edges=collections.Counter(tuple(sorted((i,j)))for a,b,c in faces for i,j in [(a,b),(b,c),(c,a)])
    assert all(n==(1 if e in ref else 2) for e,n in edges.items())and ref<=edges.keys()
    # Coherencia métrica del recorte en coma flotante de 32 bits.
    xyz=np.column_stack([xy,np.zeros(len(xy))]).astype('f4').astype(float)
    uv=xyz[faces[:,1:]]-xyz[faces[:,:1]]
    area=np.cross(uv[:,0],uv[:,1])[:,2]/2
    assert min(area)>1.e-8 and abs(np.sum(area)-reg.area)<1.e-7
    return cells,reg,xy,faces,bord

def pesos(xy,faces,obs,borde,ancho):
    s,e=recta(xy).T
    # El soporte completo de cada vértice corregido queda dentro de la ventana.
    externos=(s<SVENT[0]+1e-5)|(s>SVENT[-1]-1e-5)|(e<EVENT[0]+1e-5)|(e>EVENT[-1]-1e-5)
    bloqueo=np.unique(faces[np.any(externos[faces],axis=1)])
    k=suave((s-SVENT[0])/(SVENT[1]-SVENT[0]))*suave((SVENT[-1]-s)/(SVENT[-1]-SVENT[-2]))
    k*=suave((e-EVENT[0])/ancho)*suave((EVENT[-1]-e)/ancho)
    d=cKDTree(obs).query(xy,k=1)[0]
    # Se atenúa en huecos de muestreo y se conserva la cuadrícula fuera de la envolvente.
    k*=suave((.85-d)/.30)
    k[Delaunay(obs).find_simplex(xy)<0]=0
    k[bloqueo]=0
    k[borde]=0
    assert np.min(k)>=0 and np.max(k)<=1
    return k,d

def interpolador(xy,faces,q):
    tri=Triangulation(xy[:,0],xy[:,1],faces)
    idx=tri.get_trifinder()(q[:,0],q[:,1])
    inside=idx>=0
    f=faces[idx[inside]]
    a,b,c=xy[f].transpose(1,0,2)
    uv=np.linalg.solve(np.stack([b-a,c-a],axis=-1),(q[inside]-a)[...,None])[...,0]
    bc=np.column_stack([1-uv.sum(axis=1),uv])
    assert np.min(bc,initial=0)>=-1.e-7
    W=csr_matrix((bc.ravel(),(np.repeat(np.flatnonzero(inside),3),f.ravel())),shape=(len(q),len(xy)))
    return W,inside

def evaluar(xy,faces,z1,obs):
    where=obs[:,:2]
    base=antigua(where)
    W,in_area=interpolador(xy.astype('f4').astype(float),faces,where)
    curr=W@z1.astype('f4').astype(float)
    curr[~in_area]=base[~in_area]
    return base,curr,in_area

def gradientes(vertices,faces):
    tri=vertices.astype('f4').astype(float)[faces]
    d=tri[:,1:]-tri[:,:1]
    pendientes=np.linalg.solve(d[:,:,:2],d[:,:,2:3])[:,:,0]
    return np.column_stack([pendientes@T[-1],pendientes@N[-1],np.linalg.norm(pendientes,axis=1)])

def stats(a):
    return [round(t,7)for t in np.quantile(a,[0,1])]

def plantilla_ajustada(v,N,ancho=.56,potencia=1.,modelo=None):
    if modelo is None:
        modelo=leer(R/'Tramo_alto.json')['modelo']
    s,e,z,_,idx=elegir(v)
    celdas,reg,xy,caras,borde=plantilla(N)
    p,d=pesos(xy,caras,v[idx,:2],borde,ancho)
    sx,ex=recta(xy).T
    b=np.r_[modelo['tendencia_m'],modelo['incrementos_m']]
    modelo_z=matriz(sx,ex,modelo['centros_m'],modelo['sigma_m'])@b
    z0=antigua(xy)
    dz=potencia*p*(modelo_z-z0)
    z1=z0+dz
    assert not np.any(abs(dz[borde])>.00000001)
    vertices=np.column_stack([xy,z1])
    base=np.column_stack([xy,z0])
    vigentes=abs(dz)>1.e-7
    cambiadas=np.any(vigentes[caras],axis=1)
    fac=caras[cambiadas]
    activos=np.unique(fac)
    assert np.min(ex[activos])>=EVENT[0] and np.max(ex[activos])<=EVENT[-1]
    assert np.min(sx[activos])>=SVENT[0] and np.max(sx[activos])<=SVENT[-1]
    antes=gradientes(base,fac)
    despues=gradientes(vertices,fac)
    A,C,rec=evaluar(xy,caras,z1,v)
    def error(ii):
        a,b=A[ii]-v[ii,2],C[ii]-v[ii,2]
        return dict(original=medir_error(a),candidato=medir_error(b),
                    peor_aumento_m=round(np.max(abs(b)-abs(a)),7),mejoras=int(np.sum(abs(b)<abs(a)-.001)),
                    empeoran=int(np.sum(abs(b)>abs(a)+.001)))
    k=(np.abs(A-C)>.001)
    sel=np.flatnonzero(rec)
    ens=elegir(v,simple=False)[-1]
    out=dict(subdivision=N,ancho_transicion_E_m=ancho,fraccion=potencia,
        celdas=len(celdas),lados_perimetro=len(borde),area_celdas_m2=round(reg.area,6),nodos=len(xy),
        nodos_corregidos=int(vigentes.sum()),triangulos=len(caras),triangulos_modificados=len(fac),
        limites_efectivos=dict(S_m=stats(sx[activos]),E_m=stats(ex[activos])),
        d_max_nodo_corregido_a_eco_simple_m=round(np.max(d[vigentes]),6),
        diferencias_altura_m=stats(dz),pendiente_S_antes=stats(antes[:,0]),pendiente_S_despues=stats(despues[:,0]),
        pendiente_E_antes=stats(antes[:,1]),pendiente_E_despues=stats(despues[:,1]),
        pendiente_max_antes=round(np.max(antes[:,2]),6),pendiente_max_despues=round(np.max(despues[:,2]),6),
        caras_invertidas_en_sentido_ascendente=int(np.sum(despues[:,0]<-.00001)),
        comparaciones=dict(ventana_112=error(idx),multiples=error(ens),recorte=error(sel),variacion_mayor_1mm=error(k)))
    patch=dict(celdas=celdas,vertices=vertices,triangulos=np.c_[caras,np.zeros(len(caras),int)])
    aux=dict(nodos=xy,caras=caras,perimetro=borde,origen=z0,pesos=p*potencia)
    return patch,out,aux

if __name__=='__main__':
    v=suelo()
    for n in (2,3,4,5,6,8):
        patch,d,_=plantilla_ajustada(v,n)
        print(n,len(patch['triangulos']),d['pendiente_S_despues'],d['pendiente_E_despues'],d['caras_invertidas_en_sentido_ascendente'],d['diferencias_altura_m'],
           [float(i['candidato']['rmse_m'])for i in d['comparaciones'].values()])
