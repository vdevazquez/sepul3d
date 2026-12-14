"""Comparación de visibilidad de las dos variantes y del revestimiento aislado.
Usa el primer triángulo de la geometría estática, sin personajes, ambiente, gráfico o sombras.
"""
import ctypes,json,tempfile,sys,math,subprocess,csv
import numpy as np
from pathlib import Path
from collections import Counter
d=Path(__file__).resolve().parent;g=d.parents[1];arte=g.parent
sys.path.insert(0,str(g))
from Presencia import ensayo as e
def marcar(t,id):
    return np.ascontiguousarray(t,dtype='d'),np.full(len(t),id,dtype='i')
def glb(p):return np.concatenate([t for t,_ in e.lote(p,[],False)])
def nueva(t,src):
    m=object.__new__(e.Escena)
    m.comp=src
    m.t=np.ascontiguousarray(np.concatenate([q for q,_ in t]),dtype='d')
    m.k=np.ascontiguousarray(np.concatenate([v for _,v in t]),dtype='i')
    return m
def material(p):
    q=e.leer(d/'Junta.json')
    N=np.r_[q['espacio']['N'],0.]
    v=np.asarray(q['puntos'])
    exterior=np.concatenate([v-q['salida_m']*N,v+q['entrada_m']*N])
    vecinos=(p.min(axis=1)[:,1]<48)
    K=np.where(vecinos)[0]
    arr=np.min(np.linalg.norm(p[K].reshape(-1,3)[:,None]-exterior[None],axis=2),axis=1).reshape(-1,3)
    fg=np.zeros(len(p),dtype=bool)
    fg[K[arr.max(axis=1)<.00001]]=True
    assert fg.sum()==2*(len(exterior)-2)
    eje=((p[fg].mean(axis=1)[:,:2]-q['espacio']['O'])@q['espacio']['T'])
    ids=np.argmin(np.linalg.norm(p[fg].reshape(-1,3)[:,None]-exterior[None],axis=2),axis=1).reshape(-1,3)
    situaciones=np.where(ids.max(1)<len(v),0,np.where(ids.min(1)>=len(v),1,2))
    return fg,situaciones
