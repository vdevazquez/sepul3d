"""Intersección con los triángulos a la altura de cámara del final de la Subida."""
from control import *
from sitio import A
import ctypes,subprocess,tempfile
from pathlib import Path
from camara import poses
def compilar():
    with tempfile.TemporaryDirectory() as d:
        lib=Path(d)/'visor.so'
        subprocess.run(['c++','-O2','-shared','-fPIC','-std=c++17',str(A.base/'proyeccion.cpp'),'-o',str(lib)],check=True)
        src=ctypes.CDLL(str(lib))
    c=src.evaluar;I=ctypes.c_int;P=ctypes.c_void_p;D=ctypes.c_double
    c.restype=None;c.argtypes=[I,P,P,I,I,P,D,D,D,P,P]
    return c
def vision(c,bloques):
    a=A.Escena.__new__(A.Escena)
    a.comp=c
    a.t=np.ascontiguousarray(np.concatenate([v for v,k in bloques]),dtype=np.float64)
    a.k=np.ascontiguousarray(np.concatenate([np.broadcast_to(k,(len(v),))for v,k in bloques]),dtype=np.int32)
    return a
def superficies():
    src=A.base.parent/'recortes.py'
    sys.path.insert(0,str(src.parent))
    from recortes import sources
    sal=[]
    for p in sources:
        par=json.loads(p.read_text())
        sal.append(par)
    g=np.array(leer('../../../../../Nube/suelo2025.json'))
    i,j=np.mgrid[182:254,98:226]
    i=i.ravel();j=j.ravel()
    def f(y,x):return np.c_[.5*x-152.5,152.5-.5*y,g[y,x]]
    a,b,c,d=f(i,j),f(i+1,j),f(i,j+1),f(i+1,j+1)
    parches=[leer('Rasante_estudio.json'),leer('Encaje_estudio.json')]
    extra=set(y*1000+x for p in parches for y,x in p['celdas'])
    for modo in (False,True):
        piezas=sal+parches if modo else sal
        l={y*1000+x for p in piezas for y,x in p['celdas']}
        ids=i*1000+j
        m=np.array([k not in l for k in ids])
        tipo=np.array([2 if k in extra else 1 for k in ids[m]])
        bloques=[(np.stack([a[m],b[m],c[m]],axis=1),tipo),(np.stack([b[m],d[m],c[m]],axis=1),tipo)]
        for p in piezas:
            v=np.asarray(p['vertices'],np.float32)[np.int32(p['triangulos'])[:,:3]]
            if np.min(v[:,:,0])> -38:continue
            bloques.append((v,2 if p in parches else 1))
        yield bloques
def construcciones():
    templo=P/'../../../../Referencias/Salvador_ensayo.glb'
    sol=[]
    for j,(t,k) in enumerate(A.lote(templo,[],False)):
        s,e=se(t.mean(axis=1)[:,:2]).T
        z=t.mean(axis=1)[:,2]
        tag=np.where(s>2,np.where(e>.35,4,5),6)
        if j==1:tag=np.full(len(s),7)
        sol.append((t,tag))
    for t,k in A.lote(P/'../../../Pretil_ensayo.glb',[],False):sol.append((t,8))
    frentes=[]
    for j,(t,k) in enumerate(A.lote(R/'Apoyo_levante.glb',[],False)):
        if j==0:
            e=se(t.mean(axis=1)[:,:2])[:,1]
            tag=np.argmin(abs(e[:,None]-np.array([f['e']for f in D['levante']['frentes']])),axis=1)+10
            assert all((tag==k).sum()==2 for k in range(10,16))
        else:tag=15+j
        frentes.append((t,tag))
    return sol,frentes
def medir(c,ps):
    g0,g1=superficies();sol,frentes=construcciones()
    bloques=[frentes,sol+frentes,g0+sol+frentes,g1+sol+frentes,g0+sol,g1+sol]
    opticas=[vision(c,b)for b in bloques]
    nombres={1:'suelo',2:'retal',4:'abside',5:'hastial',6:'galeria',7:'metal',8:'pretil',16:'pisos',17:'costados'}
    for k in range(6):nombres[k+10]='tabica_'+str(k+1)
    def ver(m,p):
        return m.ver(p[:3],p[3],p[4],1024,576,56.,104.)[0]
    def cantidad(img,k):
        return int(np.count_nonzero(img==k))
    def contar(img):
        return [cantidad(img,k)for k in range(10,16)]
    out={}
    for clave,p in ps.items():
        f,a,b,d,o,n=[ver(m,p)for m in opticas]
        tab=(f>=10)&(f<16)
        delta=f!=d
        det={nombres[int(k)]:int(v)for k,v in zip(*np.unique(d[tab&delta],return_counts=True))if k in nombres}
        actual={nombres[int(k)]:int(v)for k,v in zip(*np.unique(o[tab],return_counts=True))if k in nombres}
        info=dict(pose=p,tabicas_solas=contar(f),con_muros=contar(a),con_terreno_anterior=contar(b),con_retal=contar(d),oculto=det,ocupa_hoy=actual,
            total_visible=sum(contar(d)),gris_actual=cantidad(o,2),gris_tras_retal=cantidad(n,2),gris_con_seis=cantidad(d,2),
            planos_propuestos=cantidad(d,16),cantos_propuestos=cantidad(d,17),area_cambiada_sobre_base=int(np.sum(o!=d)))
        out[clave]=info
        print(clave,info['tabicas_solas'],info['con_retal'],info['oculto'],'gris',info['gris_actual'],info['gris_con_seis'],flush=True)
    return out
if __name__=='__main__':
    lect=leer('Marcha.json')['ambos']['guiadas']
    salida=next(k for k in lect if k['ruta']=='subida'and k['sentido']==1 and k['camara']=='ojos')['vistas']
    ps=poses()
    for k,t in enumerate(salida[:-1]):ps[f'PI47_menos_{len(salida)-1-k}']=t['pose']
    c=compilar();v=medir(c,ps)
    if '--guardar'in sys.argv:
        guardar('Visibilidad.json',dict(alcance='Cámara a 1,65 m a pie en 1024 por 576, sin vegetación, personajes ni edificios distantes. Geometría opaca del templo, pretil, terreno y los seis frentes por separado. La visibilidad de cada tabica se obtiene por píxeles a profundidad mínima, con prueba bilateral de los triángulos. La clasificación de hastial, galería y ábside depende del centro de cada triángulo y su sección de procedencia.',vistas=v))
