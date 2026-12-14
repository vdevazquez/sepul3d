"""Generación reproducible de sólidos en las huellas DGC, metros locales.
El perímetro se subdivide como en cubierta. No hay triangulación en abanico
ni caras que atraviesen patios. La cota del suelo se controla por separado.
"""
from datos import *
from shapely import unary_union,LineString,constrained_delaunay_triangles,Point
from shapely.ops import split
from collections import Counter

def cubierta(pol,nivel,cortes=()):
    lados=[pol]
    for eje in cortes:
        lados=[p for f in lados for p in split(f,eje).geoms if p.area>1e-8]
    vertices={}
    def indice(x,y):
        llave=round(x,7),round(y,7)
        if llave not in vertices:vertices[llave]=len(vertices)
        return vertices[llave]
    tri=[];area=0
    for p in lados:
        for t in constrained_delaunay_triangles(p).geoms:
            if t.area<1.e-10:continue
            a,b,c=[indice(*q)for q in list(t.exterior.coords)[:3]]
            tri.append((a,b,c) if t.exterior.is_ccw else (a,c,b))
            area+=t.area
    assert abs(area-pol.area)<1.e-5
    xy=np.array(list(vertices))
    puntos=np.c_[xy,nivel(xy)]
    caras=Counter((a,b)for f in tri for a,b in zip(f,f[1:]+f[:1]))
    assert max(caras.values())==1
    limite=[(a,b)for a,b in caras if (b,a)not in caras]
    assert Counter(a for a,b in limite)==Counter(b for a,b in limite)
    assert abs(sum(np.linalg.norm(xy[a]-xy[b]) for a,b in limite)-pol.length)<.00001
    return dict(puntos=puntos.round(6).tolist(),tri=tri,limite=limite)
def triangulos(d,piso):
    from decodificar import caras
    return caras((np.array(d['puntos']),np.array(d['tri']),np.array(d['limite']),piso,None))
def muestra(ruta,pol,borde=.2):
    tabla=leer_muestras(Path(ruta))
    x0,y0,x1,y1=np.array(pol.bounds)*1000
    q=tabla[(tabla['E']>=x0)&(tabla['E']<=x1)&(tabla['N']>=y0)&(tabla['N']<=y1)&(tabla['clase']==6)]
    puntos=np.column_stack([q[k]for k in ('E','N','Z')])*.001
    return puntos[contains_xy(pol.buffer(-borde),puntos[:,0],puntos[:,1])]
def original(p,ids):
    from decodificar import techos,extraer
    from superficie import validation
    casas=techos(extraer()['Cubiertas'])
    error=np.full(len(p),np.nan)
    inicio=np.full(len(p),np.nan)
    for i in ids:
        q=contains_xy(huella(i),p[:,0],p[:,1])
        if not q.any():continue
        inicio[q]=np.abs(alturas[i][1]-p[q,2])
        if i in casas:
            vertices,tri=casas[i][:2]
            error[q]=validation(vertices,tri,p[q])
        else:error[q]=inicio[q]
    assert np.isfinite(error).all()
    return dict(inicial=stats(inicio),capa_villa=stats(error),ids_con_capa_previa=[i for i in ids if i in casas])
def pared(alzado,base,fachadas,grosor=.09):
    """Sólido estanco con rebajes. Se mantiene la arista catastral de cada tramo.
    Las entradas se expresan como [tipo,abscisa,cota,ancho,alto,profundidad].
    Todos los vértices de las aristas topológicas tienen índice compartido.
    """
    pts,indices,fc=[],{},[]
    def poner(x,y,z):
        q=tuple(round(float(v),6)for v in [x,y,z])
        if q not in indices:
            indices[q]=len(pts)
            pts.append(q)
        return indices[q]
    techo=np.array(alzado['puntos']);techo[:,2]-=grosor
    bot=techo.copy();bot[:,2]=base
    for f in alzado['tri']:
        fc.append([poner(*techo[i])for i in f])
        fc.append([poner(*bot[i])for i in reversed(f)])
    n=0
    for _,(contorno,vanos) in fachadas.items():
        linea=LineString(contorno)
        q=[(linea.project(Point(*p[:2])),p) for p in techo if linea.distance(Point(*p[:2]))<.00001]
        q.sort(key=lambda t:t[0])
        assert abs(q[-1][0]-linea.length)+abs(q[0][0])<.0001
        u,z=zip(*[(s,p[2])for s,p in q])
        # Se conservan las esquinas de los zócalos y la línea quebrada de los hastiales.
        e={s:p for s,p in q}
        def punto(s,h,d=0):
            if s in e and d==0:return poner(*e[s][:2],h)
            j=np.clip(np.searchsorted(u,s),1,len(q)-1)
            a,b=q[j-1],q[j]
            t=(s-a[0])/(b[0]-a[0])
            x,y=(b[1][:2]-a[1][:2])/(b[0]-a[0])
            return poner(*(a[1][:2]*(1-t)+b[1][:2]*t+np.array([y,-x])*d),h)
        hoyos=[]
        for tipo,x,h,w,H,d in vanos:
            anillo=[(x-w*.5,h),(x+w*.5,h),(x+w*.5,h+H),(x-w*.5,h+H)]
            hoyos.append(anillo)
            f=[punto(*p) for p in anillo]
            b=[punto(*p,-d) for p in anillo]
            fc.append(b)
            for i in range(4):fc.append([f[i-1],f[i],b[i],b[i-1]])
            n+=1
        r=[(s,base)for s in u]+list(zip(reversed(u),reversed(z)))
        pol=Polygon(r,hoyos)
        if not pol.is_valid:raise ValueError((contorno,vanos))
        # Resolver cada cambio de alineación con un recorte vertical para que
        # cada triángulo pertenezca a una arista, sin caras diagonales flotantes.
        lotes=[pol]
        for s in u[1:-1]:
            if any(min(l[0]for l in h)<s<max(l[0]for l in h)for h in hoyos):continue
            lotes=[k for p in lotes for k in split(p,LineString([(s,base-1),(s,max(z)+1)])).geoms]
        for parte in lotes:
            for t in constrained_delaunay_triangles(parte).geoms:
                if t.area>1e-10:fc.append([punto(*p) for p in list(t.exterior.coords)[:3]])
    pares=Counter(tuple(sorted((i,j)))for f in fc for i,j in zip(f,f[1:]+f[:1]))
    assert set(pares.values())=={2},[(pts[i],pts[j])for (i,j),k in pares.items()if k!=2][:6]
    return dict(puntos=pts,caras=fc,vanos=n)

