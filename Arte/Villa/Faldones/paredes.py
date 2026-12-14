"""Despiece por cotas. Construcción de muros entre cubiertas con saltos reales.
Todas las caras comparten las mismas líneas de rotura en planta. Las paredes
interiores sólo alcanzan la cota del tejado inferior. Coordenadas relativas ENU.
"""
from escalones import *
from shapely.ops import split
from shapely import difference,symmetric_difference,is_valid
from collections import defaultdict
def lineas_corte(p,d):
    if 'hijos'not in d:
        g=np.array(d['planos'])
        for k,r in dividir(p,g,d['grupos'],d['forma']):
            yield g[k],r
        return
    n=np.asarray(d['corte'][:2]);t=np.array([-n[1],n[0]])*2500.
    c=-n*d['corte'][2]/(n@n)
    for r in split(p,LineString([c+t,c-t])).geoms:
        idx=int(n@r.representative_point().coords[0]+d['corte'][2]>=0)
        yield from lineas_corte(r,d['hijos'][idx])
def celdas(hu,d):
    # Consolidar caras coplanarias después de las divisiones locales.
    lineas=[hu.exterior,*hu.interiors]
    div=list(lineas_corte(hu,d))
    div.extend((np.array(t['plano']),Polygon(t['anillo']))for t in d.get('anexos',[]))
    for g,p in div:
        lineas.extend((p.exterior,*p.interiors))
    G=[];poligonos=defaultdict(list)
    for celda in get_parts(polygonize(get_parts(union_all(lineas,grid_size=1/PREC)))):
        centro=celda.representative_point()
        if not hu.covers(centro) or celda.area<1e-10:continue
        X=matriz(np.array(centro.coords))
        altura0=evaluar_recortes(X,d)[0]
        ref=min(div,key=lambda t:(abs(X[0]@t[0]-altura0),t[1].distance(centro)))
        comprobar(abs(X[0]@ref[0]-altura0)<.00001,'celda sin correspondencia')
        k=tuple(ref[0])
        if k not in G:G.append(k)
        poligonos[G.index(k)].append(celda)
    zonas=[]
    for k,pols in poligonos.items():
        unido=union_all(pols,grid_size=1/PREC)
        zonas.extend((k,p)for p in get_parts(unido) if p.area>1e-10)
    return np.array(G),zonas
def montaje(hu,d):
    G,zonas=celdas(hu,d)
    comprobar(len(zonas)>0,'sin faldones')
    def key(x):return tuple(np.rint(np.asarray(x)*PREC).astype(int).tolist())
    def vec(x):return np.array([x[0]/PREC,x[1]/PREC,1])
    def anillos(pol):
        for r in [pol.exterior,*pol.interiors]:yield list(map(key,r.coords))
    orig={x for ring in anillos(hu)for x in ring}
    lados={};vecinos=defaultdict(set)
    for k,pol in zonas:
        for ring in anillos(pol):
            for a,b in zip(ring,ring[1:]):
                lados.setdefault(tuple(sorted([a,b])),[]).append(k)
                vecinos[a].add(b);vecinos[b].add(a)
    insertar={}
    for (a,b),ids in lados.items():
        comprobar(len(ids)<=2,'arista múltiple')
        if len(ids)==2:
            dif=G[ids[0]]-G[ids[1]]
            v=vec(a)@dif;w=vec(b)@dif
            if v*w<0 and min(abs(v),abs(w))>.009:
                centro=key(((v*vec(b)-w*vec(a))/(v-w))[:2])
                if centro not in (a,b):insertar[a,b]=insertar[b,a]=centro
    # Retirar únicamente los puntos de paso colineales. Mantener el Catastro,
    # los cambios de dirección y los vértices en que entra otra arista.
    quitar=set()
    for x,ady in vecinos.items():
        if x in orig or len(ady)!=2:continue
        a,b=ady
        if (x,a)in insertar or (x,b)in insertar:continue
        u=vec(a)[:2]-vec(x)[:2];v=vec(b)[:2]-vec(x)[:2]
        if u@v<0 and abs(np.linalg.det([u,v]))<min(np.linalg.norm(u),np.linalg.norm(v))*.000035:quitar.add(x)
    triangulos=[];kface=[];cotas=defaultdict(set);superficie=[]
    for k,pol in zonas:
        contornos=[]
        for r in anillos(pol):
            r2=[]
            for a,b in zip(r,r[1:]):
                if a not in quitar:r2.append(a)
                if (a,b)in insertar:r2.append(insertar[a,b])
            comprobar(len(r2)>2,'faldón sin área')
            contornos.append(np.array(r2)/PREC)
        p=Polygon(contornos[0],contornos[1:])
        comprobar(p.is_valid,'anillo inválido')
        for tri in constrained_delaunay_triangles(p).geoms:
            i,j,r=map(key,tri.exterior.coords[:3])
            if not tri.exterior.is_ccw:j,r=r,j
            triangulos.append((i,j,r));kface.append(k)
            superficie.append(tri.area)
            for x in (i,j,r):cotas[x].add(k)
    areas=np.asarray(superficie)
    comprobar(len(areas)>0 and min(areas)>1e-8,'triángulos diminutos')
    comprobar(abs(areas.sum()-hu.area)<.000024*hu.length,'diferencia de planta')
    comprobar(orig<=cotas.keys(),'vértice catastral ausente')
    vert=[];idx={}
    for x,facetas in cotas.items():
        filas=sorted([(vec(x)@G[k],k)for k in facetas])
        grupos=[]
        for z,k in filas:
            if not grupos or z-grupos[-1][0][0]>.017:grupos.append([])
            grupos[-1].append((z,k))
        for g in grupos:
            for z,k in g:idx[x,k]=len(vert)
            vert.append([x[0]/PREC,x[1]/PREC,round(np.mean([e[0]for e in g]),2)])
    v=np.array(vert);t=[];pared=[];lim=[]
    aristas={}
    for tri,k in zip(triangulos,kface):
        caras=[idx[x,k] for x in tri]
        t.append(caras)
        for a,b in zip(tri,tri[1:]+tri[:1]):
            comprobar((a,b)not in aristas,'lado repetido')
            aristas[a,b]=k
    for (a,b),k in aristas.items():
        x,y=idx[a,k],idx[b,k]
        if (b,a)not in aristas:
            lim.append([x,y]);continue
        h=aristas[b,a];u,w=idx[a,h],idx[b,h]
        if x==u and y==w:continue
        du=v[x,2]-v[u,2];dv=v[y,2]-v[w,2]
        comprobar(du*dv>=0,'arista con cruce de niveles')
        if du+dv<0:continue
        if y!=w:pared.append([u,w,y])
        if x!=u:pared.append([u,y,x])
    l=np.array(lim);t=np.array(t)
    comprobar(len(set(map(tuple,v[l[:,0],:2])))==len(l),'anillo quebrado')
    comprobar(set(map(tuple,v[l[:,0],:2]))==set(map(tuple,v[l[:,1],:2])),'anillo abierto')
    long=np.linalg.norm(v[l[:,1],:2]-v[l[:,0],:2],axis=1)
    comprobar(abs(sum(long)-hu.length)<.0003,'contorno desplazado')
    comprobar(distance(points(v[l,:2].mean(axis=1)[:,:2]),hu.boundary).max()<.000066,'arista interior')
    comprobar(len(t)<3000 and len(v)<4000,'malla excesiva')
    ref=np.einsum('tni,ti->tn',matriz(v[t].reshape(-1,3)).reshape(-1,3,3),G[kface])
    comprobar(abs(ref-v[t,2]).max()<.022,'distorsión de plano')
    return v,t,l,np.array(kface),areas,G,pared
