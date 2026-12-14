"""Contraste del apoyo 0591 y de la cobertura de VIS1 a nivel de la puerta de ensayo.

La superficie A01 está a 10 mm de la rasante. La textura de adoquines
contiene el despiece y sus juntas. El control usa las coordenadas float32 del cliente.
"""
from collections import Counter
from pathlib import Path
import hashlib
import math
import struct
import sys
sys.dont_write_bytecode = True
from losas import leer, extraer, medir
from capas import triangulos

raiz=Path(__file__).resolve().parents[2]
datos=raiz/'Content'/'Datos'
paso=raiz/'Arte'/'Precision'/'Paso591'
geo=raiz/'Arte'/'Geometria'


def lados(p):
    return zip(p,p[1:]+p[:1])


def cruce(poligono,triangulo):
    """Área de la intersección con un triángulo de orientación positiva."""
    for a,b in lados(triangulo):
        puntos=[]
        def orientacion(v):
            return (b[0]-a[0])*(v[1]-a[1])-(b[1]-a[1])*(v[0]-a[0])
        for p,q in lados(poligono):
            s,t=orientacion(p),orientacion(q)
            if s>=0:puntos.append(p)
            if s*t<0:
                puntos.append(tuple(x+(y-x)*s/(s-t) for x,y in zip(p,q)))
        if len(puntos)<3:return 0.
        poligono=puntos
    return medir(poligono)


def cubrir(serie,poligono):
    mascara=list(triangulos(poligono))
    return math.fsum(cruce(cara,t) for cara in serie for t in mascara)


def recorte(fisico):
    # El archivo BOR1 renumera los vértices comunes de todos los parches.
    # Comprobar la aparición exacta de las caras del estudio y su orientación.
    with (datos/'Borde.spl').open('rb') as f:
        sig,n,nv,nt=struct.unpack('<4s3I',f.read(16))
        assert sig==b'BOR1'
        omitidas=set(struct.iter_unpack('<2I',f.read(n*8)))
        puntos=list(struct.iter_unpack('<3f',f.read(nv*12)))
        caras=Counter((puntos[x],puntos[y],puntos[z],m) for x,y,z,m in struct.iter_unpack('<4I',f.read(nt*16)))
        assert f.read(1)==b''
    estudio=leer(paso/'Pie0591.json')
    assert len(estudio['celdas'])==20 and all(tuple(c) in omitidas for c in estudio['celdas'])
    xyz=[struct.unpack('<3f',struct.pack('<3f',*p)) for p in estudio['vertices']]
    assert len(xyz)==33
    suelo=[]
    for i,j,k,m in estudio['triangulos']:
        a,b,c=xyz[i],xyz[j],xyz[k]
        assert caras[a,b,c,m]==1
        suelo.append([p[:2] for p in (a,b,c)])
    assert len(suelo)==40 and math.fsum(medir(p) for p in suelo)==5.
    assert cubrir(suelo,fisico)<1.e-9
    d=leer(paso/'Contraste.json')
    assert hashlib.sha256((paso/'Pie0591.json').read_bytes()).hexdigest()==d['fuentes']['Arte/Precision/Paso591/Pie0591.json']
    g=(datos/'Suelo2025.spl').read_bytes()
    cambios=[]
    for x,y,z in xyz:
        fila=305-int(2*y)
        columna=305+int(2*x)
        assert (columna-305)*.5==x and (305-fila)*.5==y
        antes=struct.unpack_from('<f',g,8+4*(611*fila+columna))[0]
        if antes!=z:
            assert all((fila+i,columna+j) in omitidas for i in (-1,0) for j in (-1,0))
            cambios.append(z-antes)
    assert len(cambios)==9
    assert abs(min(cambios)-d['nudos']['minimo'])<1.e-5 and abs(max(cambios)-d['nudos']['maximo'])<1.e-5
    return cambios


def comprobar():
    a,b=leer(geo/'azogue_pies.json')
    fisico=[a[3],a[0],b[3],b[4]]
    izquierda,derecha=leer(geo/'azogue_pies_visuales.json')
    hueco=izquierda[1:4]+[derecha[4],derecha[5],derecha[0]]
    cambios=recorte(fisico)
    ficha,secciones=extraer(datos,'A01','adoquin_azogue')
    sector=next(p for p in leer(datos/'firmes.json') if p['id']=='A01')
    assert sector==leer(paso/'A01.json')
    anterior=leer(paso/'Referencia_A01.json')
    assert ficha['uv']['material']=='M_Adoquin_Azogue'
    mortero=[[vertices[u][:2] for u in t] for vertices,indices in secciones for t in indices]
    area_m=math.fsum(medir(p) for p in mortero)
    assert len(mortero)>0 and abs(area_m-ficha['sector_m2'])<.0002
    previo=medir(hueco)-cubrir(triangulos(anterior['puntos']),hueco)
    assert abs(previo-6.897626)<1.e-5
    nuevo=medir(hueco)-cubrir(mortero,hueco)
    solape=sum(cubrir(mortero,p) for p in (izquierda,derecha))
    assert abs(cubrir(mortero,fisico)-medir(fisico))<2.e-6
    # La aritmética del cliente cuantifica la franja de borde por debajo de 1 cm².
    assert abs(nuevo)<1.e-4 and solape<1.e-4
    print(f"85 OK  A01 · {area_m:.5f} m² de paño con juntas en su textura. "
          f"En la luz visual de {medir(hueco):.5f} m² faltaban {previo:.5f} m². "
          f"Residuo absoluto tras VIS1 {abs(nuevo)*10000:.3f} cm² y solape en los apoyos {solape*10000:.3f} cm². "
          f"Pie 0591, 40 caras, nueve nodos interiores entre {min(cambios):.5f} y {max(cambios):.5f} m. Sin cambio en el corredor de colisión.")


if __name__=='__main__':comprobar()
