"""Contraste de visibilidad de las masas de copa con el primer impacto y cada cámara real del juego."""
from ramaje import *
import ctypes as ct,base64,gzip,struct
MURO_GLB=Path(os.environ.get('MURO_GLB',S/'Margen_ensayo.glb'))
class Rayos:
    def __init__(self,t,uv,k,a):
        lib=ct.CDLL(str(TMP/'inter.tmp.so'))
        self.lib=lib
        I,P,D=ct.c_int,ct.c_void_p,ct.c_double
        lib.crear.argtypes=[P,P,P,I,I,P]
        lib.crear.restype=P;lib.liberar.argtypes=[P];lib.liberar.restype=None
        lib.rayos.argtypes=[P,I,P,P,D,P,P];lib.rayos.restype=None
        t=np.ascontiguousarray(t,np.float64);uv=np.ascontiguousarray(uv,np.float64)
        k=np.ascontiguousarray(k,np.int32);a=np.ascontiguousarray(a,np.uint8)
        self.m=len(k)
        assert self.m>0 and t.size==self.m*9 and uv.size==self.m*6 and len(a)**2==a.size
        assert np.isfinite(t).all() and np.isfinite(uv).all()
        self.ctx=lib.crear(t.ctypes.data,uv.ctypes.data,k.ctypes.data,self.m,len(a),a.ctypes.data)
    def __del__(self):
        if hasattr(self,'ctx')and self.ctx:
            self.lib.liberar(self.ctx)
            self.ctx=None
    def lanzar(self,p,d,t=1.,ini=0.):
        p=np.ascontiguousarray(p,np.float64)
        d=np.ascontiguousarray(np.broadcast_to(d,p.shape),np.float64)
        x=np.broadcast_to(t,(len(d),)).astype(np.float64,copy=True)
        c=np.zeros(len(p),np.int32)
        assert p.ndim==2 and d.shape==p.shape and p.shape[1]==3
        self.lib.rayos(self.ctx,len(p),p.ctypes.data,d.ctypes.data,ini,x.ctypes.data,c.ctypes.data)
        return x,c
def volumetria(nombre='Follaje.tmp.json',nivel=0,largo=1.):
    d=leer(TMP/nombre)
    niv=d['niveles'][nivel]
    b=np.asarray(d['ramas']['xyz'])
    m=b[np.array(d['ramas']['tri']).reshape(-1,3)]
    a=np.frombuffer(base64.b64decode(d['alpha']),np.uint8).reshape(d['tam'],d['tam'])
    g=np.array(d['hoja']['tri']).reshape(-1,3)
    l=np.concatenate(niv['grupos'],axis=0)
    if largo!=1.:l=(l-l[:,4:5,:])*largo+l[:,4:5,:]
    u=np.array(d['hoja']['uv']).reshape(-1,2)[g]
    t=l[:,g].reshape(-1,3,3)
    uv=np.concatenate([np.tile(u,(len(l),1,1)),np.zeros((len(m),3,2))])
    k=np.r_[np.ones(len(t)),np.full(len(m),2.)]
    return Rayos(np.vstack([t,m]),uv,k,a),l.reshape(-1,3),b