def construir_escalon(p,i,d,f,gr):
    a,b,_=separacion(i,f)
    c=f[a,:3];h=f[b,:3];m=soporte(c,h)
    v,t,l,idx,areas,G,paredes=montaje(p,d)
    h0=c[:,2]-evaluar_recortes(matriz(c),d)
    apoyo=abs(h0)<.24
    comprobar(max(abs(evaluar_malla(v,t,c)+h0))<.021,'deriva al cuantificar')
    k=abs(evaluar_malla(v,t,h))
    comprobar(np.mean(k>1.21)<.17,'apoyos incompatibles')
    comprobar(np.median(k[m])<np.median(abs(h[m,2]-alturas[i][1]))+.026,'sin avance')
    xy=testigos(p)
    z=evaluar_recortes(matriz(xy),d)
    x=np.vstack([xy,v[:,:2]])
    eleva=suelo(gr,x)
    falta=np.r_[z,v[:,2]]-eleva
    comprobar(np.min(falta)>.38,'contacto con el terreno')
    d0=cKDTree(c[apoyo,:2]).query(x)[0]
    comprobar(max(d0)<2.57 and np.percentile(d0[:len(xy)],95)<1.76,'zona sin respaldo')
    pts=matriz(c)
    yh=evaluar_recortes(pts,d)
    for j in np.unique(idx):
        area=areas[idx==j].sum()
        if area>.7:
            cant=int(np.sum((abs(yh-pts@G[j])<.001)&apoyo))
            comprobar(cant>=max(2,area*.58),'faldón sin apoyo suficiente')
    piso=int(np.floor(min(float(eleva.min())-.48,float(alturas[i][0]))*100))/100
    color=np.rint(np.percentile(f[a[apoyo],3:6],58,axis=0)).astype(int)
    return dict(parte=i,xyz=v.tolist(),caras=t.tolist(),borde=l.tolist(),piso=piso,color=color.tolist(),faldon=idx.tolist(),
                medianeras=paredes),dict(parte=i,area=round(p.area,4),distancia_m=stats(d0),altura_minima_m=round(float(min(falta)),3),
        residuo_ajuste=stats(abs(h0)),calibracion=stats(k),n_vertices=len(v),n_triangulos=len(t),n_paredes=len(paredes),planos=G.tolist(),regla=d)
def barrido(origen,destino,carpeta,lista=None):
    D=leer(destino/'Cuerpos.json');casos=leer(destino/'Aptitud.json')
    gr=np.load(carpeta/'Cotas.npy')*.01
    m=[];audit=[];razones={};c=Counter();s=Counter()
    with np.load(origen/'Nuevas.npz')as nube:
        for i in lista or map(int,D):
            p=huella(i)
            try:
                k=casos[str(i)]['resumen']
                comprobar(k=='posible',k)
                cub,info=construir_escalon(p,i,D[str(i)],nube[str(i)],gr)
                m.append(cub);audit.append(info)
                k='ajustada'
            except Aplazar as a:k=str(a)
            c[k]+=1;s[k]+=p.area;razones[i]=k
    (destino/'Mallas.json').write_text(json.dumps(m,separators=(',',':'),allow_nan=False))
    escribir(destino/'Registro.json',audit)
    escribir(destino/'Resultado.json',razones)
    print(c)
    print({k:round(s[k])for k in s})
if __name__=='__main__':barrido(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),list(map(int,sys.argv[4:])))
