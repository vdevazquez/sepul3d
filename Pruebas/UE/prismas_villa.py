"""Descomposición de obstáculos del entorno sin cerrar entrantes con el casco convexo."""
from math import dist
from functools import lru_cache
from pathlib import Path
from collections import Counter
import json,hashlib
from capas import lados,area,determinante
def lienzo(a,b):
    return tuple(sorted((tuple(a),tuple(b))))
def separar(p):
    # Conservar el polígono cuando el lector admite su forma completa.
    contorno=p if area(p)>0 else p[::-1]
    n=len(p)
    assert len({tuple(a)for a in contorno})==n and n<=32
    if all(determinante(contorno[i-1],v,contorno[(i+1)%n])>1.e-8 for i,v in enumerate(contorno)):
        return [p]
    # En polígonos sencillos la triangulación orientada se debe cubrir una
    # sola vez. Se escoge la que maximiza la menor altura de triángulo.
    @lru_cache(maxsize=None)
    def resolver(i,j):
        if j==i+1:return (float('inf'),[])
        a,b=contorno[i],contorno[j]
        mejor=(0,[])
        for k in range(i+1,j):
            c=contorno[k]
            h=determinante(a,c,b)/max(dist(a,b),dist(a,c),dist(c,b))
            if h<=mejor[0]:continue
            r,x=resolver(i,k);s,y=resolver(k,j)
            if min(h,r,s)>mejor[0]:
                mejor=min(h,r,s),x+[[a,c,b]]+y
        return mejor
    h,tri=resolver(0,n-1)
    assert h>.002 and len(tri)==n-2,(p,h)
    # Misma frontera orientada y cancelación exacta de cada diagonal.
    frontera=Counter((tuple(a),tuple(b))for a,b in lados(contorno))
    aristas=Counter((tuple(a),tuple(b))for t in tri for a,b in lados(t))
    assert not (frontera-aristas)
    interior=aristas-frontera
    assert len(interior)==2*(n-3)
    assert all(c==1 and interior[b,a]==1 for (a,b),c in interior.items())
    assert all(area(t)>0 for t in tri)
    assert abs(sum(area(t) for t in tri)-abs(area(p)))<1.e-8
    return tri

def convertir(raiz,archivo,objetos,meta):
    clave=archivo.relative_to(raiz).as_posix()
    mapa=Path(__file__).with_name('PrismasVilla.json')
    doc=json.loads(mapa.read_bytes())[clave]
    assert doc['sha256']==hashlib.sha256(archivo.read_bytes()).hexdigest()
    assert len(objetos)==len(doc['bases'])
    total=[];partidos=0
    for i,(o,d)in enumerate(zip(objetos,doc['bases'])):
        abajo=d['base'];arriba=d['techo']
        assert i==d['objeto']and arriba==o['Zsuperior']
        assert abajo<=min(d['visita'],d['referencia'])-.11999 and arriba-abajo>=o['alto']-1.e-5
        piezas=separar(o['puntos'])
        partidos+=int(len(piezas)>1)
        for p in piezas:
            total.append(dict(objeto=i,puntos=p,alto=arriba-abajo,Zinferior=abajo,Zsuperior=arriba))
    perfil=mapa.relative_to(raiz).as_posix()
    meta.update(prismas=len(total),no_convexos=partidos,perfil=perfil,perfil_sha256=hashlib.sha256(mapa.read_bytes()).hexdigest())
    return total
