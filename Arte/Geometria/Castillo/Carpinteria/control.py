"""Verifica desde el GLB orientado y sin cargar Blender los cambios de la puerta y el zócalo del Regidor."""
from pathlib import Path
import numpy as np,sys,json,os,struct,hashlib
D=Path(__file__).resolve().parent
G=D.parents[1]
sys.path[:0]=[str(G/'Castillo/Materiales'),str(G)]
sys.dont_write_bytecode=True
from leer_glb import primitivas
from contraste import trias,sha,leer
P=np.array([47.35,-20.64])
t=np.array([3.34,9.36]); t=t/np.linalg.norm(t);n=t[::-1]*[1,-1]
def local(x):
    return np.column_stack([(x[:,:2]-P)@t,(x[:,:2]-P)@n,x[:,2]])
def mallas(path):
    b=path.read_bytes()
    doc=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
    assert not doc.get('images')and not doc.get('textures')
    assert all(m['pbrMetallicRoughness'].get('baseColorFactor',[1]*4)==[1]*4 for m in doc['materials'])
    return {k.split(' · ')[0]:q for k,*q in primitivas(path)}
def resumir(malla):
    p,n,c,u,f=malla
    q=local(p)
    tolerancia=.000015
    dentro=((q>=[4.723,-.225,79.510]-tolerancia*np.ones(3))&(q<=[6.602,-.062,82.021]+tolerancia*np.ones(3))).all(1)
    campos=f[dentro[f].all(1)]
    pts=np.unique(campos)
    recorte=q[pts]
    a,b,d=p[campos].transpose(1,0,2)
    vn=np.cross(b-a,d-a)
    doble_area=np.linalg.norm(vn,axis=1)
    producto=(n[campos]*(vn/doble_area[:,None])[:,None,:]).sum(2)
    assert doble_area.min()>1.e-7 and producto.min()>.999
    assert np.abs(np.linalg.norm(n[pts],axis=1)-1).max()<2.e-5
    R={'caras':len(campos),'caja_m':np.array([recorte.min(0),recorte.max(0)]).tolist(),
        'area_minima_mm2':float(doble_area.min()*5.e5),'coseno_minimo':float(producto.min()),
        'esquinas_sin_UV_finitas':int((~np.isfinite(u[pts])).any(1).sum())}
    return R,trias([p,n,c,u,f[~dentro[f].all(1)]],11)

def evaluar():
    archivo=D/'Portada.glb'
    info=leer(archivo.with_suffix('.json'))
    anterior=G/'Castillo/Materiales/Fabrica.glb'
    for k,digest in info['fuentes'].items():assert sha(D/k)==digest,k
    assert sha(anterior)==info['antecedente']and sha(archivo)==info['sha256_glb']
    assert sha(archivo.with_suffix('.blend'))==info['sha256_blend']
    A=mallas(anterior);B=mallas(archivo)
    res={'antecedente':sha(anterior),'modelo':sha(archivo),'script':sha(Path(__file__)),
         'intactos':{},'bandas':[]}
    def bandas(d):
        p,n,c,u,f=d
        q=local(p)
        grupos=[]
        for t in info['anteriores']:
            x,X,y,Y,z,Z=t['caja']
            margen=.00006
            vertices=((q>=(np.array([x,y,z+78.88])-margen))&(q<=(np.array([X,Y,Z+78.88])+margen))).all(1)
            limite_inferior=(np.abs(p[f,2]-(z+78.88))<margen).all(1)
            limite_superior=(np.abs(p[f,2]-(Z+78.88))<margen).all(1)
            tapas=(~limite_inferior|(n[f[:,0],2]<-.999))&(~limite_superior|(n[f[:,0],2]>.999))
            grupos.append(vertices[f].all(1)&tapas)
        assert np.stack(grupos).sum(0).max()==1
        return grupos,trias([p,n,c,u,f[~np.any(grupos,axis=0)]],11)
    for k in A:
        if k=='Madera':
            res['madera_previa'],ta=resumir(A[k]);res['madera_actual'],tb=resumir(B[k])
            caja=np.array(res['madera_previa']['caja_m'])-np.array(res['madera_actual']['caja_m'])
            res['error_caja_madera_m']=float(np.abs(caja).max())
            assert res['error_caja_madera_m']<.000015
        elif k!='Sillería':
            ta,tb=trias(A[k],11),trias(B[k],11)
        else:
            ma,ta=bandas(A[k]);mb,tb=bandas(B[k])
            for i,(r,s)in enumerate(zip(ma,mb)):
                assert r.sum()==12,(i,r.sum(),s.sum())
                assert s.sum()==12+20*len(info['anteriores'][i]['juntas']),(i,r.sum(),s.sum())
                p,n,c,u,f=B[k];fc=f[s]
                a,b,d=np.transpose(p[fc],(1,0,2));norm=np.cross(b-a,d-a)
                dp=np.linalg.norm(norm,axis=1)
                a,b,d=np.transpose(u[fc],(1,0,2));ab=b-a;ad=d-a
                du=np.abs(ab[:,0]*ad[:,1]-ab[:,1]*ad[:,0])*9.9381*10.53
                z=np.einsum('ij,ikj->ik',norm/dp[:,None],n[fc])
                assert z.min()>.999
                assert u[fc].min()>=0 and u[fc].max()<=1
                assert np.min(du/dp)>.997
                assert np.max(du/dp)<1.003
                def caja(g,t):
                    q=local(g[0][np.unique(g[-1][t])])
                    return np.stack([q.min(0),q.max(0)])
                err=np.max(np.abs(caja(A[k],r)-caja(B[k],s)))
                assert err<.00006
                res['bandas'].append(dict(triangulos=int(s.sum()),error_caja_m=float(err),min_coseno=float(z.min()),
                    area_uv_sobre_malla=[float((du/dp).min()),float((du/dp).max())]))
        assert ta==tb,(k,(ta-tb).total(),(tb-ta).total())
        res['intactos'][k]=ta.total()
    totales=[sum(len(d[-1])for d in m.values())for m in (A,B)]
    assert totales==[62368,64676]and sum(res['intactos'].values())==59968
    res['triangulos_antes_y_despues']=totales
    (archivo.parent/'Malla.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Juntas',len(res['bandas']),'caras intactas',sum(res['intactos'].values()),'cambios',sum(x['triangulos']for x in res['bandas']))
if __name__=='__main__':evaluar()
