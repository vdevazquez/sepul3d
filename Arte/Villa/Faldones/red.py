"""Malla de cubiertas con cumbreras, limatesas, limahoyas y faldones.
La intersección de las bisectrices de altura solo aporta geometría interior.
Se preservan el perímetro y los patios antes de evaluar el control a ciegas.
"""
from enjutas import *
from shapely import constrained_delaunay_triangles,LineString,polygonize,union_all,get_parts,points,distance
from shapely.geometry import Polygon
PREC=25600.
class Aplazar(Exception):pass
def comprobar(ok,razon):
    if not ok:raise Aplazar(razon)
def dividir(p,g,grupos,signo):
    borde=np.array(p.exterior.coords)
    c=np.mean(borde,axis=0)
    radio=np.linalg.norm(borde-c,axis=1).max()+.8
    lineas=[p.exterior,*p.interiors]
    for i,j in itertools.combinations(range(len(g)),2):
        a,b,d=g[i]-g[j]
        ab=np.hypot(a,b)
        if ab<.00001:continue
        n=np.array([a,b])/ab
        s=n@c+d/ab
        if abs(s)>radio:continue
        t=np.array([-n[1],n[0]])*radio
        lineas.append(LineString([c-n*s+t,c-n*s-t]))
    terreno=union_all(lineas,grid_size=1/PREC)
    celdas=get_parts(polygonize(get_parts(terreno)))
    grupos_pol={};rutas={}
    activos=[]
    for celda in celdas:
        q=celda.representative_point()
        if not p.covers(q):continue
        v=matriz(np.asarray(q.coords))@g.T
        k=int(np.abs(v-evaluar_planos(v,grupos,signo)[0]).argmin())
        grupos_pol.setdefault(k,[]).append(celda)
    for k,pols in grupos_pol.items():
        unido=union_all(pols,grid_size=1/PREC)
        for pol in get_parts(unido):
            if pol.is_empty or pol.area<1e-10:continue
            yield k,pol
def componer(p,g,grupos,signo):
    vert=[];tri=[];cara=[];pasos={}
    def add(xy):
        par=tuple(round(q*PREC) for q in xy)
        if par not in pasos:
            pasos[par]=len(vert)
            vert.append([q/PREC for q in par])
        return pasos[par]
    for k,pol in dividir(p,g,grupos,signo):
        for t in constrained_delaunay_triangles(pol).geoms:
            i,j,r=map(add,t.exterior.coords[:3])
            if not t.exterior.is_ccw:j,r=r,j
            tri.append((i,j,r));cara.append(k)
    comprobar(len(tri)>0,'sin celdas')
    v=np.asarray(vert);t=np.array(tri);g_id=np.array(cara)
    caras=v[t]
    area=.5*np.linalg.det(caras[:,1:]-caras[:,0:1])
    comprobar(min(area)>1e-8,'triángulos diminutos')
    comprobar(abs(sum(area)-p.area)<.000024*p.length,'diferencia de planta')
    z=evaluar_planos(matriz(v)@g.T,grupos,signo)
    ref=np.einsum('tni,ti->tn',matriz(caras.reshape(-1,2)).reshape(-1,3,3),g[g_id])
    comprobar(abs(z[t]-ref).max()<.00032,'intersección de planos')
    lados=Counter()
    for i,j,k in tri:
        for a,b in [(i,j),(j,k),(k,i)]:lados[a,b]+=1
    comprobar(max(lados.values())==1,'arista repetida')
    borde=np.asarray([(i,j)for i,j in lados.keys()if (j,i)not in lados])
    comprobar(len(set(borde[:,0]))==len(borde),'borde quebrado')
    comprobar(set(borde[:,0])==set(borde[:,1]),'anillo abierto')
    long=np.linalg.norm(v[borde[:,1]]-v[borde[:,0]],axis=1)
    comprobar(abs(sum(long)-p.length)<.0002,'contorno desplazado')
    comprobar(distance(points(v[borde].mean(axis=1)),p.boundary).max()<.000065,'arista interior')
    for anillo in [p.exterior,*p.interiors]:
        for x,y in anillo.coords:
            comprobar((round(PREC*x),round(PREC*y)) in pasos,'vértice catastral ausente')
    pp=np.c_[v,np.round(z,2)]
    return pp,t,borde,g_id,area
def evaluar_malla(v,t,u):
    # Interpolación sobre triángulos ya cuantificados. Sin buscar el vecino de menor residuo.
    if not len(u):return np.array([])
    caras=v[t]
    xy=caras[:,:,:2]
    inv=np.linalg.inv((xy[:,1:]-xy[:,0:1]).transpose(0,2,1))
    z=np.full(len(u),np.nan)
    lo=xy.min(axis=1)-.00004;hi=xy.max(axis=1)+.00004
    for i,f in enumerate(xy):
        sel=np.nonzero(np.isnan(z)&(u[:,0]>=lo[i,0])&(u[:,0]<=hi[i,0])&(u[:,1]>=lo[i,1])&(u[:,1]<=hi[i,1]))[0]
        if not len(sel):continue
        uv=(u[sel,:2]-f[0])@inv[i].T
        w=np.c_[1-uv.sum(axis=1),uv]
        ok=np.nonzero(w.min(axis=1)>-1e-6)[0]
        if len(ok):z[sel[ok]]=w[ok]@caras[i,:,2]
    assert np.isfinite(z).all(),np.count_nonzero(np.isnan(z))
    return z-u[:,2]
