"""Verifica UV métricas y número de costuras verticales sobre el GLB real."""
from perfil import *
from collections import defaultdict,Counter
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
file=Path(sys.argv[1])if len(sys.argv)>1 else root.parent/'Castillo_ensayo.glb'
materials=list(glb(file))
normalizada=any(k=='Sillería · Regidor'for k,*_ in materials)
assert len(materials)==8+any(k.startswith('Mampostería clara · ')for k,*_ in materials)+normalizada
name,P,F,U=next(parts for parts in materials if parts[0]==('Mampostería · Castillo' if normalizada else 'Mampostería · Castillo_ensayo'))
# Regreso a metros a partir de las coordenadas normalizadas del atlas periódico.
if normalizada:U=U*4
i,j=F.ravel(),F[:,[1,2,0]].ravel()
match=np.abs(P[:,2]+U[:,1]-80)<.00001
# Los cuatro testeros planos desarrollan cada planta por separado. Separar
# los seis cuerpos curvos o quebrados que se han desenvuelto por todo su contorno.
xyz,inv=np.unique(P,axis=0,return_inverse=True)
a,b=inv[i],inv[j]
graph=csr_matrix((np.ones(len(a)),(a,b)),shape=(len(xyz),len(xyz)))
count,components=connected_components(graph,directed=False)
sizes=np.bincount(components)
main=np.where(sizes>120)[0]
assert len(main)==6
selected=np.isin(components[inv],main)
selection=match[i]&match[j]&selected[i]&selected[j]
i,j=i[selection],j[selection]
length=np.linalg.norm(P[i]-P[j],axis=1)
assert min(length)>.0001
metric=np.linalg.norm(U[i]-U[j],axis=1)
pos=defaultdict(set)
for k in np.unique(np.r_[i,j]):pos[tuple(P[k])].add(round(float(U[k,0]),4))
branches=[]
mapping={tuple(v):i for i,v in enumerate(xyz)}
for code in main:
    cuts=[max(ds)-min(ds)for pt,ds in pos.items()if len(ds)>1 and components[mapping[pt]]==code]
    assert np.ptp(cuts)<.00025
    branches.append(dict(longitud_desarrollo_m=round(float(np.median(cuts)),5),altura_en_vertices=len(cuts)))
assert max(len(ds)for ds in pos.values())<=2
out=dict(material=name,primitivas=len(materials),triangulos_material=len(F),
    vertices_material=len(P),aristas_con_sentido=len(i),diferencia_absoluta_m=stats(metric-length),
    razon_uv_3d=np.percentile(metric/length,[1,50,99]).round(6).tolist(),costuras_m_y_puntos=branches,
    sha_glb=hashlib.sha256(file.read_bytes()).hexdigest(),
    version='U longitudinal. V de glTF igual a 80 menos Z local. Se agrupan los vértices coincidentes y se excluyen las tapas y otras caras sin esa proyección. La rugosidad añade pequeñas variaciones respecto al desarrollo.')
if normalizada:out.update(periodo_m=[4.,4.],version='UV glTF multiplicadas por 4 m para la comprobación. '+out['version'])
print(out)
(file.parent/'control_uv.json'if len(sys.argv)>1 else root/'control_uv.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
