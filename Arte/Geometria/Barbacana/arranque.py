"""Segundo ajuste de la cara inferior a partir de las 1.907 observaciones de Barbacana.
Se conserva cada vértice del pie, la cota de coronación y todo el borde del recorte de 2025.
La variable libre es el apartamiento W por sección y cota. Las etiquetas del vuelo no
identifican el material y la forma en sitios sin retornos debe comprobarse desde la calle.
"""
import json,sys,numpy as np,hashlib
from pathlib import Path
from scipy.optimize import minimize,LinearConstraint
from collections import Counter
pa=Path(__file__).parent.resolve()
pr=pa.parents[1]/'Precision'/'Barbacana'
sys.path.insert(0,str(pr))
from contraste import ficha,O,T,N,L,u,w,z,c,ndvi,xy,terreno,dist_3d,resumen
from shapely import Polygon,LineString,union_all
def read(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def save(q,data):q.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
original=pa/'Borde_referencia.json'
if not original.exists():original=pa.parents[1]/'Nube'/'Borde.json'
before=read(original)
V0=np.array(before['vertices'])
F0=np.array(before['triangulos'])
rows=22
def ids(label):return [before['vertices'].index(r[label])for r in L]
iL,iM,iR=map(ids,['pie','arranque','coronacion'])
low=V0[iL];mid=V0[iM];high=V0[iR]
def wr(x):return (x[...,:2]-O)@N
U=np.array([p['u'] for p in L])
def uwz(p):return np.stack(((p[...,:2]-O)@T,wr(p),p[...,2]),axis=-1)
def wh(h):return wr(mid)+(wr(high)-wr(mid))*(h-mid[:,2])/(high[:,2]-mid[:,2])
def lower(h):return wr(low)+(wr(mid)-wr(low))*(h-low[:,2])/(mid[:,2]-low[:,2])
def prior(h):return np.where(h<=mid[:,2],lower(h),wh(h))
# Usar las secciones existentes, sin añadir estaciones longitudinales. Los huecos en el vuelo
# se orientan al plano ajustado de la cara alta. Al norte y al sur se respetan los perfiles iniciales.
Z=np.tile(np.linspace(76.8,80.4,7),(rows,1));Z=np.c_[low[:,2],Z]
W0=np.stack([prior(h)for h in Z.T],axis=1)
assert np.all(np.diff(W0,axis=1)>0)
variable=np.zeros_like(Z,dtype=bool);variable[1:-1,1:-1]=True
count=variable.sum()
# Cada fila de A es la influencia lineal de 4 nodos en una observación sin remuestrearla.
A=np.zeros((len(u),Z.size));inside=(u>=.50)&(u<=21.50)
base=inside&(w> -1.60)&(w<.35)&(z>=76.60)&(z<80.40)
priority=base&np.isin(c,[1,2])
for k in np.flatnonzero(base):
    i=max(0,min(rows-2,int(u[k]-.5)))
    for l,a in [(i,U[i+1]-u[k]),(i+1,u[k]-U[i])]:
        j=max(0,min(Z.shape[1]-2,int(np.searchsorted(Z[l],z[k])-1)))
        b=(z[k]-Z[l,j])/(Z[l,j+1]-Z[l,j])
        A[k,l*Z.shape[1]+j:l*Z.shape[1]+j+2]=a*np.array([1-b,b])
assert np.max(abs(A[base].sum(1)-1))<.0001
# Clases 1 y 2 prioritarias. Las clases 3 y 4 pueden ser oclusiones, vehículos o vegetación.
# Solo retenerlas con peso menor cuando son cercanas a la forma de partida.
w0=A@W0.ravel()
aux=base&np.isin(c,[3,4])&(abs(w-w0)<.42)&(ndvi<.4)
evidence=priority|aux
importance=np.where(priority,1.,.31)
# Desplazamientos respecto a la hipótesis inicial. Se penalizan variaciones de la pendiente en
# secciones contiguas. Los marcadores de pie, perfil extremo y plano superior quedan fijos.
M=np.eye(Z.size)[:,variable.ravel()].reshape(Z.shape+(count,))
d=np.diff(M,axis=1).reshape(-1,count)
start=np.diff(W0,axis=1).ravel()
on=np.any(d!=0,axis=1)
constraint=LinearConstraint(d[on],.002-start[on],np.inf)
def fit(mask,wu=.37,wz=.45,wref=.54):
    select=mask&evidence
    K=A[select][:,variable.ravel()];r=w0[select]-w[select];weight=importance[select]
    d1=np.diff(M[:,1:],n=2,axis=0).reshape(-1,count)
    r1=np.diff(W0[:,1:],n=2,axis=0).ravel()
    # Cambios de pendiente entre alturas, considerando el salto inicial variable.
    def diff(X):
        return np.diff(np.diff(X,axis=1)/np.diff(Z,axis=1).reshape(Z.shape[0],Z.shape[1]-1,*([1]*(X.ndim-2))),axis=1)*.60
    d2=diff(M).reshape(-1,count);r2=diff(W0).ravel()
    Q=(wu**2)*(d1.T@d1)+(wz**2)*(d2.T@d2)+wref**2*np.eye(count)
    b=(wu**2)*(d1.T@r1)+(wz**2)*(d2.T@r2)
    s=.12
    def objective(x):
        delta=r+K@x
        robust=np.sqrt(1+(delta/s)**2)
        return (.5*x@(Q@x)+b@x+s*s*(weight@(robust-1)),Q@x+b+K.T@(weight*delta/robust))
    opt=minimize(objective,np.zeros(count),method='SLSQP',constraints=[constraint],jac=True,options={'ftol':1.e-10,'maxiter':120})
    assert opt.success,opt.message
    W=W0.copy();W[variable]+=opt.x
    assert np.min(np.diff(W[1:-1],axis=1))>.00199
    return W
def geometry(W):
    V=V0.tolist();F=F0[F0[:,3]==0].tolist()
    assert len(F)==274
    # Fijar exactamente los extremos de cada columna en U. La coordenada U de los vértices
    # de entrada tiene redondeo de 1 mm.
    left=uwz(low);right=uwz(mid);f=Z.shape[1]-1
    grid=np.full_like(Z,-1,dtype=int);grid[:,0]=iL
    for i in range(1,len(L)-1):
        for j in range(1,f+1):
            a=(W[i,j]-left[i,1])/(right[i,1]-left[i,1])
            Y=low[i,:2]+a*(mid[i,:2]-low[i,:2])
            if j==f:
                b=(Z[i,j]-mid[i,2])/(high[i,2]-mid[i,2])
                Y=mid[i,:2]+b*(high[i,:2]-mid[i,:2])
            coord=[float(Y[0]),float(Y[1]),float(Z[i,j])]
            if j==f:
                grid[i,j]=iM[i];V[iM[i]]=coord
            else:
                grid[i,j]=len(V);V.append(coord)
    def tri(a,b,c,material):
        x,y,h=map(lambda k:np.asarray(V[k]),[a,b,c])
        det=np.cross(y-x,h-x)[2]
        if det<0:b,c=c,b
        assert abs(det)>1.e-6
        F.append([int(a),int(b),int(c),material])
    def quad(a,b,c,d,material):
        x,y,z,q=np.asarray([V[k]for k in [a,b,c,d]])
        if np.linalg.norm(x-z)<np.linalg.norm(y-q):
            tri(a,b,c,material);tri(a,c,d,material)
        else:
            tri(a,b,d,material);tri(d,b,c,material)
    for i in range(1,rows-2):
        for j in range(f):
            quad(grid[i,j],grid[i+1,j],grid[i+1,j+1],grid[i,j+1],1)
    for i,adj in [(0,1),(rows-1,rows-2)]:
        split=np.argmin(abs(Z[adj]-mid[i,2]*.5-low[i,2]*.5))
        for j in range(f):
            tri(*grid[adj,j:j+2],iL[i] if j<split else iM[i],1)
        tri(iL[i],iM[i],grid[adj,split],1)
    for i in range(rows-1):
        quad(iM[i],iM[i+1],iR[i+1],iR[i],2)
    return np.asarray(V),np.asarray(F)
def check(V,F):
    t=V[F[:,:3]];d=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    assert np.all(d[:,2]>0)
    sides=lambda f:Counter(tuple(sorted((a,b)))for i,j,k,m in f for a,b in [(i,j),(j,k),(k,i)])
    E=sides(F);B=sides(F0)
    assert set(E.values())=={1,2}
    assert sorted(k for k in E if E[k]==1)==sorted(k for k in B if B[k]==1)
    projected=union_all([Polygon(x[:,:2])for x in t])
    assert abs(projected.area-105)<1.e-6 and abs(d[:,2].sum()*.5-105)<1.e-6 and not projected.interiors
    assert np.array_equal(V[:140],V0[:140])
    assert np.array_equal(V[iL],low)
    assert np.array_equal(V[iR],high)
    assert np.array_equal(V[np.unique(F[F[:,3]==0,:3])],V0[np.unique(F[F[:,3]==0,:3])])
    t=V.astype('float32')[F[:,:3]].astype('float64')
    d=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    assert np.all(d[:,2]>0)
    return {'area_m2':projected.area,'triangulos':len(F),'vertices':len(V),'triangulos_por_material':np.bincount(F[:,3]).tolist(),
        'perimetro_conservado':sum(v==1 for v in E.values()),'normales_minimo_Z_32bit':float(np.min(d[:,2]/np.linalg.norm(d,axis=1))),
        'misma_union':True,'mismas_secciones_pie_y_coronacion':True,'mismos_triangulos_material_0_y_cotas':True}
def indicators(V,F):
    t=V[F[:,:3]];t=t[F[:,3]==1]
    normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);normal/=np.linalg.norm(normal,axis=1)[:,None]
    return np.round(np.percentile(abs(np.degrees(np.arcsin(normal[:,:2]@T))),[50,90,95,100]),5).tolist()
