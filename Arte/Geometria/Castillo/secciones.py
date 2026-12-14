"""Control de los seis cuerpos de mampostería y de los cambios de sección de las coronaciones.
Trabaja sobre el GLB de entrega. No identifica intersecciones entre cuerpos arquitectónicos distintos.
"""
from perfil import *
import shapely as sh
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from collections import Counter
file=Path(sys.argv[1])if len(sys.argv)>1 else root.parent/'Castillo_ensayo.glb'
materials=list(glb(file))
name,P,F,U=next(parts for parts in materials if parts[0] in ('Mampostería · Castillo_ensayo','Mampostería · Castillo'))
xyz,inv=np.unique(P,axis=0,return_inverse=True)
i,j=F.ravel(),F[:,[1,2,0]].ravel()
a,b=inv[i],inv[j]
graph=csr_matrix((np.ones(len(a)),(a,b)),shape=(len(xyz),len(xyz)))
count,components=connected_components(graph,directed=False)
sizes=np.bincount(components)
main=np.where(sizes>120)[0]
assert len(main)==6
out={'sha_glb':hashlib.sha256(file.read_bytes()).hexdigest(),'paso_Z_m':.05,
     'objeto':'Seis sólidos continuos de la mampostería. Se separan por conectividad después de soldar las posiciones idénticas. Cada arista debe tener dos caras. Cada sección debe ser simple y cerrada dentro de su propio cuerpo. Se ignoran interferencias entre cuerpos distintos.',
     'resultados':[]}
for k in main:
    use=components[inv[F[:,0]]]==k
    tri=P[F[use]]
    local=inv[F[use]]
    i,j=local.ravel(),local[:,[1,2,0]].ravel()
    incidence=Counter(zip(i,j))
    assert all(value==1 and incidence[q,p]==1 for (p,q),value in incidence.items())
    mn,mx=tri[:,:,2].min(),tri[:,:,2].max()
    low,high=tri[:,:,2].min(1),tri[:,:,2].max(1)
    bad=[];h0=np.arange(mn+.02137,mx,.05)
    for h in h0:
        if np.min(abs(tri[:,:,2]-h))<1e-6:h+=.000015
        mask=(low<h)&(high>h)
        p0=tri[mask];p1=p0[:,[1,2,0]]
        hits=(p0[:,:,2]-h)*(p1[:,:,2]-h)<0
        assert hits.any()and hits.sum()%2==0
        p0,p1=p0[hits],p1[hits]
        w=(h-p0[:,2])/(p1[:,2]-p0[:,2])
        xy=(p0[:,:2]+(p1[:,:2]-p0[:,:2])*w[:,None]).round(7).reshape((-1,2,2))
        xy=xy[np.any(xy[:,0]!=xy[:,1],axis=1)]
        assert len(xy)>0
        line=sh.line_merge(sh.multilinestrings(sh.linestrings(xy)))
        if not (sh.is_simple(line)and sh.is_closed(sh.get_parts(line)).all()):bad.append(round(float(h),6))
    rec=dict(triangulos=len(tri),vertices_unicos=int(sizes[k]),aristas_con_dos_caras=int(len(incidence)/2),z=(round(mn,5),round(mx,5)),secciones=len(h0),anomalias=bad)
    out['resultados'].append(rec)
    print(rec)
out['numero_de_cortes']=sum(q['secciones']for q in out['resultados'])
out['anomalias']=sum(len(q['anomalias'])for q in out['resultados'])
print(out['numero_de_cortes'],out['anomalias'])
(file.parent/'control_secciones.json'if len(sys.argv)>1 else root/'control_secciones.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
