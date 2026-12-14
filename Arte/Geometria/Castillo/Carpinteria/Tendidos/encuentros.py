"""Cruces de las caras reales del GLB y de sus dos vanos, aparte del eje de validación."""
from pathlib import Path
import numpy as np,sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from control import mallas as pares,trias,sha,local
from obstaculos import mallas
D=Path(__file__).resolve().parent
def clave(t):return tuple(sorted(v.tobytes()for v in np.asarray(t,dtype='<f4')))
def encuentros(a,b):
    # Cada lado de cada triángulo de A contra las caras de B y viceversa.
    # Se excluyen pares paralelos coplanares. La constatación de un contacto
    # exige un cruce en 3D y un punto en el interior de ambas figuras.
    lo,hi=b.min(1),b.max(1)
    i,j=[],[]
    for k,t in enumerate(a):
        f=np.flatnonzero(((lo<=t.max(0)+1e-6)&(hi>=t.min(0)-1e-6)).all(1))
        if f.size:i.extend([k]*len(f));j.extend(f)
    if not i:return np.empty((0,3))
    x,y=a[i],b[j]
    pts=[]
    for arista,cara in [(x,y),(y,x)]:
        origen=cara[:,0]
        u,v=cara[:,1]-origen,cara[:,2]-origen
        def dot(p,q):return np.einsum('ij,ij->i',p,q)
        for k in range(3):
            punto=arista[:,k];d=arista[:,(k+1)%3]-punto
            h=np.cross(d,v)
            det=dot(u,h)
            s=punto-origen
            g=np.cross(s,u)
            with np.errstate(divide='ignore',invalid='ignore'):
                r=dot(s,h)/det
                w=dot(d,g)/det
                t=dot(v,g)/det
                ok=(np.abs(det)>1.e-12)&(r>=-1.e-6)&(w>=-1.e-6)&(r+w<=1.000001)&(t>=-1.e-6)&(t<=1.000001)
            pts.extend(punto[ok]+d[ok]*t[ok,None])
    if not pts:return np.empty((0,3))
    return np.unique(np.array(pts).round(6),axis=0)
def informe():
    estado=json.loads((D/'Tendido.json').read_text(encoding='utf-8'))
    assert sha(D/'Tendido.glb')==estado['sha256_glb']
    A=pares(D.parent/'Portada.glb')['Metal']
    B=pares(D/'Tendido.glb')['Metal']
    base=trias(A,11)
    proyecto=trias(B,11)
    def leer(tr):
        return np.array([np.frombuffer(t,'<f4').reshape((3,11))[:,:3]for t in tr.elements()],float)
    retiradas={clave(t)for t in leer(base-proyecto)}
    assert len(retiradas)==28
    caras=leer(proyecto-base)
    assert len(caras)==500
    entorno=[]
    for k,b in mallas():
        if k=='Castillo Metal':
            sin=[t for t in b if clave(t)not in retiradas]
            assert len(sin)==len(b)-len(retiradas)
            b=np.array(sin)
        entorno.append((k,b))
    datos={'script':sha(Path(__file__)),'lote':sha(D/'Tendido.glb'),'metodo':'Aristas contra caras en ambas direcciones. Se excluyen pares de planos paralelos. Se prueban las superficies del Castillo, Esquina25 y Norte en el recinto local después de retirar la varilla sustituida.',
        'caras_anteriores_retiradas':len(retiradas),'caras_nuevas':len(caras),'componentes':{},'encuentros_mutuos':[]}
    nodos={}
    for nombre,r in estado['tramos'].items():
        xyz=np.asarray(r['xyz'])
        dst=np.linalg.norm(caras[:,:,None,:]-xyz[None,None,:,:],axis=3)
        idx=(np.min(np.abs(dst-r['radio_m']),axis=2)<.000015).all(1)
        assert idx.sum()==12*(len(xyz)-1)+8,(nombre,idx.sum())
        nodos[nombre]=caras[idx]
        contactos=[]
        for k,b in entorno:
            q=encuentros(caras[idx],b)
            if not len(q):continue
            extremos=np.linalg.norm(q[:,None,:]-xyz[[0,-1]][None,:,:],axis=2)
            mas_lejos=float(extremos.min(1).max())
            contactos.append({'parte':k,'puntos_distintos':len(q),'extremo_mas_proximo':int(extremos.min(0).argmin()),'distancia_maxima_m':round(mas_lejos,6)})
            if k=='Castillo Sillería':
                p=local(q)
                contactos[-1].update(caja_contacto_en_fachada_m=np.array([p.min(0),p.max(0)]).round(6).tolist())
                if nombre=='Cornisa':
                    # Cara exterior del resalto de piedra a V=0,195 m.
                    q=local(caras[idx].reshape((-1,3)))
                    q=q[(q[:,0]>9.80)&(q[:,2]>85.4445)]
                    contactos[-1]['entrada_maxima_por_el_filo_m']=round(float(.195-q[:,1].min()),6)
            if nombre in ('Trigo','Barbacana'):assert mas_lejos<.12,(nombre,k,mas_lejos)
        if nombre in ('Trigo','Barbacana'):assert {c['extremo_mas_proximo']for c in contactos}=={0,1}
        datos['componentes'][nombre]={'triangulos':int(idx.sum()),'contactos':contactos}
    assert sum(map(len,nodos.values()))==500
    for i,(k,a)in enumerate(nodos.items()):
        for j,(n,b)in enumerate(nodos.items()):
            if i>=j:continue
            q=encuentros(a,b)
            if len(q):datos['encuentros_mutuos'].append({'par':[k,n],'puntos_distintos':len(q)})
    assert len(datos['encuentros_mutuos'])==2
    assert {frozenset(c['par'])for c in datos['encuentros_mutuos']}=={frozenset(['Trigo','Empalme']),frozenset(['Cornisa','Barbacana'])}
    (D/'Encuentros.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    for k,v in datos['componentes'].items():print(k,v)
    print(datos['encuentros_mutuos'])
if __name__=='__main__':informe()
