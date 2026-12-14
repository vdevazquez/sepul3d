"""Lámina autónoma y controlada del encuentro entre el último paño alto y la ladera.
Se muestran rasantes derivadas. Los puntos de los vuelos no se distribuyen.
"""
from esquina import *
import shapely as sh
s=np.array(leer(A/'Nube/suelo2025.json'))
def variante(p):
    f=leer(P/p)
    v=s.copy()
    for i,j,h,k in f['nodos']:
        assert v[i,j]==h
        v[i,j]=k
    return v
ancha=variante('Nodos_prueba.json')
estrecha=variante('Nodos_estrecha.json')
us=np.round(np.arange(-1.,4.001,.05),3)
ds=np.round(np.arange(-.8,1.8001,.025),3)
indices=[0,1,2]
rasantes=[]
for u in us:
    p=xy(u,ds)
    rasantes.append(np.stack([np.rint(1000*superficie(m,p)).astype(int)for m in (s,estrecha,ancha)]).tolist())
planta=sh.Polygon(leer(A.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')[490][1][0])
def nodos(m):
    a,b=np.where(m!=s);p=np.c_[b-305,305-a]*.5
    u,d=ejes(p)
    return [[round(v,4),round(w,4),bool(estrecha[i,j]!=s[i,j]),bool(planta.contains(sh.Point(k)))] for v,w,i,j,k in zip(u,d,a,b,p)]
plt=dict(u=us.tolist(),d=ds.tolist(),m=rasantes,n=nodos(ancha))
ref=(P/'perfil.tmpl').read_text(encoding='utf-8')
assert ref.count('__DATOS__')==1
(P/'Perfil.html').write_text(ref.replace('__DATOS__',json.dumps(plt,separators=(',',':'))),encoding='utf-8')
