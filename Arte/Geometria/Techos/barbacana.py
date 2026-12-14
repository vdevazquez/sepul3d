"""Planos de cubierta de Barbacana a partir del LiDAR 2025, en el sistema del estudio.
El ángulo del frente deriva de las aristas catastrales. Uso en una capa de ensayo.
"""
from ajustar import *
from scipy.optimize import least_squares
from shapely.ops import split
from shapely import LineString
# Número de vía, parte, extremos de referencia, estimación inicial de alero,
# pendiente de cada vertiente y quiebro sugerido por las secciones de la nube.
config=[
 (1,538,2,1,86.40,.41,0,0),
 (2,815,7,5,89.49,.45,-.43,6.70),
 (3,533,0,4,85.78,.44,0,0),
 (4,814,0,3,85.82,.46,-.44,6.05),
 (5,532,2,1,83.62,.48,0,0),
 (6,813,1,0,85.98,.42,-.34,6.67),
 (8,812,0,7,85.79,.52,-.48,6.63),
 (9,584,0,3,84.00,.44,0,0),
 (10,810,0,5,86.66,.39,-.44,6.38),
 (12,809,1,0,83.11,.40,-.44,6.4)]
outputs={};report=[]
def model(s,v,e,p,b,a):
    return np.minimum(e+p*s+b*v,a[0]+a[1]*s+a[2]*v) if a is not None else e+p*s+b*v
def surface(data,e,f,t,k):
    s,v,z=data.T
    sigma=.057
    if t:
        x0=np.array([e,0,f,e+k*(f-t),0,t])
        def residual(a):return model(s,v,*a[:3],a[3:])-z
    else:
        x0=np.array([e,0,f])
        def residual(a):return model(s,v,*a,None)-z
    # Solución robusta, con ramas inicializadas sobre la traza visible en sección.
    fit=least_squares(residual,x0,loss='cauchy',f_scale=sigma,xtol=1.e-10)
    assert fit.success
    if t:assert fit.x[5]<-.15
    assert .20<fit.x[2]<.85
    return fit.x
def predict(y,c):return model(*y.T,*c[:3],c[3:] if len(c)>3 else None)
def mesh(p,a,T,N,C):
    # La cumbrera se inserta en las dos vertientes para evitar redondear las cimas.
    if len(C)==6:
        t=C[:3]-C[3:]
        knot=lambda s:a+T*s-N*(t[0]+t[1]*s)/t[2]
        cells=split(p,LineString([knot(-80),knot(80)])).geoms
    else:cells=[p]
    verts=[];face=[];idx={}
    for poly in cells:
        v,f,_=triangulate(poly,step=3.24)
        numbers=[]
        for pt in v:
            key=tuple(np.round(pt,6))
            if key not in idx:idx[key]=len(verts);verts.append(pt)
            numbers.append(idx[key])
        face.extend(np.asarray(numbers)[f].tolist())
    verts=np.asarray(verts)
    edges=set()
    for i,j,k in face:
        for edge in [(i,j),(j,k),(k,i)]:
            if edge[::-1] in edges:edges.remove(edge[::-1])
            else:edges.add(edge)
    assert abs(sum(math.dist(verts[a0],verts[b0]) for a0,b0 in edges)-p.length)<.001
    dz=predict(np.c_[(verts-a)@T,(verts-a)@N],C)
    floor=round(min(float(at(verts).min())-1.,vol[i0][0]),3)
    return dict(puntos=np.c_[verts,dz].round(6).tolist(),limite=sorted(edges),tri=face,base=floor)
def stats(vals):
    x=abs(vals)
    return dict(n=len(x),mediana_m=round(float(np.median(x)),4),p95_m=round(float(np.percentile(x,95)),4),maximo_m=round(float(x.max()),4),dentro_25cm=int((x<.25).sum()))
for num,i0,a,b,e,f,t,k in config:
    rings=allparts[i0][1]
    p=Polygon(rings[0],rings[1:])
    A=np.array(rings[0][a]);B=np.array(rings[0][b])
    W=math.dist(A,B)
    T=(B-A)/W;N=np.array([-T[1],T[0]])
    pts=q[contains_xy(p.buffer(-.14),q[:,0],q[:,1]),:3]
    S=(pts[:,:2]-A)@T;D=(pts[:,:2]-A)@N
    P=np.c_[S,D,pts[:,2]]
    C=surface(P,e,f,t,k)
    Z=predict(P[:,:2],C)
    # Control en cinco bandas de fachada reservadas por turnos. Las terminaciones de los testeros y
    # cuerpos contiguos pueden quedar en el mismo contorno y se mantienen en el recuento.
    bands=np.clip(np.floor(5*S/W).astype(int),0,4)
    gap=np.zeros(len(P));edges=np.zeros(len(P),dtype=bool)
    for j in range(5):
        cut=bands==j
        if not cut.any():continue
        model_j=surface(P[~cut],e,f,t,k)
        gap[cut]=predict(P[cut,:2],model_j)-P[cut,2]
    edges=(D<1.25)&(S>.22)&(S<W-.22)
    outside=abs(gap)>.25
    base=at(np.stack((A-N*.4,(A+B)/2-N*.4,B-N*.4)))
    alero=[C[0],C[0]+W*C[1]]
    print('B',num,'C',C.round(3),'pie',base.round(2),'todo',stats(gap),'alero',stats(gap[edges]))
    info=dict(numero=num,parte=i0,desde=A.tolist(),hasta=B.tolist(),ancho_m=round(W,4),alero_Z_local=np.round(alero,4).tolist(),
        plano_local=C.round(6).tolist(),rasante_a_40cm_m=base.round(4).tolist(),control_5_bandas=stats(gap),
        control_primeros_125cm=stats(gap[edges]),comparacion_techo_anterior=stats(P[:,2]-vol[i0][1]))
    report.append(info)
    if i0 not in read(root/'partes.json'):outputs[str(i0)]=mesh(p,A,T,N,C)
(root/'Barbacana.json').write_text(json.dumps(outputs,separators=(',',':')),encoding='utf-8')
(root/'control_barbacana.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