def entorno():
    # Anillo de 1,4 m alrededor de las observaciones para comprobar también celdas que
    # quedan fuera del parche. Se descartan únicamente las 420 celdas sustituidas.
    cells=set(map(tuple,before['celdas']))
    out=[]
    def xyz(i,j):
        q=np.array([[.5*j-152.5,152.5-.5*i]])
        return [*q[0],terreno(q)[0]]
    for i in range(207,267):
        for j in range(322,375):
            if (i,j) in cells:continue
            a,b,c,d=xyz(i,j),xyz(i+1,j),xyz(i+1,j+1),xyz(i,j+1)
            out.extend([[a,b,d],[b,c,d]])
    return np.array(out)
def stats(V,F):
    exterior=entorno()
    d0=np.vstack([V0[F0[:,:3]],exterior]);d1=np.vstack([V[F[:,:3]],exterior])
    groups={'frente':inside&(abs(w)<1.50)&(z>=80.40)&(z<85.80),'suelo':inside&(w<0)&(z<76.60)&(c==2),
      'alto':inside&(w>.85)&(w<=3)&(z>85.80)&(z<86.40),'pie_1_y_2':priority,'pie_3_y_4_filtrado':aux,'pie_todas':base}
    out={}
    for k,s in groups.items():
        P=np.column_stack([xy[s],z[s]]);a,b=dist_3d(P,d0),dist_3d(P,d1)
        out[k]=dict(antes=resumen(a),ensayo=resumen(b),mejoran_mas_de_10cm=int(sum(b<a-.10)),empeoran_mas_de_10cm=int(sum(b>a+.10)))
    return out
