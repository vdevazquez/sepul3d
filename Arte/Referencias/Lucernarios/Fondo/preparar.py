"""Limita las cubiertas a la huella catastral recibida. Cada corte se expresa en la malla local UTM."""
from pathlib import Path
import sys,math,collections,hashlib
sys.dont_write_bytecode=True
from diagnostico import *
from shapely import constrained_delaunay_triangles, get_parts
from scipy.spatial import Delaunay
candidatas=[280,442,444,479,480,487,702,703,726,727,731,732,733,744,779,781]
registros={q['id']:q for q in leer(base/'Planos.json')}
def lados(centro,frente):
    v=centro
    u=np.array([-frente[1],frente[0]])
    return Polygon([v-128*u,v+128*u,v+128*u+128*frente,v-128*u+128*frente])
def planos_en_poligono(p,L):
    origen=np.array(p.centroid.coords[0]);partes=[]
    for i,h in enumerate(L):
        q=p
        for j,l in enumerate(L):
            if i==j:continue
            a,b,c=l-h
            n=np.array([a,b]);k=n@n
            assert k>1e-9
            cero=origen-(origen@n+c)*n/k
            q=q.intersection(lados(cero,n/np.sqrt(k)))
        for region in get_parts(q):
            if region.area<=1.e-7:continue
            partes.extend(r.exterior.coords[:3]for r in constrained_delaunay_triangles(region).geoms)
    return np.array(partes)
def reticula(p,paso):
    """Triangulación de un polígono simple con subdivisión compatible de sus aristas."""
    # Contorno en los vértices DGC y espaciado regular sobre las aristas. La triangulación
    # interna se hace sobre una rejilla triangular para limitar diferencias de pendiente.
    o=[]
    for a,b in zip(p.exterior.coords,p.exterior.coords[1:]):
        n=math.ceil(math.dist(a,b)/paso)
        o.extend(np.linspace(a,b,n,endpoint=False).tolist())
    x,y,X,Y=p.bounds
    u,v=np.meshgrid(np.arange(x,X,paso),np.arange(y,Y,paso*.8660254))
    u[::2]+=.5*paso
    q=contains_xy(p.buffer(-paso*.45),u,v)
    xy=np.vstack((o,np.c_[u[q],v[q]]))
    g=xy[Delaunay(xy).simplices]
    return g[contains_xy(p,*g.mean(axis=1).T)&(abs(np.linalg.det(g[:,1:]-g[:,0:1]))>1.e-8)]
def indexar(p,t):
    vertices=[];idx={};caras=[];edge=set()
    for fila in t:
        face=[]
        for x,y in fila:
            key=(round(float(x),6),round(float(y),6))
            if key not in idx:
                idx[key]=len(vertices);vertices.append(key)
            face.append(idx[key])
        a,b,c=[vertices[j]for j in face]
        det=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if det<0:face.reverse()
        assert abs(det)>1.e-9
        for a,b in zip(face,face[1:]+face[:1]):
            if (b,a)in edge:edge.remove((b,a))
            else:
                assert (a,b)not in edge;edge.add((a,b))
        caras.append(face)
    u=np.array(vertices);f=np.array(caras,dtype=int)
    area=float(np.linalg.det(u[f[:,1:]]-u[f[:,0:1]]).sum()*.5)
    contorno=sum(math.dist(u[a],u[b])for a,b in edge)
    assert abs(area-p.area)<.0004,(area,p.area)
    assert abs(contorno-p.length)<.0001,(contorno,p.length)
    assert len(edge)==len(set(a for a,b in edge))==len(set(b for a,b in edge))
    return u,f,sorted(edge)
def local(uv,q,radio=.78):
    dist,j=cKDTree(q[:,:2]).query(uv,min(22,len(q)))
    z=q[j,2];v=q[j,:2]-uv[:,None]
    reg=np.stack([np.ones_like(z),v[:,:,0],v[:,:,1]],axis=2)
    s0=np.median(z[:,:8],axis=1)
    # Los puntos de fachada o de aleros ajenos pueden quedar varios metros por debajo.
    luz=np.exp(-dist**2/np.maximum(radio,dist[:,0:1]+.36)**2)
    peso=luz/(1+((z-s0[:,None])/.33)**2)
    for k in range(4):
        r=reg.transpose(0,2,1)*peso[:,None]
        fit=np.linalg.solve(r@reg+np.diag([1.e-9,.029,.029]),r@z[...,None])
        resid=z-(reg@fit)[:,:,0]
        peso=luz/(1+(resid/.137)**2)
    out=fit[:,0,0]
    # Límite de extrapolación en el último metro de arista.
    out=np.maximum(np.minimum(out,np.percentile(z[:,:8],85,axis=1)+.39),np.percentile(z[:,:8],15,axis=1)-.39)
    bloque=np.linalg.norm(fit[:,1:,0],axis=1)>.8
    out[bloque]=s0[bloque]
    return out
