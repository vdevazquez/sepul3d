"""Comprobación exacta de los triángulos existentes en el GLB integrado, con orden y materiales."""
from base import *
G=P/'Arte/Geometria'
campos=['POSITION','NORMAL','COLOR_0','TEXCOORD_0']
def leer_lote(f):
    b=Path(f).read_bytes()
    m,v,l,ll,t=struct.unpack_from('<4s4I',b,0)
    assert m==b'glTF' and v==2 and l==len(b)
    d=json.loads(b[20:ll+20])
    inicio=28+ll
    assert not d.get('images') and not d.get('textures')
    def atributo(i):
        a=d['accessors'][i]
        u=d['bufferViews'][a['bufferView']]
        n={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        tipo=np.dtype({5123:'<u2',5125:'<u4',5121:'u1',5126:'<f4'}[a['componentType']])
        o=inicio+u.get('byteOffset',0)+a.get('byteOffset',0)
        return np.ndarray((a['count'],n),tipo,b,o,(u.get('byteStride',tipo.itemsize*n),tipo.itemsize))
    salida={}
    for nodo in d['nodes']:
        assert not any(k in nodo for k in ['rotation','scale','matrix'])
        prim=d['meshes'][nodo['mesh']]['primitives']
        for mat in prim:
            nombre=d['materials'][mat['material']]['name'].split(' · ')[0]
            assert nombre not in salida
            idx=atributo(mat['indices']).reshape(-1,3)
            attrs={k:atributo(mat['attributes'][k])[idx]for k in campos}
            assert all(np.isfinite(a).all() for a in attrs.values())
            salida[nombre]=dict(caras=attrs,t=np.array(nodo['translation']),n=len(idx))
    return salida

def matriz(q):return np.concatenate([q['caras'][k]for k in campos],axis=2)
def huella(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def comparar(antes,despues):
    p=leer_lote(antes);q=leer_lote(despues)
    assert set(q)==set(p)|{'Mampostería clara'}
    assert set(q)-set(p)=={'Mampostería clara'}
    grupos={};nueva=[]
    for key,w in q.items():
        n=0
        if key in p:
            o=p[key];n=o['n']
            assert np.array_equal(o['t'],w['t'])
            prev=matriz(o);act=matriz(w)[:n]
            falla={k:int(np.count_nonzero(np.any(o['caras'][k]!=w['caras'][k][:n],axis=(1,2)))) for k in campos}
            assert huella(prev)==huella(act),(key,falla)
            grupos[key]=dict(antes=n,ahora=w['n'],diferencias=falla,sha256_anteriores_inalterados=huella(prev))
        else:grupos[key]=dict(antes=0,ahora=w['n'])
        f=w['caras']['POSITION'][n:]+w['t']
        if len(f):
            nueva.append(f[:,:,[0,2,1]]*[1,-1,1])
    f=np.vstack(nueva)
    X=f.reshape(-1,3)
    l=leer(Path(despues).with_suffix('.json'))
    assert l['malla']['triangulos']==sum(v['n']for v in q.values())
    assert l['sustituye_visual']==[556] and l['sobre_parte']==[] and not l.get('mobiliario')
    y=np.array(parts[556][1][0])[[6,5,4]]
    tangent=(y[1]-y[0])/np.linalg.norm(y[1]-y[0])
    normal=tangent[[1,0]]*[1,-1]
    a=(X[:,:2]-y[0])@tangent;b=(X[:,:2]-y[0])@normal;z=X[:,2]
    # Toda la teja que vuela sobre el cuerpo posterior queda varios metros por encima de él.
    tr=(b>.19)&(z<83.5)
    v=Polygon(parts[554][1][0])
    qmin=sh.distance(sh.points(X[tr,:2]),v).min()
    assert qmin>.095
    tejado=(b>.19)&(z>=83.5)&sh.intersects_xy(v,*X[:,:2].T)
    altura_min=min(z[tejado])
    assert altura_min>83.9
    pie=(z<77.5);sal=max(b[pie])
    assert sal<.17
    return dict(criterio='Mismo nodo, orden, material, orientación y representación binaria de cada triángulo previo. Se verifica la posición, normal, color y UV en sus tres vértices.',
     sha256_anterior=sha(antes),sha256_actual=sha(despues),antes=[sum(w['n']for w in p.values()),len(p)],actual=[l['malla']['triangulos'],len(q)],
     miembros=grupos,nuevas=len(f),huella=niveles(z),saliente_bajo_77_5_m=r(sal),
     balcon_mas_proximo_a_0554_m=r(qmin),min_z_teja_sobre_0554_m=r(altura_min),minimo_sobre_rejilla_en_vuelos_m=r(min(z[tr]-suelo(*X[tr,:2].T))))
if __name__=='__main__':
    if len(sys.argv) not in(2,3):raise SystemExit('Uso: python union.py [Alfonso_ensayo.glb] salida.json')
    nueva=Path(sys.argv[1]) if len(sys.argv)==3 else G/'Alfonso_ensayo.glb'
    guardar(sys.argv[-1],comparar(G/'Portales/Corral/Control/Alfonso_H06.glb',nueva))
