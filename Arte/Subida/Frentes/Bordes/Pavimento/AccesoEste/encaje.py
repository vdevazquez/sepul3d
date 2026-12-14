"""Corrección geométrica bajo el primer peldaño. No modifica la rasante expuesta."""
from barrera import *
from collections import Counter
from shapely import constrained_delaunay_triangles,get_parts
def inicio():
    return np.array([[0.,0.],[1.,0.],[0.,1.]])
def cortar(poligono,coef):
    # Recorte de Sutherland y Hodgman en dos coordenadas baricéntricas.
    if len(poligono)<3:return np.empty((0,2))
    val=coef[0]+poligono@(coef[1:]-coef[0])
    sal=[]
    for a,b,va,vb in zip(poligono,np.roll(poligono,-1,axis=0),val,np.roll(val,-1)):
        if va>=0.:sal.append(a)
        if (va<0.)!=(vb<0.):sal.append(a+va/(va-vb)*(b-a))
    return np.asarray(sal).reshape(-1,2)
def trocear(v,h,e,k):
    d=se(v[:,:2])[:,1]-e
    q0=v[:,2]-h
    rect=cortar(cortar(inicio(),q0),q0+k*d)
    if len(rect)<3:return None
    area=Polygon(rect.round(9))
    if area.area<1.e-10:return None
    planos=[Polygon(inicio()).difference(area)]
    for signo in (1.,-1.):
        p=cortar(rect,d*signo)
        if len(p)>2:planos.append(Polygon(p.round(9)))
    salida=[]
    for cara in planos:
        if cara.area<1.e-10:continue
        for t in get_parts(constrained_delaunay_triangles(cara)):
            if t.area<1.e-10: continue
            a=np.array(orient(t,1).exterior.coords[:3])
            xyz=v[0]+a@(v[1:]-v[0])
            P=se(xyz[:,:2])
            tope=h+np.maximum(0.,(e-P[:,1])*k)
            xyz[:,2]=np.minimum(xyz[:,2],tope)
            salida.append(xyz)
    return salida
def contorno(parche):
    V=np.array(parche['vertices'],np.float32)
    T=np.array(parche['triangulos'])[:,:3]
    F=V[T];a=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0])
    assert min(a[:,2])>1.e-8
    lados=Counter(tuple(sorted([i,j]))for t in T for i,j in zip(t,np.roll(t,-1)))
    assert max(lados.values())==2
    borde=np.array([l for l,n in lados.items() if n==1])
    long=np.linalg.norm(V[borde[:,0],:2]-V[borde[:,1],:2],axis=1)
    assert np.all(long==.5),str(V[borde[long!=.5]][:4])
    assert np.all((V[borde][:,:,:2]*2)%1==0)
    assert abs(a[:,2].sum()*.5-len(parche['celdas'])*.25)<.00001
    return dict(aristas=len(lados),perimetro=len(borde),nodos=len(V),caras=len(F),celdas=len(parche['celdas']),
                triangulo_min_mm2=q(a[:,2].min()*500000.),pendiente_max=q(np.rad2deg(np.arctan2(np.linalg.norm(a[:,:2],axis=1),a[:,2])).max()))
def ajustar(g0,k=.7,margen=.002,traslacion=0.):
    h=D['levante']['frentes'][0]['z_alto']-margen
    e=D['levante']['frentes'][1]['e']+traslacion
    caras=[];idx={};vertices=[];celdas=[]
    def insertar(p):
        d=tuple(np.round(p[:2],7))
        if d not in idx:
            idx[d]=len(vertices)
            vertices.append([*d,round(float(p[2]),7)])
        else:assert abs(vertices[idx[d]][2]-p[2])<1.e-6
        return idx[d]
    for i,j in itertools.product(range(218,226),range(154,161)):
        V=np.array([[.5*y-152.5,152.5-.5*x,g0[x,y]]for x,y in [(i,j),(i+1,j),(i,j+1),(i+1,j+1)]])
        tri=V[[[0,1,2],[1,3,2]]]
        pr=se(V[:,:2])
        if min(pr[:,0])>1.0 or max(pr[:,0])< -1.8 or min(pr[:,1])>2.75 or max(pr[:,1])<1.45:continue
        red=[trocear(v,h,e,k) for v in tri]
        if not any(red):continue
        celdas.append((i,j))
        for v,r in zip(tri,red):
            for t in r if r else [v]:
                caras.append([*(insertar(p) for p in t),0])
    return dict(celdas=celdas,vertices=vertices,triangulos=caras)
