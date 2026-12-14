"""Contraste independiente de la falda de la parte 0583 sobre la rasante activa.

Recorre las dos mallas del cliente. El mínimo de la cota a lo largo de cada tramo
se encuentra en uno de sus extremos o en el encuentro con otra cara de terreno.
"""
from pathlib import Path
import json
import math
import struct

raiz=Path(__file__).resolve().parents[2]
datos=raiz/'Content'/'Datos'
pie=raiz/'Arte/Precision/PieAzogue'
def leer(p):
    return json.loads(p.read_text(encoding='utf-8'))

def base():
    with (datos/'Maqueta.spl').open('rb') as f:
        firma,total,_=struct.unpack('<4sII',f.read(12))
        assert firma==b'SPL1'
        for _ in range(total):
            grupo,n,t=struct.unpack('<iII',f.read(12))
            if grupo!=583:
                f.seek(12*(n+t),1)
                continue
            puntos=list(struct.iter_unpack('<3f',f.read(12*n)))
            inferior=min(v[2] for v in puntos)
            contorno=[v for v in puntos if v[2]==inferior]
            assert len(contorno)==9 and n==18
            return contorno
    raise AssertionError('No se encuentra la parte 0583')

def trazado(puntos):
    with (datos/'Ensayos.spl').open('rb') as f:
        firma,total=struct.unpack('<4sI',f.read(8))
        assert firma==b'VIS1'
        for _ in range(total):
            grupo,n,t,*_=struct.unpack('<4I2f',f.read(24))
            if grupo!=2006:
                f.seek(36*n+12*t,1)
                continue
            assert not n%4 and t==n//2
            vertices=[p[:3] for p in struct.iter_unpack('<3f24x',f.read(36*n))]
            anillos=[]
            for a,b,c,d in zip(*[iter(vertices)]*4):
                if c not in puntos or d not in puntos:continue
                assert a[:2]==d[:2] and b[:2]==c[:2] and a[2]==b[2]
                anillos.append((a,b))
            esperadas={frozenset((p[:2],q[:2])) for p,q in zip(puntos,puntos[1:]+puntos[:1])}
            assert len(anillos)==9 and esperadas=={frozenset((a[:2],b[:2])) for a,b in anillos}
            return anillos
    raise AssertionError('No se encuentra el cierre visual')

def terreno():
    g=(datos/'Suelo2025.spl').read_bytes()
    b=(datos/'Borde.spl').read_bytes()
    assert struct.unpack_from('<4sI',g)==(b'LDR1',611)
    firma,n,nv,nt=struct.unpack_from('<4sIII',b)
    assert firma==b'BOR1'
    omitidas=set(struct.iter_unpack('<2I',b[16:16+8*n]))
    limite=16+8*n+12*nv
    vertices=list(struct.iter_unpack('<3f',b[16+8*n:limite]))
    actual=leer(pie/'Pie0583.json')
    assert set(map(tuple,actual['celdas']))<=omitidas
    cambios=0
    for x,y,z in actual['vertices']:
        i,j=round((152.5-y)*2),round((x+152.5)*2)
        assert (x,y,struct.unpack('<f',struct.pack('<f',z))[0]) in vertices
        if abs(struct.unpack_from('<f',g,8+4*(611*i+j))[0]-z)>1.e-5:cambios+=1
    assert cambios==13
    for i,j,k,m in struct.iter_unpack('<4I',b[limite:]):
        p,q,r=vertices[i],vertices[j],vertices[k]
        if -6<=p[0]<=6 and 60<=p[1]<=75:yield p,q,r
    def vertice(i,j):
        return (.5*j-152.5,152.5-.5*i,struct.unpack_from('<f',g,8+4*(611*i+j))[0])
    for i in range(155,186):
        for j in range(293,317):
            if (i,j) in omitidas:continue
            u,v,w,t=(vertice(i+y,j+x) for y,x in ((0,0),(1,0),(0,1),(1,1)))
            yield u,v,w
            yield v,t,w

def area(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def apoyo(a,b,caras):
    encuentros=[]
    cubierto=[]
    for p,q,r in caras:
        d=area(p,q,r)
        if d<=1.e-10:continue
        primero,ultimo=0.,1.
        for u,v in ((p,q),(q,r),(r,p)):
            i,j=area(u,v,a),area(u,v,b)
            if i<0 and j<0:break
            if i<0:primero=max(primero,i/(i-j))
            if j<0:ultimo=min(ultimo,i/(i-j))
        else:
            if primero>ultimo:continue
            cubierto.append((primero,ultimo))
            for t in (primero,ultimo):
                x,y=[a[k]+(b[k]-a[k])*t for k in (0,1)]
                z=(area(q,r,(x,y))*p[2]+area(r,p,(x,y))*q[2]+area(p,q,(x,y))*r[2])/d
                encuentros.append((z,x,y))
    fin=0.
    for i,j in sorted(cubierto):
        assert i<=fin+1.e-7
        fin=max(fin,j)
    assert math.isclose(fin,1.)
    return min(encuentros)

def comprobar():
    perimetro=trazado(base())
    caras=list(terreno())
    anterior=leer(raiz/'Arte/Geometria/apoyos_2025.json')['583']
    final=leer(pie/'Apoyo0583.json')['583']
    assert all(abs(a[2]-final)<.00001 for a,b in perimetro)
    z,x,y=min(apoyo(a,b,caras) for a,b in perimetro)
    referencia=leer(pie/'Control.json')['apoyos']['583']
    assert math.dist((x,y),referencia['xy'])<.00001
    assert abs(z-referencia['minimo_nuevo_m'])<.00001 and final<z<anterior
    print(f'66 OK  Pie de 0583 · 9 tramos completos y 13 cotas interiores. Mínimo local {z:.5f} m. '
          f'La falda alcanza {final:.2f} m y queda enterrada al menos {z-final:.4f} m en el ensayo.')

if __name__=='__main__':comprobar()
