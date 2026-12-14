"""Envolventes por intersección de planos LiDAR. No dependen de la fotografía.
Ejecutar con el Python geoespacial del proyecto. Unidades locales de Blender.
"""
import sys,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
raiz=Path(__file__).resolve().parent
sys.path.insert(0,str(raiz.parent/'Lucernarios/Fondo'))
from preparar import *
from shapely import LineString,union_all,polygonize,get_parts,simplify
src=raiz.parents[1]/'Precision/Fueros/Oeste/Observaciones.npz'
def datos():
    f=np.load(src,allow_pickle=False)
    return np.column_stack([f[j] for j in 'xyzc']).astype(float)
def separar(i,nube):
    p=Polygon(P[i][1][0])
    zona=contains_xy(p.buffer(-.40),*nube[:,:2].T)
    v=nube[zona&(nube[:,3]==6),:3]
    parc=np.random.default_rng(i).permutation(len(v))
    ajuste=np.ones(len(v),bool);ajuste[parc[::5]]=False
    planos=modelo(v,i)['planos']
    assert len(planos)==5
    return p,v[ajuste],v[~ajuste],planos,nube[zona&(nube[:,3]==5),:3]
def pliegues(i,l,xy):
    t=np.c_[xy,np.ones(len(xy))]@l.T
    # 0490, dos pendientes con quiebro por cada lado de la cumbrera.
    # 0488 y 0489 comparten el cuerpo norte y tienen dos alas distintas al sur.
    if i==490:
        grupos=[np.maximum(t[:,0],t[:,4]),np.maximum(t[:,1],t[:,3]),t[:,2]]
    else:
        a,b,c,d,e,u,v,w,h,g=t.T
        grupos=[a,u,c,v,np.maximum.reduce([np.minimum(b,d),np.minimum(w,g),h])]
    return np.minimum.reduce(grupos)
def sin_colineales(anillo):
    q=np.asarray(anillo.coords[:-1])
    u=q-np.roll(q,1,axis=0);v=np.roll(q,-1,axis=0)-q
    d=np.linalg.det(np.stack([u,v],axis=1))
    return q[abs(d)>1.e-9]
def paños(p,l,i):
    """Cortar por todas las posibles intersecciones y fundir cada plano activo."""
    lineas=[p.boundary]
    centro=np.array(p.centroid.coords[0])
    for a,b in combinations(l,2):
        vec=a[:2]-b[:2]
        d=np.linalg.norm(vec)
        if d<1.e-6:continue
        n=vec/d; punto=centro-(centro@n+(a[2]-b[2])/d)*n
        t=np.array([n[1],-n[0]])*80
        linea=LineString([punto+t,punto-t])
        if p.intersects(linea):lineas.append(linea)
    piezas=polygonize(get_parts(union_all(lineas)))
    regiones=[r for r in piezas.geoms if r.area>1e-12 and p.contains(r.representative_point())]
    xy=np.array([r.representative_point().coords[0]for r in regiones])
    z=pliegues(i,l,xy)
    resp=np.argmin(abs(np.c_[xy,np.ones(len(xy))]@l.T-z[:,None]),axis=1)
    area={};celdas=[]
    for j in sorted(set(resp.tolist())):
        grupo=union_all([r for r,k in zip(regiones,resp) if j==k])
        grupo=simplify(grupo,1.e-7,preserve_topology=True)
        for reg in get_parts(grupo):
            if reg.area<=1.e-7:continue
            reg=Polygon(sin_colineales(reg.exterior),[sin_colineales(r) for r in reg.interiors if Polygon(r).area>1e-7])
            assert reg.is_valid and reg.area>1.e-7
            celdas.extend(r.exterior.coords[:3]for r in constrained_delaunay_triangles(reg).geoms)
        area[j]=red(grupo.area)
    u,f,b=indexar(p,np.array(celdas))
    return np.c_[u,pliegues(i,l,u)],f,b,area
from scipy.optimize import least_squares
def refinar(u,f,p,a,n):
    # El quiebro en los faldones de 0490 deja un desnivel no observado al
    # prolongar sin restricciones sus planos. Corrección Z de los 16 vértices
    # de la envolvente sobre retornos interiores y de la propia línea de alero.
    arista=contains_xy(p,*n[:,:2].T)&~contains_xy(p.buffer(-.40),*n[:,:2].T)&(n[:,3]==6)
    datos=np.vstack([a,n[arista,:3]])
    v=u.copy()
    g=datos[:,:2]
    A=np.zeros((len(g),len(v)))
    for ids in f:
        b=np.linalg.inv(np.c_[v[ids,:2],np.ones(3)])
        co=np.c_[g,np.ones(len(g))]@b
        k=(co.min(axis=1)>=-1e-7)
        A[np.ix_(k,ids)]=co[k]
    sel=A.sum(axis=1)>.99
    t=A[sel]
    b=datos[sel,2]-(A@v[:,2])[sel]
    res=least_squares(lambda x:np.r_[t@x-b,x*1.8],np.zeros(len(v)),loss='soft_l1',f_scale=.062,bounds=(-.65,.65))
    assert res.success
    v[:,2]+=res.x
    return v,dict(n_borde_interior=int(arista.sum()),ajuste_z_m=red(res.x))