def porcion(i,d,tree):
    p=Polygon(P[i][1][0]);q=d[tree.query_ball_point(p.centroid.coords[0],42)]
    interior=q[contains_xy(p.buffer(-.40),*q[:,:2].T)]
    muestra=interior[interior[:,3]==6];orden=np.random.default_rng(i).permutation(len(muestra))
    a=muestra[np.delete(orden,np.arange(0,len(orden),5))];b=muestra[orden[::5]]
    otras=interior[interior[:,3]==5]
    if i==779:
        orden=np.random.default_rng(979).permutation(len(otras))
        a=np.vstack((a,otras[np.delete(orden,np.arange(0,len(orden),5))]))
        b=np.vstack((b,otras[orden[::5]]))
    c=interior[interior[:,3]==12]
    return p,a,b,c
def errores(tod,c):
    if not len(c):return dict(n=0)
    z=corte_vertical(tod,c[:,:2])
    assert np.isfinite(z).all()
    e=z-c[:,2];r=abs(e)
    return dict(n=len(c),mediana_sesgo_m=red(np.median(e)),error_abs_p50_p90_p95_max_m=red(np.percentile(r,[50,90,95,100])),
        porcentaje_a_20cm=red(100*np.mean(r<=.20)),porcentaje_a_40cm=red(100*np.mean(r<=.40)),
        caen_mas_de_1m_bajo_cubierta=int((e>1).sum()),superan_en_mas_de_1m=int((e< -1).sum()))
def modelar(i,p,a,b,c,apoyo):
    if i in [731,733,702,779]:
        paso={731:.95,733:1.27,702:.84,779:.88}[i]
        u,f,h=indexar(p,reticula(p,paso))
        z=local(u,a)
        metodo='superficie local'
    else:
        l=planos(registros[i])
        u,f,h=indexar(p,planos_en_poligono(p,l))
        z=prediccion(l,u)
        metodo='planos'
    v=np.c_[u,z]
    t=v[f]
    mat=t[:,1:,:]-t[:,0:1,:]
    grad=np.linalg.solve(mat[:,:,:2],mat[:,:,2:3])[:,:,0]
    pendientes=np.linalg.norm(grad,axis=1)
    tol=apoyo[str(i)]
    zmin=round(min(tol['base_anterior_m'],tol['suelo_perimetro_min_max_m'][0]-.16),4)
    # Color de estudio en una gama discreta. Sin texturas fotográficas.
    tono='865e47'
    if i in [732,280,727,726]:tono='a56749'
    if i in [444,487,744,781]:tono='95684f'
    if i in [731]:tono='625e5d'
    if i in [702,703]:tono='805d4f'
    return dict(id=i,puntos=np.round(v,6).tolist(),tri=f.tolist(),limite=h,z_base_m=zmin,tono=tono,
                control=dict(metodo=metodo,n_ajuste=len(a),reserva=errores(t,b),solape=errores(t,c),
                  error_plano_original_p50_p95_m=red(np.percentile(abs(b[:,2]-vol[i][1]),[50,95])),
                  pendiente_p50_p95_max_pct=red(np.percentile(pendientes*100,[50,95,100])),
                  z_min_max_m=red([z.min(),z.max()]),area_2d_m2=red(p.area)))
def construir(d):
    tree=cKDTree(d[:,:2])
    apoyo=leer(base/'Apoyos.json')
    out=[]
    for i in candidatas:
        j=modelar(i,*porcion(i,d,tree),apoyo)
        out.append(j)
        x=j['control']
        print(i, len(j['tri']),x['z_min_max_m'],x['pendiente_p50_p95_max_pct'],x['reserva']['error_abs_p50_p90_p95_max_m'], x['solape'].get('error_abs_p50_p90_p95_max_m'),flush=True)
    return out
if __name__=='__main__':
    out=construir(np.load(sys.argv[1],allow_pickle=False))
    (base/'Propuestas.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
