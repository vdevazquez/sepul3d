"""Máscaras de contexto para separar copas de ecos de borde.
Todos los índices corresponden a celdas de un metro desde (-750,-750).
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from datos import *
from shapely import LineString,Point
from scipy import ndimage as nd
import laspy
from decodificar import terreno,extraer as abrir
from relieve import evaluar
R=750
N=2*R
def suelo(g,p):
    z=evaluar(g,p[:,:2])
    sel=np.max(abs(p[:,:2]),axis=1)<=152.5
    z[sel]=altura(p[sel,:2])
    return z
def escala(obj):
    m0,n0,m1,n1=np.array(obj.bounds)+R
    m0,n0=max(0,int(np.floor(m0))),max(0,int(np.floor(n0)))
    m1,n1=min(N,int(np.ceil(m1))),min(N,int(np.ceil(n1)))
    sl=np.s_[n0:n1,m0:m1]
    if n0>=n1 or m0>=m1:return
    ij=np.arange(m0,m1)[None,:],np.arange(n0,n1)[:,None]
    return sl,contains_xy(obj,ij[0]+.5-R,ij[1]+.5-R)
def pintar(s,p):
    q=escala(p)
    if q is None:return
    sl,m=q;s[sl]|=m
def mascaras():
    manzana=np.zeros((N,N),bool);vias=np.zeros_like(manzana)
    existente=np.zeros_like(manzana)
    # Radio adicional frente al contorno. Los patios se conservan.
    for i in range(len(partes)):pintar(manzana,huella(i).buffer(1.038))
    for nombre,tipo,p,puente,tunel,_ in leer(base/'Calles_OSM.json'):
        if len(p)<2 or tunel:continue
        l=2.21 if tipo in ('primary','secondary','trunk','tertiary','secondary_link')else 1.77 if tipo in ('residential','service','unclassified','living_street')else 1.27
        if puente:l=max(2.01,l)
        pintar(vias,LineString(p).buffer(l))
    for o in leer(a/'Geometria/objetos_pnoa.json'):
        if o['tipo']=='copa'and not o['conflicto']:pintar(existente,Point(o['x'],o['y']).buffer(.56*o['largo']+.77))
    for ruta in ['Ladera','Frentes/Bordes/Copas/Curva']:
        for x,y,z,r,*_ in leer(a/'Subida'/ruta/'Ramaje.json')['copas']:
            pintar(existente,Point(x,y).buffer(r+.968))
    marco=np.zeros_like(manzana);marco[5:-5,5:-5]=True
    return manzana,vias,existente,marco
def cosecha(directorio,destino):
    # Comparación independiente siete a ocho años anterior. Se usa solo
    # para informar de la coincidencia entre vuelos en un radio de 2 m.
    stat=[];escala=np.zeros((N,N),np.uint16)
    for k in [4572,4574]:
        p=directorio/('436_'+str(k)+'.laz')
        f=dict(archivo=p.name,sha256=sha(p),leidos=0)
        with laspy.open(p)as src:
            for n in src.chunk_iterator(600000):
                x=np.asarray(n.x)-437250;y=np.asarray(n.y)-4572050
                m=(np.abs(x)<750)&(np.abs(y)<750)&(np.asarray(n.withheld)==0)&(n.classification==5)
                f['leidos']+=int(m.sum())
                i=(x[m]+R).astype(int);j=(y[m]+R).astype(int)
                np.maximum.at(escala,(j,i),1)
        stat.append(f)
    np.save(destino/'Historico.npy',escala.astype(bool))
    escribir(destino/'Historico.json',dict(fuente='Segunda cobertura LiDAR-PNOA. Clase 5, sin withheld. Comparación de cobertura exclusivamente. Consultar también la fecha de cada hoja en Docs/Fuentes.md.',files=stat,celdas=int(escala.sum())))
    print('Segunda cobertura',stat,int(escala.sum()))
def preparar(muestras,nir,destino):
    origen=leer_muestras(muestras)
    info=leer(Path(__file__).with_name('Infrarrojo.json'))
    assert sha(nir)==info['sha256']
    ndvi=np.load(nir,mmap_mode='r')
    terrenos=terreno(abrir()['Terreno'])*.01
    m=origen['clase']==5
    q=origen[m];canal=ndvi[m].astype(np.float32)
    rojo=q['rgb'][:,0].astype(np.float32)
    p=np.column_stack([q[k]for k in ('E','N','Z')])*.001
    altura=suelo(terrenos,p);h=p[:,2]-altura
    ind=np.where((rojo>0)&(canal>0),(canal-rojo)/np.maximum(canal+rojo,1),-1)
    n=len(p)
    datos=np.empty(n,dtype=[('x','f4'),('y','f4'),('z','f4'),('h','f4'),('espectro','f4'),('multiple','u1'),('uno','u1'),('rgb','3u1'),('reservado','u1')])
    datos['x'],datos['y'],datos['z']=p.T
    datos['h']=h;datos['espectro']=ind
    datos['multiple']=q['n']>1;datos['uno']=q['ret']==1
    datos['rgb']=q['rgb']
    datos['reservado']=np.random.default_rng(128211).random(n)<.15
    np.save(destino/'Muestras.npy',datos)
    print('Ecos',n,'contraste',np.percentile(ind,[5,50,95]),'retornos múltiples',round(float((q['n']>1).mean()),3),flush=True)
if __name__=='__main__':
    nube,nir,historico,destino=map(Path,sys.argv[1:5])
    destino.mkdir(exist_ok=True,parents=True)
    preparar(nube,nir,destino)
    casas,calles,existente,marco=mascaras()
    np.savez(destino/'Mascaras.npz',casas=casas,calles=calles,existente=existente,marco=marco)
    print('Excluir',casas.sum(),calles.sum(),existente.sum(),flush=True)
    cosecha(historico,destino)
