"""Contrasta la prueba y la pieza activa por triángulos, incluidos colores y coordenadas de textura."""
from pathlib import Path
from collections import Counter
import numpy as np,sys,hashlib,json
P=Path(__file__).parent.resolve();G=P.parents[1]
sys.path.insert(0,str(G))
from leer_glb import primitivas
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ref,ens,act=P/'Herrajes_A.glb',P/'Herrajes_B.glb',G/'Bajada_ensayo.glb'
def componentes(p):
    c=Counter();P=[]
    for label,xyz,normal,color,uv,indices in primitivas(p):
        material=label.split(' · ')[0]
        firma=np.column_stack([xyz,normal,color,uv])[indices]
        for tri in firma:c[(material,tri.tobytes())]+=1
    return c
a,b,z=map(componentes,[ref,ens,act])
assert b==z
sobra,entra=a-z,z-a
def delta(diff):
    tris=np.stack([np.frombuffer(k[1],dtype=np.float64).reshape((3,11))[:,:3]for k in diff.elements()])
    x0=np.array([-29.10,-38.70]);T=np.array([-23.43,-37.36])-x0;T/=np.linalg.norm(T);N=np.r_[T[1],-T[0]]
    u=(tris[...,:2]-x0)@T;d=(tris[...,:2]-x0)@N
    datos=dict(caras=len(tris),materiales=dict(Counter(k[0]for k in diff.elements())),z_extremos_m=[round(float(t),6) for t in [tris[:,:,2].min(),tris[:,:,2].max()]])
    assert d.min()>=.015 and d.max()<1.26 and u.min()>.29 and u.max()<3.27
    return datos,np.stack([u,d,tris[:,:,2]],axis=-1)
antes,pa=delta(sobra);despues,pb=delta(entra)
control={'antes':antes,'despues':despues,'iguales':sum((a&z).values()),'propuesta_y_activa_mismos_triangulos':True,'anclajes':[]}
for u,d,h,vol in [(.314,.674,81.171,.462),(3.235,.674,81.171,.572),(1.11,.457,78.61,.466)]:
    alto=h+.918
    barra=pb[(abs(pb[:,:,0]-u)<.022).all(axis=1)]
    assert len(barra)==28
    origen=barra.reshape((-1,3));anclado=origen[origen[:,1]<d]
    # El pasamanos en paño.py está entre d−21 y d+19 mm, con altura h−25 a h+18 mm.
    dist=np.abs(anclado[:,1]-d)
    assert np.all(dist<.021) and np.all((anclado[:,2]>=alto-.025)&(anclado[:,2]<=alto+.018))
    control['anclajes'].append(dict(abscisa_m=u,frente_m=d,z_local_m=round(alto,6),extremo_m=round(vol+d,6),
        perfiles=len(np.unique(anclado,axis=0)),distancia_max_cara_inicial_al_eje_mm=round(float(dist.max())*1000,3)))
assert len(pb)==152 and len(pa)==48
assert min(despues['z_extremos_m'])>79.5
control['sha256']={p.name:sha(p)for p in [ref,ens,act,G/'Bajada_ensayo.blend',G/'mobiliario_bajada.json',G/'modelo_bajada.py',P/'previo.py.txt',P/'estudiar.py']}
(P/'Control.json').write_text(json.dumps(control,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(control['iguales'],antes,despues)