if __name__=='__main__':
    W=fit(inside)
    V,F=geometry(W)
    validation=check(V,F)
    a=indicators(V0,F0);b=indicators(V,F)
    out=stats(V,F)
    print(validation,a,b,out,flush=True)
    cv=np.zeros(len(u))
    for k in range(7):
        group=(u>.5+3*k)&(u<=.5+3*(k+1))
        v,f=geometry(fit(~group))
        probe=group&priority
        cv[probe]=dist_3d(np.column_stack([xy[probe],z[probe]]),v[f[:,:3]])
    control=dict(entrada=sha(original),observaciones=sha(pr/'Observaciones.csv'),geometria=validation,
       angulo_longitudinal_abs_grados_p50_90_95_100={'antes':a,'ensayo':b},
       comparacion_sobre_parche_y_entorno=out,reserva_de_7_bandas_sobre_clases_1_y_2=resumen(cv[priority]),
       limitacion='El pie y el plano superior son comunes y proceden del mismo vuelo aéreo. La prueba de reserva solo retira los puntos del ajuste intermedio. La comparación 3D incorpora un marco de triángulos exteriores. El ensayo de reserva solo considera el parche. Los pesos se han elegido tras comparar distintas combinaciones y su error de reserva. No equivale a una validación independiente.',
       lectura='Se mantienen las 22 secciones originales. El arranque se resuelve en 6 alturas interiores de 0,60 m y contacto con el plano a Z 80,40 m, con pérdida robusta en los apartamientos normales a la calle, anchura monótona y penalización de segunda diferencia. Solo se ponderan al completo las clases 1 y 2. El acabado y la sección real del pie siguen pendientes de campo.')
    patch={**before,'vertices':V.tolist(),'triangulos':F.tolist(),
        'control':{**before['control'],'vertices':len(V),'triangulos':len(F)}}
    dest=pa/'Borde_ensayo.json'
    dest.write_text(json.dumps(patch,separators=(',',':'),ensure_ascii=False))
    control['salida']=sha(dest)
    print(control['reserva_de_7_bandas_sobre_clases_1_y_2'],control['salida'],flush=True)
    save(pa/'control_arranque.json',control)
