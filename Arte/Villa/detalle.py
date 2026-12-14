"""Etiquetas para la navegación a distancia. Se conservan sólidos completos.
Cada etiqueta enlaza por el nombre del material y por la disposición exacta
del índice glTF. No se toca el modelo original. No se usa para la colisión.
"""
from pathlib import Path
import numpy as np
import sys,hashlib,struct,json,base64,csv
import zstandard as zstd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
raiz=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(raiz/'Arte/Luz'))
from vigentes import mallas
def leer(path):
    datos=path.read_bytes()
    n=struct.unpack_from('<I',datos,12)[0]
    doc=json.loads(datos[20:20+n])
    def acceso(i):
        a=doc['accessors'][i];buff=doc['bufferViews'][a['bufferView']]
        k=28+n+buff.get('byteOffset',0)+a.get('byteOffset',0)
        tipo={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        assert 'byteStride'not in buff
        return np.frombuffer(datos,dtype=tipo,count=a['count']*(3 if a['type']=='VEC3' else 1),offset=k).reshape(-1,3)
    for nodo in doc['nodes']:
        if 'mesh' not in nodo:continue
        assert np.allclose(nodo.get('scale',[1,1,1]),1)
        for t in doc['meshes'][nodo['mesh']]['primitives']:
            yield doc['materials'][t['material']]['name'],acceso(t['attributes']['POSITION']),acceso(t['indices']).astype(int)
def clasificar(p,t):
    # Reunir únicamente vértices 3D idénticos aunque las caras tengan normales
    # y UV distintas. Dos sólidos que se tocan se conservan o se retiran juntos.
    _,mapa=np.unique(p,axis=0,return_inverse=True)
    mapa=mapa.ravel()
    f=mapa[t]
    n=int(f.max())+1
    A=coo_matrix((np.ones(f.size,dtype=np.uint8),(f.ravel(),np.roll(f,1,axis=1).ravel())),shape=(n,n))
    num,c=connected_components(A,directed=False)
    assert np.max(np.ptp(c[f],axis=1))==0
    piezas=c[mapa];tri=c[f[:,0]]
    ma=np.full((num,3),-np.inf)
    mi=np.full_like(ma,np.inf)
    np.maximum.at(ma,piezas,p)
    np.minimum.at(mi,piezas,p)
    dim=np.sort(ma-mi,axis=1)
    diagonal=np.linalg.norm(dim,axis=1)
    u=p[t]
    s=np.linalg.norm(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]),axis=1)*.5
    superficie=np.bincount(tri,weights=s,minlength=num)
    # La envolvente de una barandilla se conserva mientras ocupe pantalla
    # aunque sus barras finas sean más largas que un recerco.
    alcance=np.minimum(diagonal,1.51*np.sqrt(superficie*.52)+dim[:,1]*.30)
    proteccion=(diagonal>3.64)&(superficie>1.16)
    niveles=np.digitize(alcance,[.148,.406,.976])
    niveles[proteccion]=3
    return niveles[tri],num
def construir(destino):
    datos={};filas=[];primitivas=0
    for archivo in mallas()+[raiz/'Arte/Geometria/Techos/Casco_2025.glb']:
        for name,p,t in leer(archivo):
            primitivos,num=clasificar(p,t)
            if name in datos:raise ValueError(name)
            n=len(t)
            niveles=[int(sum(primitivos>=d)) for d in range(4)]
            filas.append([archivo.name,name,num,*niveles])
            primitivas+=1
            if min(niveles)==n:continue
            bits=np.pad(primitivos,(0,(-n)%4)).reshape(-1,4)
            r=np.sum(bits<<np.array([0,2,4,6]),axis=1).astype('u1')
            mascara=zstd.ZstdCompressor(level=18).compress(r.tobytes())
            datos[name]=[n,base64.b64encode(mascara).decode('ascii')]
            assert np.array_equal(((r[:,None]>>np.array([0,2,4,6]))&3).ravel()[:n],primitivos)
    destino.mkdir(exist_ok=True,parents=True)
    with (destino/'Niveles.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f,delimiter=';');w.writerow(['GLB','material','componentes','integro','cercano','medio','lejano']);w.writerows(filas)
    data=json.dumps(datos,ensure_ascii=False,separators=(',',':'))+'\n'
    (destino/'Detalle.json').write_text(data,encoding='utf-8')
    print(primitivas,'primitivas',len(datos),'mallas reducibles',np.sum(np.array([q[-5:] for q in filas]),axis=0),'bytes',len(data))
if __name__=='__main__':construir(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'Exterior')
