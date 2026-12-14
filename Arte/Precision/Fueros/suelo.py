"""Superficie a contrastar en los tres motores. Regenera en memoria para las comprobaciones."""
from contacto import *
from scipy.spatial import Delaunay
from collections import Counter
def xy(i,j):
    return [(j-305)*.5,(305-i)*.5]
def celdas():
    from perimetro import umbrales
    umbral=umbrales()
    cells=[]
    for j in range(270,346):
        t=(j-305)*.5+np.arange(3)*.25
        v=yc(t)
        du=np.hypot(1.,yc(t,1))
        # Una fila de seguridad hacia la calle. El extremo oriental termina bajo el encuentro edificado.
        upper=umbral[j-270]
        lower=np.floor(np.min(v-du*.51)*2)/2

        for i in range(305-int(upper*2),305-int(lower*2)):
            cells.append([i,j])
    union=sh.union_all([sh.box(*xy(i+1,j),*xy(i,j+1))for i,j in cells])
    assert union.geom_type=='Polygon'and not union.interiors
    return cells,union
def malla():
    cells,union=celdas()
    rim=list(union.exterior.coords)[:-1]
    assert all(math.isclose(math.dist(p,q),.50) for p,q in zip(rim,rim[1:]+rim[:1]))
    def arista(a,b):
        i=rim.index(a);r=rim[i:]+rim[:i]
        return r[:r.index(b)+1]
    # Los dos extremos enlazan sobre el dominio antiguo completo.
    a=(-17.5,-43.);b=(20.5,-55.)
    f=(-17.5,-43.5);g=(20.5,-55.5)
    if f in arista(a,b):
        rim.reverse()
    r1=arista(a,b);r2=arista(g,f)
    sel=(P[:,0]>-17.4)
    alto=(.77*L+.23*B)[sel]
    bajo=(.23*L+.77*B)[sel]
    A=[a]+list(map(tuple,alto))+[b]
    C=[f]+list(map(tuple,bajo))+[g]
    cal=sh.Polygon(r1+A[-2:0:-1])
    inf=sh.Polygon(r2+C[1:-1])
    tal=sh.Polygon(A+C[::-1])
    assert all(v.is_valid for v in [cal,inf,tal]),[sh.is_valid_reason(v)for v in [cal,inf,tal]]
    assert abs(cal.area+inf.area+tal.area-union.area)<1.e-8
    k=sh.contains(union,pt)&C2
    assert not sh.contains(tal,pt[k]).any(),eco[k&sh.contains(tal,pt),:4]
    v=[];idx={};caras=[];lados=Counter()
    def vert(p,h):
        p=tuple(p)
        if p not in idx:
            idx[p]=len(v)
            v.append([*map(red,p),red(h)])
        assert abs(v[idx[p]][2]-h)<2e-6
    def cara(t,tag):
        ids=[idx[tuple(q)]for q in t]
        x0,y0=v[ids[0]][:2];x1,y1=v[ids[1]][:2];x2,y2=v[ids[2]][:2]
        area=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0)
        assert abs(area)>1.e-7,(area,t)
        if area<0:ids=ids[::-1]
        for i,j in zip(ids,ids[1:]+ids[:1]):lados[tuple(sorted((i,j)))]+=1
        caras.append(ids+[tag])
    def zona(poly,m):
        puntos=list(poly.exterior.coords)[:-1]
        for i in np.flatnonzero(m):
            p=(x[i],y[i])
            vert(p,z[i]);puntos.append(p)
        if poly==cal:
            # Cinco retornos de clase 3 al lado de 0549 que siguen la pendiente de acceso.
            # Frontera de enlace 6 cm dentro de su huella, sin desplazar el frente.
            a1,a2=parts[549][1][0][1:3]
            ei=np.flatnonzero((x>19.59)&(x<19.7)&(y>-55.)&(y<-53.)&(c==3))
            assert len(ei)==5
            for j in ei:
                h=(y[j]-a1[1])/(a2[1]-a1[1])
                for p0 in [(x[j],y[j]),(a1[0]+(a2[0]-a1[0])*h+.06,y[j])]:
                    assert sh.contains_xy(poly,*p0)
                    vert(p0,z[j]);puntos.append(p0)
        puntos=np.array(puntos)
        ii=Delaunay(puntos).simplices
        fac=sh.polygons(puntos[ii])
        dentro=sh.covers(poly,fac)&(sh.area(fac)>1.e-7)
        for f in ii[dentro]:cara(puntos[f],0)
        rest=sh.difference(poly,sh.union_all(fac[dentro]))
        if rest.area>1.e-8:
            for t in sh.constrained_delaunay_triangles(rest).geoms:
                if t.area>1.e-8:cara(list(t.exterior.coords)[:-1],0)
    for p,h in zip(rim,tri(rim,dem)):vert(p,h)
    for p,h in zip(alto,Z[sel]):vert(p,h)
    zlow=tri(bajo,dem)
    # Conserva el modelo de partida bajo el pretil donde el pie exterior queda oculto al vuelo.
    # Cerca de un apoyo bajo, limita su influencia a la zona realmente medida.
    m2=k&sh.contains(inf,pt)
    for p,h in zip(bajo,zlow):
        dist2=np.linalg.norm(eco[m2,:2]-p,axis=1)
        q=np.argmin(dist2)
        alfa=np.clip((.585-dist2[q])/.39,0.,1.)
        vert(p,h*(1-alfa)+z[m2][q]*alfa)
    zona(cal,k&sh.contains(cal,pt));zona(inf,m2)
    for i in range(len(A)-1):
        cara([A[i],C[i],A[i+1]],1)
        cara([A[i+1],C[i],C[i+1]],1)
    lim={tuple(sorted((idx[p],idx[q])))for p,q in zip(rim,rim[1:]+rim[:1])}
    assert all(n==(1 if edge in lim else 2)for edge,n in lados.items())
    assert lim<=lados.keys()
    assert set(range(len(v)))==set(np.array(caras)[:,:3].ravel())
    par=dict(version=1,crs="EPSG:25830",origen=[437250,4572050,900],celdas=cells,vertices=v,triangulos=caras)
    aux=dict(region=union,calzada=cal,inferior=inf,rotura=tal,contorno=rim,c2=k,calzada_c2=k&sh.contains(cal,pt),fondo_c2=m2,alto=alto,bajo=bajo)
    return par,aux