def testigos(i,n,p,tri,limite):
    fachadas={}
    for j in ([6,5] if i==490 else [4]):
        a,b=np.array(P[i][1][0][j:j+2][::-1])
        t=(b-a)/np.linalg.norm(b-a)
        x=(n[:,:2]-a)@t;d=(n[:,:2]-a)@np.array([t[1],-t[0]])
        m=(x>=0)&(x<=np.linalg.norm(b-a))&(d>.33)&(d<.68)&(n[:,3]==6)&(n[:,2]>(88 if i==490 else 82))
        pts=n[m]
        if not len(pts):continue
        fachadas[j]=dict(n=len(pts),z_p05_p50_p95_m=red(np.percentile(pts[:,2],[5,50,95])),
           separacion_exterior_p05_p95_m=red(np.percentile(d[m],[5,95])),
           aviso='Banda 33–68 cm. La distancia de esta banda no mide el vuelo exacto de la cubierta.')
    return fachadas
def remates(i,n,p,a,c5,tri):
    # Ventanas de búsqueda de los contrastes de cubierta visibles en ambos años.
    # La altura se deriva de muestras C5 y C6 de ajuste. No se fija el uso del conducto.
    zonas={488:[],489:[(-77.66,-46.30,.91,.69)],490:[
          (-55.85,-49.79,.94,1.32),(-55.93,-40.39,.65,.62),(-55.98,-44.13,.76,.71),
          (-46.78,-46.75,.70,.62),(-47.99,-40.46,.70,.68),(-43.99,-39.17,.66,.62),
          (-33.54,-40.59,.60,.69),(-31.19,-32.93,.52,.72)]}
    ret=[]
    for x,y,w,d in zonas[i]:
        q=np.vstack([a,c5])
        v=q[np.linalg.norm(q[:,:2]-[x,y],axis=1)<(1.12 if w>.8 else .85)]
        h=corte_vertical(tri,v[:,:2]);v=v[(v[:,2]-h)>.55]
        if len(v)<3:continue
        z=np.percentile(v[:,2],85)
        alto=v[v[:,2]>=z-.42]
        if len(alto)<2:continue
        xy=np.mean(alto[:,:2],axis=0)
        basez=float(corte_vertical(tri,xy[None,:])[0])
        assert p.contains(Point(*xy))
        ret.append(dict(centro=red(xy),n=len(v),n_cima=len(alto),z_cubierta=red(basez),
            z_cima=red(z),ancho_ensayo_m=w,fondo_ensayo_m=d))
    return ret
def construir():
    nube=datos()
    seg={i:separar(i,nube)for i in (488,489,490)}
    ter=soporte()
    salida={}
    for i,(p,a,reserva,ajuste,c5) in seg.items():
        planos=ajuste if i==490 else seg[488][3]+seg[489][3]
        l=np.array([v['abc_xyz'] for v in planos])
        u,f,b,area=paños(p,l,i)
        ajuste_z=None
        if i==490:u,ajuste_z=refinar(u,f,p,a,nube)
        tri=u[f];g=contorno(p,.075)
        zp=corte_vertical(ter,g);z=pliegues(i,l,g)
        assert np.isfinite(zp).all()
        if i==490:
            a0=np.stack([u[j]for j,k in b]);a1=np.stack([u[k]for j,k in b])
            lineas=a1-a0
            m=g[:,None,:]-a0[None,:,:2]
            t=np.clip(np.sum(m*lineas[None,:,:2],axis=2)/np.sum(lineas[:,:2]**2,axis=1),0.,1.)
            kk=np.argmin(np.linalg.norm(m-lineas[None,:,:2]*t[:,:,None],axis=2),axis=1)
            z=a0[kk,2]+t[np.arange(len(g)),kk]*lineas[kk,2]
        basez=min(apoyos_vigentes().get(str(i),vol[i][0]),vol[i][0],float(zp.min()-.16))
        ctrl=dict(planos=planos,correccion_z=ajuste_z,area_activa_por_plano_m2=area,area_total_m2=red(p.area),
          ajuste=errores(tri,a),reserva=errores(tri,reserva),otras_clase_5=errores(tri,c5),
          error_reserva_base_p50_p95_m=red(np.percentile(abs(reserva[:,2]-vol[i][1]),[50,95])),
          rango_z_m=red([u[:,2].min(),u[:,2].max()]),suelo_perimetro_m=red([zp.min(),zp.max()]),
          altura_alero_min_max_m=red([(z-zp).min(),(z-zp).max()]))
        salida[i]=dict(id=i,remates=remates(i,nube,p,a,c5,tri),testigos=testigos(i,nube,p,tri,b),puntos=np.round(u,6).tolist(),tri=f.tolist(),limite=b,
             z_base_m=round(basez,4),tono={488:'805d49',489:'87604a',490:'916149'}[i],control=ctrl)
        print(i,len(f),area,ctrl['reserva'],ctrl['rango_z_m'],ctrl['suelo_perimetro_m'],flush=True)
    for i in (488,489):
        otro=977-i
        p,q=seg[i][0],seg[otro][0]
        borde=p.intersection(q)
        v=salida[i]
        nodos=[j for j,k in v['limite'] if borde.distance(Point(v['puntos'][j][:2]))<1.e-5]
        v['medianera_m']=[v['puntos'][j]for j in nodos]
    assert sorted(salida[488]['medianera_m'])==sorted(salida[489]['medianera_m'])
    return dict(fuente='Arte/Precision/Fueros/Oeste/Observaciones.npz',sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
       descripcion='Nube PNOA 13/09/2025. Cota H−900 y origen E437250 N4572050. EPSG 25830. Ajuste con clase 6 a más de 40 cm de la arista. Uno de cada cinco retornos reservado con semilla igual al número de parte. La reserva mide la envolvente sin chimeneas.',
       partes=salida)
if __name__=='__main__':
    d=construir()
    (raiz/'Cubiertas.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
