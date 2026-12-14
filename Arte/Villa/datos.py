"""Entradas públicas de la villa y conversión a E,N,U locales, en metros."""
from pathlib import Path
import numpy as np
from shapely import contains_xy,Polygon
from scipy.spatial import cKDTree
import json,re,hashlib
raiz=Path(__file__).resolve().parents[2]
base=raiz/'BaseOriginal/Base_Sepulveda'
a=raiz/'Arte'
web=raiz/'PrototipoWeb'
casa=a/'Villa'
def leer(p):
    return json.loads(p.read_text(encoding='utf-8'))
def escribir(p,o):
    p.write_text(json.dumps(o,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def stats(e,k=4):
    return dict(n=len(e),**{s:round(float(n),k) for s,n in zip(['mediana','p90','p95','p99','maximo'],np.percentile(e,[50,90,95,99,100]))}) if len(e) else dict(n=0)
partes=leer(base/'Volumenes_Catastro.json')
alturas=leer(a/'Geometria/volumenes.json')
def dominio():
    # Dominio de comparación fijo, anterior a los añadidos arquitectónicos de Villa.
    # La capa posterior oculta los elementos que tienen ahora una pieza de Blender.
    return set(leer(casa/'Preexistentes.json'))
def leer_muestras(p):
    assert sha(p)==leer(casa/'Muestras.json')['sha256_npy'],'Es preciso regenerar las muestras de estas cuatro teselas'
    return np.load(p,mmap_mode='r')
def extraer(q,clase):
    m=q[q['clase']==clase]
    pos=np.column_stack([m[k] for k in ('E','N','Z')])*.001
    return pos,m['rgb'],m['linea']
def construir(q,clase=6):
    pts,col,lineas=extraer(q,clase)
    arbol=cKDTree(pts[:,:2])
    def obtener(pol,borde=.2):
        c=pol.centroid.coords[0]
        radio=max(np.linalg.norm(np.asarray(pol.exterior.coords)-c,axis=1))
        ids=np.asarray(arbol.query_ball_point(c,radio+.005),dtype=np.int32)
        interior=pol.buffer(-borde,quad_segs=8,join_style='mitre')
        sel=ids[contains_xy(interior,pts[ids,0],pts[ids,1])]
        return pts[sel],col[sel],lineas[sel]
    return obtener
def huella(i):
    r=partes[i][1]
    return Polygon(r[0],r[1:])
dem=np.asarray(leer(base/'MDT05.json'),dtype=float)-900
casco=np.asarray(leer(a/'Nube/suelo2025.json'),dtype=float)
def altura(xy):
    p=np.asarray(xy).reshape(-1,2)
    x,y=p.T
    i,j=np.clip((747.5-y)/5,0,298.999999),np.clip((x+747.5)/5,0,298.999999)
    a,b=i.astype(int),j.astype(int)
    u,v=i-a,j-b
    z=(1-u)*((1-v)*dem[a,b]+v*dem[a,b+1])+u*((1-v)*dem[a+1,b]+v*dem[a+1,b+1])
    sel=np.max(abs(p),axis=-1)<=152.5
    i,j=np.clip((152.5-y[sel])*2,0,609.999999),np.clip((152.5+x[sel])*2,0,609.999999)
    a,b=i.astype(int),j.astype(int)
    u,v=i-a,j-b;g=casco
    z[sel]=np.where(u+v<=1,(1-u-v)*g[a,b]+u*g[a+1,b]+v*g[a,b+1],(u+v-1)*g[a+1,b+1]+(1-u)*g[a,b+1]+(1-v)*g[a+1,b])
    return z
