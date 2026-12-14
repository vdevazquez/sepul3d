"""Comprobar el GLB redistribuible contra E y localizar todas las diferencias."""
from pathlib import Path
from collections import Counter
import json,sys,hashlib,math
import numpy as np
D=Path(__file__).resolve().parent
G=D.parents[1]
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
from leer_glb import primitivas
from Portales.cotejo import verificar
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def matriz(fichero):
    salida={}
    for nombre,v,n,c,t,idx in primitivas(fichero):
        q=np.c_[v,n,c,t].astype('<f4')[idx]
        q[q==0]=0
        assert np.isfinite(q).all()
        def canonico(tri):
            # La orientación se conserva. Un triángulo puede empezar por cualquier vértice.
            a,b,c=tri[0].tobytes(),tri[1].tobytes(),tri[2].tobytes()
            return min(a+b+c,b+c+a,c+a+b)
        salida[nombre.split(' · ')[0]]=Counter(canonico(r)for r in q)
    return salida
def puntos(contador):
    return np.frombuffer(b''.join(contador.elements()),'<f4').reshape(-1,3,11).astype(float)
def informe():
    E=G/'Castillo/Mirada/Corona/Reloj_E.glb'
    B=D/'Casa_del_Regidor.glb'
    f=leer(B.with_suffix('.json'))
    assert f['control_e']==sha(E)
    assert f['sha256_glb']==sha(B)
    assert f['sha256_blend']==sha(B.with_suffix('.blend'))
    assert f['esfera']==sha(D/'Esfera.json') and f['lectura']==sha(D/'Lectura.json')
    assert all(v['cuatro_trazos_en_cortes_comunes']['128']==4 for v in leer(D/'Esfera.json')['vistas'].values())
    X,Y=matriz(E),matriz(B)
    assert set(X)==set(Y) and len(X)==9
    d={'sha256_e':sha(E),'sha256_glb':sha(B),
       'metodo':'Igualdad por triángulos con posición, normal, color y UV y la misma orientación. Las altas y bajas se comprueban en coordenadas locales del paño y de la esfera.',
       'materiales':{},'diferencias':{}}
    anterior=[];nuevo=[]
    for k in X:
        old=puntos(X[k]-Y[k]);new=puntos(Y[k]-X[k])
        anterior.extend(old);nuevo.extend(new)
        d['materiales'][k]=dict(antes=X[k].total(),ahora=Y[k].total(),retirados=len(old),nuevos=len(new))
        if k not in ('Piedra','Metal'):assert len(old)==len(new)==0
        if k!='Metal':assert not len(old)
    assert len(anterior)==36 and len(nuevo)==2528,(len(anterior),len(nuevo))
    n=f['placa']
    T=np.array([3.34,9.36]);T/=np.linalg.norm(T);N=T[::-1]*[1,-1]
    P=np.array([47.35,-20.64])
    A=np.array([39.53,-28.32]);t=P-A;t/=np.linalg.norm(t);normal=t[::-1]*[1,-1]
    d['placa']=verificar(B,P+n['u_m']*T+n['d_m']*N,T,n['z_m'],1)
    co=math.cos(math.pi/6);si=math.sin(math.pi/6)
    for k,tri in (('eliminados',np.array(anterior)),('altas',np.array(nuevo))):
        v=tri[:,:,:3]
        u=(v[:,:,:2]-P)@T;a=(v[:,:,:2]-P)@N;z=v[:,:,2]
        uy=(v[:,:,:2]-A)@t;ay=(v[:,:,:2]-A)@normal
        r=(u-5.5105)*co-(z-88.853)*si
        b=-(u-5.5105)*si-(z-88.853)*co
        def dentro(q,x,y):return(q>=x)&(q<=y)
        cajas={
           'cuatro':(dentro(r,.32,.505)&(np.abs(b)<.077)&dentro(a,-.022,.005)),
           'uno':(dentro(u,4.233,4.395)&dentro(z,82.043,82.205)&dentro(a,-.008,.033)),
           'inscripcion':(dentro(u,3.588,4.19)&dentro(z,80.662,81.152)&dentro(a,.031,.036)),
           'calle':(dentro(uy,10.518,10.74)&dentro(z,81.867,82.322)&dentro(ay,.146,.151))}
        masks={k:v.all(1)for k,v in cajas.items()}
        assert np.all(np.sum(list(masks.values()),axis=0)==1)
        tot={k:int(mask.sum())for k,mask in masks.items()}
        if k=='eliminados':assert tot['cuatro']==len(tri)
        else:
            assert tot['cuatro']==72
            assert np.all(z>80.66)
            assert all(tot.values())
            nv=tri[:,:,3:6]
            g=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
            sup=np.linalg.norm(g,axis=1)
            assert np.all(sup>1.e-10)
            cociente=np.einsum('bij,bj->bi',nv,g/sup[:,None])
            assert cociente.min()>.996,float(cociente.min())
            d['calidad_altas']=dict(area_minima_m2=float(sup.min()*.5),coseno_min_normal=float(cociente.min()))
            # Cortes perpendiculares de la cara visible del numeral.
            ac=masks['cuatro']
            caras=ac & (a>-.0161).all(1)&(a<-.0159).all(1)
            separaciones={}
            for radio in (.36,.38,.40,.42,.44,.46):
                ts=[]
                for vx,vy in zip(r[caras],b[caras]):
                    for i,j in [(0,1),(1,2),(2,0)]:
                        if (vx[i]<radio)!=(vx[j]<radio):
                            ts.append(vy[i]+(vy[j]-vy[i])*(radio-vx[i])/(vx[j]-vx[i]))
                ts=sorted(ts)
                segmentos=np.array(ts).reshape(-1,2)
                grupos=[]
                for p,q in segmentos:
                    if grupos and grupos[-1][1]+.00001>=p:grupos[-1][1]=max(grupos[-1][1],q)
                    else:grupos.append([p,q])
                assert len(grupos)==4,(radio,grupos)
                separaciones[radio]=np.array(grupos).round(6).tolist()
            d['cortes_IIII_en_m']=separaciones
        d['diferencias'][k]=tot
    assert sum(q['antes']-q['retirados']for q in d['materiales'].values())==59840
    for prueba,campo in [('perfil','sha_ensayo'),('uv','sha_glb'),('secciones','sha_glb')]:
        fichero='control_'+prueba+'.json'
        a=leer(E.parent/fichero);b=leer(D/fichero)
        assert a.pop(campo)==sha(E) and b.pop(campo)==sha(B)
        assert a==b,prueba
    d['controles_identicos_sin_firma']=['perfil','uv','secciones']
    return d
if __name__=='__main__':
    q=informe()
    (D/'Contraste.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(q['diferencias'],q['calidad_altas'])