def principal():
    with tempfile.TemporaryDirectory()as temp:
        p=Path(temp)/'vis.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(e.base/'proyeccion.cpp'),'-o',str(p)],check=True)
        leer=e.Escena(ctypes.CDLL(str(p)))
    k=sum(len(t)for t,j in e.originales());leer.k[:k]=2
    for nom,s in e.control.items():
        n=s['triangulos']
        leer.k[k:k+n]=-1 if nom in ('Barbacana','Remate','Merlones')else 2
        k+=n
    leer.k[k:]=1
    filtro=(leer.k!=-1)&np.all(np.abs((leer.t[:,0,:2]-[24,43]))<[64,76],axis=1)
    comun=leer.t[filtro],leer.k[filtro]
    campos=['Barbacana','Remate']
    A=[(d/'Control'/(n+'.glb'))if(d/'Control'/(n+'.glb')).exists()else g/(n+'_ensayo.glb')for n in campos]
    B=[d/(n+'_estudio.glb')for n in campos]+[arte/'Precision/Paso591/Merlones/Merlones_ensayo.glb']
    t0=[marcar(glb(p),i+3)for i,p in enumerate(A)]
    t1=[marcar(glb(p),i+3)for i,p in enumerate(B)]
    R=t1[1][0]
    mask,tipos=material(R)
    A0=nueva([comun,*t0],leer.comp)
    B0=nueva([comun,t1[0],marcar(R[~mask],4),t1[2]],leer.comp)
    C0=nueva([comun,t1[0],marcar(R[~mask],4),t1[2],marcar(R[mask],6)],leer.comp)
    tag=10000
    terreno=np.where(B0.k==1)[0]
    normal=lambda f:np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
    unidad=lambda n:n/np.maximum(1.e-14,np.linalg.norm(n,axis=1))[:,None]
    nt=unidad(normal(B0.t[terreno]))
    ns=unidad(normal(R[mask]))
    B0.k[terreno]=np.arange(len(terreno))+tag
    C0.k[C0.k==6]=np.arange(mask.sum())+tag
    riesgos=[]
    poses=e.leer(g/'Planeamiento/Poses_AK.json')['poses']
    registros=[];cambio=Counter();n=0.;pmin=[];pmax=[]
    def ver(m,r):return m.ver(r['xyz'],r['yaw'],r['pitch'],1024,576,r['fov'],r['far'])[:2]
    for r in poses:
        a,av=ver(A0,r);b,bv=ver(B0,r);c,cv=ver(C0,r)
        affected=c>=tag
        ids_material=c[affected]-tag
        ids_terreno=b[affected]-tag
        c[affected]=6;b[b>=tag]=1
        assert not np.any((b!=c)&~affected)
        cambio.update(b[affected].tolist())
        terreno=affected&(b==1)
        delta=1/bv[terreno]-1/cv[terreno]
        if len(delta):
            pmin.append(float(delta.min()));pmax.append(float(delta.max()))
            assert np.all(delta>=0)
        estado=tipos[ids_material]
        distancia_frente=delta[estado[ids_terreno>=0]==0]
        if len(distancia_frente):riesgos.append(float(distancia_frente.min()))
        ix=ids_terreno>=0
        paralelos=np.sum(ns[ids_material[ix]]*nt[ids_terreno[ix]],axis=1)
        difc=(a!=c)|(np.abs(av-cv)>.00001)
        n+=a.size
        fila={'segundo':r['segundo'],'progreso_m':r['progreso_m'],'pixeles_con_cambio':int(difc.sum()),'porcentaje_con_cambio':round(float(difc.mean()*100),4),
              'primera_cara_barbacana':int((c==3).sum()),'primera_cara_0585':int((c==4).sum()),'primera_cara_merlones':int((c==5).sum()),'primera_cara_junta':int(affected.sum()),
              'junta_sobre_terreno':int(terreno.sum()),'junta_sobre_otras':int((affected&~terreno).sum()),
              'delta_minimo_terreno_mm':round(float(delta.min()*1e3),3)if len(delta)else None,
              'delta_menor_05mm':int((delta<.0005).sum()),
              'en_frontal_menor_05mm':int((distancia_frente<.0005).sum()),
              'casi_coplanares':int(((delta<.0005)&(np.abs(paralelos)>.995)).sum()),
              'frontal':int(np.sum(estado==0)),'interior':int(np.sum(estado==1)),'canto':int(np.sum(estado==2))}
        registros.append(fila)
    with (d/'Cambio.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=fila.keys(),delimiter=';');w.writeheader();w.writerows(registros)
    cols=['primera_cara_junta','junta_sobre_terreno','junta_sobre_otras','delta_menor_05mm','en_frontal_menor_05mm','casi_coplanares','frontal','interior','canto']
    resumen={k:sum(r[k]for r in registros)for k in cols}
    resumen.update(minimo_frontal_mm=round(min(riesgos)*1e3,4),delta_axial_minimo_mm=round(min(pmin)*1e3,4),delta_axial_maximo_mm=round(max(pmax)*1e3,4))
    doc=dict(camaras=e.sha(g/'Planeamiento/Poses_AK.json'),ancho=1024,alto=576,distancia_geometria_incluida_m=[64,76],centro=[24,43],
        A={p.name:e.sha(p)for p in A},B={p.name:e.sha(p)for p in B},muestras=int(n),recorrido_s=[poses[0]['segundo'],poses[-1]['segundo']],
        metodo='A, versión anterior. B, ambas fachadas y merlones con las 92 caras del revestimiento excluidas. C, mismo conjunto con la junta. Se mide la primera cara en el centro de cada píxel. El cambio A a C significa sustitución visible de lote o diferencia de profundidad inversa mayor de 0,00001.',
        alcance='Cámaras AK cada 0,5 s, solo geometría estática dentro del rectángulo indicado. La prueba no detecta defectos de control, sombras o precisión del dispositivo. Se señala riesgo de coplanaridad si la proximidad axial es inferior a 0,5 mm y el producto escalar absoluto de las normales unitarias supera 0,995. Las intersecciones transversales de los cantos se cuentan separadas.',
        resumen=resumen,antes_de_junta={['cielo','terreno','otros','barbacana','remate','merlones'][k]:v for k,v in cambio.items()},
        tomas=[r for r in registros if r['segundo'] in (60,75)])
    e.guardar(d/'Cambio.json',doc)
    print('capas',doc['antes_de_junta'],resumen)
if __name__=='__main__':principal()