def perimetro(p,paso=.41):
    r=[]
    for anillo in [p.exterior,*p.interiors]:
        c=np.asarray(anillo.coords)
        for a,b in zip(c,c[1:]):r.extend(np.linspace(a,b,int(np.ceil(np.linalg.norm(b-a)/paso)),endpoint=False))
    return np.array(r)
def testigos(p,paso=.8):
    iz,ab,de,ar=p.bounds
    x=np.arange(iz+paso*.5,de,paso);y=np.arange(ab+paso*.5,ar,paso)
    gr=np.stack(np.meshgrid(x,y),axis=2).reshape(-1,2)
    return np.vstack([perimetro(p),gr[contains_xy(p,gr[:,0],gr[:,1])]])
def suelo(gr,px):
    mask=abs(px).max(axis=1)<=152.5
    z=evaluar(gr,px)
    if np.any(mask):z[mask]=altura(px[mask])
    return z
def contra(p,i,datos,q,gr):
    pts=q[:,:3]
    comprobar(p.area>4.7,'superficie reducida')
    it,ic,iv=separacion(i,pts)
    ajuste=pts[it];cal=pts[ic]
    g=np.array(datos['planos']);grupos=datos['grupos'];signo=datos['forma']
    def proyectar(u):return evaluar_planos(matriz(u)@g.T,grupos,signo)
    f=proyectar(ajuste)-ajuste[:,2]
    tar=proyectar(cal)-cal[:,2]
    compatibles=soporte(ajuste,cal)
    a=np.abs(f)<.24
    comprobar(np.sum(a)>=17 and np.mean(a)>.695,'poco respaldo del ajuste')
    comprobar(np.mean(abs(tar)<.38)>.65,'poco respaldo de calibración')
    comprobar(np.sum(compatibles)>=max(4,len(cal)*.53),'pocos controles con apoyo')
    er=abs(tar[compatibles])
    comprobar(np.median(er)<.115 and np.mean(er>.54)<.12 and np.percentile(er,87)<.291,'residuo de calibración')
    comprobar(np.mean(abs(tar)>1.21)<.17,'apoyos incompatibles')
    vie=abs(cal[:,2]-alturas[i][1])
    comprobar(np.median(er)<np.median(vie[compatibles])+.026,'sin avance')
    # Un cuerpo de un segundo nivel interior que no esté modelado exige separar la cubierta.
    reunidos=np.vstack([ajuste,cal])
    residuo=np.r_[f,tar]
    inciertos=abs(residuo)>.75
    if inciertos.any():
        b=reunidos[inciertos]
        inter=distance(points(b[:,:2]),p.boundary)>.65
        if inter.any():
            d=b[inter]
            h=cKDTree(d[:,:2]).query_ball_point(d[:,:2],1.2,return_length=True)
            comprobar(max(h)<9,'otra concentración de altura')
    puntos=testigos(p)
    z=proyectar(puntos)
    d,idx=cKDTree(ajuste[a,:2]).query(puntos)
    comprobar(max(d)<2.57 and np.percentile(d,95)<1.76,'zona sin respaldo')
    elev=suelo(gr,puntos)
    comprobar(np.min(z-elev)>.38,'contacto con el terreno')
    v,t,l,ind,areas=componer(p,g,grupos,signo)
    comprobar(len(v)<4000,'malla excesiva')
    if len(g)>1:
        for j in np.unique(ind):
            area=np.sum(areas[ind==j])
            if area>.7:
                asignadas=abs(proyectar(ajuste)-matriz(ajuste)@g[j])<.001
                cantidad=int(np.sum(a&asignadas))
                comprobar(cantidad>=max(2,area*.58),'faldón sin apoyo suficiente')
    suelo_inf=int(np.floor(min(float(elev.min())-.48,float(alturas[i][0]))*100))/100
    c=np.rint(np.percentile(q[it[a],3:6],58,axis=0)).astype(int)
    return dict(parte=i,xyz=v.tolist(),caras=t.tolist(),borde=l.tolist(),piso=suelo_inf,color=c.tolist(),faldon=ind.tolist()),dict(
        parte=i,planos=datos['planos'],signo=signo,grupos=grupos,area=round(p.area,4),distancia_m=stats(d),
        altura_minima_m=round(float(min(z-elev)),3),residuo_ajuste=stats(abs(f)),calibracion=stats(abs(tar)),
        n_vertices=len(v),n_triangulos=len(t))
def mallas(origen,destino,carpeta,lista=None):
    todo,buenas,iniciales=regiones()
    A=leer(destino/'Planos.json')
    gr=np.load(carpeta/'Cotas.npy')*.01
    m=[];audit=[];razones={};c=Counter();s=Counter()
    with np.load(origen/'Nuevas.npz')as nube:
        for i in lista or todo:
            p=huella(i)
            try:
                comprobar(str(i)in A,'sin familia de planos')
                cub,info=contra(p,i,A[str(i)],nube[str(i)],gr)
                m.append(cub);audit.append(info)
                k='ajustada'
            except Aplazar as a:k=str(a)
            c[k]+=1;s[k]+=p.area;razones[i]=k
    (destino/'Mallas.json').write_text(json.dumps(m,separators=(',',':'),allow_nan=False))
    escribir(destino/'Registro.json',audit)
    escribir(destino/'Resultado.json',razones)
    print(c)
    print({k:round(s[k])for k in s})
if __name__=='__main__':mallas(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),list(map(int,sys.argv[4:])))