def evaluar(z,g0,p):
    from shapely.geometry import MultiPoint
    t=contorno(p)
    V=np.array(p['vertices']);dz=interp(g0,V[:,:2])-V[:,2]
    assert min(dz)>-1.e-6
    selec=dz>1.e-7
    poly=MultiPoint(V[selec,:2]).convex_hull
    t['delta_max_m']=q(max(dz))
    t['dentro']=H.contains(Polygon(se(np.asarray(poly.exterior.coords))))
    assert t['dentro']
    xyobs=z.w.xy[z.w.c==2]
    celdas=np.c_[np.floor((152.5-xyobs[:,1])*2),np.floor((152.5+xyobs[:,0])*2)].astype(int)
    ids=set(tuple(r)for r in p['celdas'])
    en=np.array([tuple(t)in ids for t in celdas])
    T=V[np.array(p['triangulos'])[:,:3]]
    def cota(ps,triangulos=T):
        out=interp(g0,ps)
        for v in triangulos:
            q=ps-v[0,:2]
            a,b=(q@np.linalg.inv(v[1:,:2]-v[0,:2])).T
            k=(a>=-1.e-9)&(b>=-1.e-9)&(a+b<=1.+1.e-9)
            out[k]=v[0,2]+a[k]*(v[1,2]-v[0,2])+b[k]*(v[2,2]-v[0,2])
        return out
    cerca=cKDTree(V[:,:2]).query(xyobs)[0]<.75
    testigo=en|cerca
    before=interp(g0,xyobs[testigo]);after=cota(xyobs[testigo]);flt=cota(xyobs[testigo],T.astype(np.float32).astype(float))
    assert abs(before-after).max()<1.e-6 and abs(before-flt).max()<1.e-5
    t.update(ecos_c2=int(en.sum()),maximo_error_doble=q(abs(before-after).max()),maximo_error_float_um=q(1e6*abs(before-flt).max()),testigos_hasta_75_cm=q(np.c_[xyobs[testigo],before,after,flt]))
    ps=np.array(np.meshgrid(np.arange(-1.85,2.975,.003),np.arange(2.001392,2.403078,.003))).reshape(2,-1).T
    ps=ps[contains_xy(H,ps[:,0],ps[:,1])]
    qxy=xy(ps)
    art=D['levante']['frentes'][0]['z_alto']
    actual=interp(g0,qxy);nuevo=cota(qxy);en_suelo=actual>art
    t.update(muestras=len(ps),expuesto_antes=q(en_suelo.sum()*.003**2),expuesto_despues=q((nuevo>art).sum()*.003**2),antes=q(actual.max()-art),despues=q(nuevo.max()-art))
    return t
if __name__=='__main__':
    g0=rejilla()
    z=Zona(sys.argv[1]);p=ajustar(g0)
    g=vertices(g0,z,fit(z)[0])[0]
    t=evaluar(z,g,p);print(t)
    assert t['expuesto_despues']==0. and t['ecos_c2']==0
    assert not set(tuple(k)for k in leer('Rasante_estudio.json')['celdas']).intersection(p['celdas'])
    if '--guardar'in sys.argv:
        guardar('Encaje_estudio.json',p)
        guardar('Control_encaje.json',t)