def placa():
    d=MURO_GLB.read_bytes()
    fin=20+struct.unpack_from('<I',d,12)[0];j=json.loads(d[20:fin])
    def leer0(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
        code={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        h={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        return np.frombuffer(d,dtype=code,offset=fin+8+a.get('byteOffset',0)+v.get('byteOffset',0),count=h*a['count']).reshape(-1,h)
    caras=[]
    for nodo in j['nodes']:
        for p in j['meshes'][nodo['mesh']]['primitives']:
            puntos=leer0(p['attributes']['POSITION'])+np.asarray(nodo.get('translation',[0]*3))
            idx=leer0(p['indices']).reshape(-1,3)
            m=puntos[:,[0,2,1]]*[1,-1,1];caras.extend(m[idx])
    return Rayos(np.asarray(caras),np.zeros((len(caras),3,2)),np.full(len(caras),3),np.zeros((1,1)))
def camara(f,r,u):
    p=np.array(json.load(gzip.open(TMP/(f+'.json.gz'))))
    idx=p[:,0].astype(int)
    lens=p[:,5:8];apoyo=p[:,2:5].copy();apoyo[:,2]+=1.38
    mascara=p[:,-1]<.5
    # Contacto exacto entre ojos y lente, tanto con el cuerpo visible como cuando ya se oculta.
    t,k=r.lanzar(lens,apoyo-lens)
    v,b=u.lanzar(lens,apoyo-lens)
    # Otros puntos de control de la figura en el mismo fotograma.
    extra=np.zeros(len(lens),bool)
    for z in [-.92,-.47,.23]:
        e=apoyo.copy();e[:,2]+=z
        _,j=r.lanzar(lens,e-lens)
        extra|=j>0
    # Probar las seis direcciones ortogonales ante la lente y los contactos entre fotogramas del mismo giro.
    cerca=np.zeros(len(lens),bool);sucesiva=np.zeros_like(cerca)
    for d in np.r_[np.eye(3),-np.eye(3)]:
        _,j=r.lanzar(lens,d,.10)
        cerca|=j>0
    _,j=r.lanzar(lens[:-1],lens[1:]-lens[:-1])
    sucesiva[1:]=(idx[1:]==idx[:-1])&(j>0)
    def ficha(x):
        vector=lambda z:cta(z&x)
        return dict(poses=cta(x),actor_visible=cta(x&mascara),foliage_ante_actor=vector((k>0)&mascara),entre_actor_y_lente=vector(k>0),madera_ante_lente=vector(k==2),cuerpo_oculto_parcial=vector(extra&mascara),murete=vector(b>0),cerca_lente=vector(cerca),entre_fotogramas=vector(sucesiva))
    g={str(i):ficha(idx==i)for i in np.unique(idx)}
    problemas=np.flatnonzero((k>0)|(b>0)|cerca|sucesiva|(extra&mascara))
    return dict(total=ficha(idx>=0),por_caso=g,incidencias=len(problemas),ejemplos=red(p[problemas[:8]],4))
def pulso(w):
    i=np.flatnonzero(w.uno&w.multi&w.region(67,94,-10,12))
    # Asociar últimos por el mismo tiempo de pulso local, sin suponer orden de almacenamiento.
    last=np.flatnonzero(w.multi&(w.t==w.l))
    a,b,z=np.intersect1d(w.k[i],w.k[last],return_indices=True)
    f=i[b];l=last[z]
    sep=w.z[f]-w.z[l]
    k=(sep>1.25)&(w.t[f]==w.t[l])
    p=(w.xy[f[k]]-w.xy[l[k]])/sep[k,None]
    return np.median(p,axis=0),dict(pares=cta(k),dx=cuant(p[:,0]),dy=cuant(p[:,1]))
def porosidad(w,r):
    delta,aux=pulso(w)
    proy=lambda xyz:xyz[:,:2]-(xyz[:,2:]-103.)*delta
    orig=w.uno&~w.edif&~w.pretil
    campo=np.zeros(len(orig),bool)
    for m in grupos(w).values():campo|=m
    vegeta=w.veg&(w.alt>1.5)
    cp=orig&campo&vegeta
    xy=proy(w.xyz)
    d,i=cKDTree(xy[cp]).query(xy)
    # Solo una franja de 0,80 m alrededor de los primeros retornos altos.
    claro=(w.c2|(w.c==1)|w.tejado)&(w.z<w.z[cp][i]-.30)
    k=orig&(d<.80)&(claro|cp)
    p=np.c_[xy[k]+delta*17,np.full(cta(k),120.)]
    dir=np.r_[-delta,-1.]
    t,j=r.lanzar(p,dir,24.)
    z=p[:,2]-t
    positivos=cp[k]
    tapa=(j>0)&(positivos|(z>w.z[k]+.025))
    def informe(sel):
        ok=positivos&sel;pred=tapa&sel
        tp=ok&pred
        return dict(rayos=cta(sel),positivos=cta(ok),con_contacto=cta(pred),ambos=cta(tp),huecos_observados_pct=round((1-cta(ok)/cta(sel))*100.,3),
            huecos_modelo_pct=round((1-cta(pred)/cta(sel))*100.,3),interseccion_union_pct=round(cta(tp)/cta(ok|pred)*100.,3),dz=cuant((z-w.z[k])[tp]))
    return dict(pendiente=aux,conjunto=informe(j>=0),sectores={nombre:informe(f[k])for nombre,f in grupos(w).items()})
def separacion(f):
    xy=f[:,:2];h=f[:,2]-suelo(xy)
    return dict(vertices=len(f),entre_fachadas=cta(contiene(CASA,xy)),en_calzada=cuant(h[contiene(RUTA,xy)]),
                sobre_pretil=cuant(h[contiene(ALTILLO,xy)]),sobre_jardin=cuant(h[contiene(TAPIA,xy)]),sobre_eje=cuant(h[contiene(eje.buffer(.31),xy)]))
def ejecutar():
    w=medir(Vuelo(25))
    m=placa()
    out=dict(procedencia=CREDITO,ramaje=sha(LAD/'Ramaje.json'),margen=sha(MURO_GLB),modulo=sha(LAD/'ramaje.js'),precision='Proyección del mismo primer retorno a partir de la mediana de la dirección de pulso. Sin simular diámetro o energía. Píxel más próximo del calado. Sonda a tres niveles adicionales de la persona y en las seis direcciones ortogonales alrededor de la lente a diez centímetros.')
    for nivel in range(3):
        r,l,b=volumetria(nivel=nivel)
        k=porosidad(w,r)
        out[nivel]=dict(caras=r.m,hojas=separacion(l),madera=separacion(b),porosidad=k)
        print(nivel,r.m,out[nivel]['hojas'],k['conjunto'],flush=True)
        if nivel==0:
            for f in ['Camaras_muro','Camaras_muro_adicional','Camaras_protegida','Camaras_protegida_adicional']:
                if (TMP/(f+'.json.gz')).exists():
                    out[nivel][f]=camara(f,r,m)
                    print(f,out[nivel][f]['total'],flush=True)
        guardar('Rayos.json',out)
if __name__=='__main__':ejecutar()