def geometrias(par):
    return np.array(par['vertices'])[np.array(par['triangulos'])[:,:3]]
def elevacion(p,par,comprobar=False):
    f=geometrias(par)
    tree=sh.STRtree(sh.polygons(f[:,:,:2]))
    i,j=tree.query(sh.points(p),predicate='covered_by')
    r=tri(p,dem)
    a,b,c=f[j].transpose(1,0,2)
    v1=b-a;v2=c-a
    u=np.asarray(p)[i]-a[:,:2]
    def det(a,b):return a[:,0]*b[:,1]-b[:,0]*a[:,1]
    w=det(v1,v2)
    h=a[:,2]+(v1[:,2]*det(u,v2)+v2[:,2]*det(v1,u))/w
    r[i]=h
    if comprobar:assert not len(i)or np.max(abs(r[i]-h))<1e-7
    return r
if __name__=='__main__':
    par,A0=malla()
    print(len(par['celdas']),len(par['vertices']),len(par['triangulos']), A0['calzada_c2'].sum(),A0['fondo_c2'].sum())
    w=elevacion(eco[:,:2],par,True)-z
    print('eco',stats(w[A0['c2']]),stats(w[apoyo]))
    print('zprev',stats(tri(L,dem)-Z))
    print('znew',stats(elevacion(L,par)-Z))
