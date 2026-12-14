"""Cubiertas singulares de Alfonso VI, Bajada de San Esteban y Conde.
Estimación de dos faldones sobre la huella DGC. Se ensayan los planos de
la 0373 aparte por falta de una imagen frontal de la calle del Conde.
"""
from ajustar import *
from scipy.optimize import least_squares
from shapely.ops import split
from shapely import LineString
jobs=[
 (556,0,6, [84.20,.003,.44,87.70,.001,-.41],83.80,86.30),
 (491,3,2, [86.34,.005,.44,90.35,.001,-.41],86.15,89.45),
 (373,0,4, [91.90,.03,.425,91.60,.43,.003],91.38,94.55)]
def surface(P,C0):
    fit=least_squares(lambda C:predict(P[:,:2],C)-P[:,2],C0,loss='cauchy',f_scale=.057)
    assert fit.success
    return fit.x
def model(s,v,e,p,b,a):
    return np.minimum(e+p*s+b*v,a[0]+a[1]*s+a[2]*v) if a is not None else e+p*s+b*v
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

report={};out={}
for i0,a,b,C0,lo,hi in jobs:
    rings=allparts[i0][1]
    p=Polygon(rings[0],rings[1:])
    A=np.array(rings[0][a]);B=np.array(rings[0][b])
    W=math.dist(A,B)
    T=(B-A)/W;N=np.array([-T[1],T[0]])
    pts=q[contains_xy(p.buffer(-.14),q[:,0],q[:,1]),:3]
    S=(pts[:,:2]-A)@T;D=(pts[:,:2]-A)@N
    P=np.c_[S,D,pts[:,2]]
    keep=(P[:,2]>lo)&(P[:,2]<hi)
    C=surface(P[keep],C0)
    # Se exceptúan indicios de medianeras y de otras cubiertas para el ajuste,
    # pero conservamos el error de todos los ecos de clase 6 para su auditoría.
    bands=np.clip(np.floor(5*S/W).astype(int),0,4)
    gap=np.zeros(len(P));coef=[]
    for j in range(5):
        cut=bands==j
        if not cut.any():continue
        model_j=surface(P[~cut & keep],C0)
        coef.append(model_j.round(5).tolist())
        gap[cut]=predict(P[cut,:2],model_j)-P[cut,2]
    base=at(np.stack((A-N*.4,(A+B)/2-N*.4,B-N*.4)))
    alero=predict(np.array([[0,0],[W,0]]),C)
    print(i0,C.round(4),np.round(base,3),stats(gap[keep]),stats(gap))
    info=dict(parte=i0,desde=A.tolist(),hasta=B.tolist(),ancho_m=round(W,4),alero_Z_local=np.round(alero,4).tolist(),
        intervalo_ensayo_Z_local=[lo,hi],plano_local=C.round(6).tolist(),rasante_a_40cm_m=base.round(4).tolist(),
        control_5_bandas_filtrado=stats(gap[keep]),control_5_bandas_todo=stats(gap),coeficientes_reserva=coef,
        comparacion_techo_anterior=stats(P[:,2]-vol[i0][1]))
    report[str(i0)]=info
    assert i0 not in read(root/'partes.json')
    out[str(i0)]=mesh(p,A,T,N,C)
(root/'Conexiones.json').write_text(json.dumps(out,separators=(',',':')),encoding='utf-8')
(root/'control_conexiones.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
