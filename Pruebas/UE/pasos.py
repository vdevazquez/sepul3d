"""Contraste de la banda de Barbacana y los itinerarios en coordenadas del paquete.
Pruebas de malla y planta, sin simular Chaos, otras personas ni los tiempos del motor.
"""
from pathlib import Path
from collections import Counter
import json
import math
import struct
import sys
sys.dont_write_bytecode=True
from implantacion import root, datos, leer, segmento, huellas, coordenadas, control, vuelo

def aristas(indices):
    return [tuple(sorted((a,b))) for a,b in zip(indices,indices[1:]+indices[:1])]

def analizar_borde():
    g=(datos/'Suelo2025.spl').read_bytes()
    b=(datos/'Borde.spl').read_bytes()
    sig,n,nv,nt=struct.unpack_from('<4sIII',b)
    assert sig==b'BOR1' and len(b)==16+8*n+12*nv+16*nt
    celdas=set(struct.iter_unpack('<II',b[16:16+8*n]))
    v=list(struct.iter_unpack('<3f',b[16+8*n:16+8*n+12*nv]))
    tri=list(struct.iter_unpack('<4I',b[16+8*n+12*nv:]))
    assert len(celdas)==n and len(v)==nv and len(tri)==nt
    def vertice_original(i,j):
        return (.5*j-152.5,152.5-.5*i,struct.unpack_from('<f',g,8+4*(611*i+j))[0])
    previstas=Counter()
    for i,j in celdas:
        previstas.update(aristas([vertice_original(i+r,j+c) for r,c in [(0,0),(0,1),(1,1),(1,0)]]))
    exteriores={a for a,n in previstas.items() if n==1}
    reales=Counter()
    area=0
    partes=Counter()
    for i,j,k,m in tri:
        p,q,r=v[i],v[j],v[k]
        partes[m]+=1
        reales.update(aristas([p,q,r]))
        area+=((q[0]-p[0])*(r[1]-p[1])-(r[0]-p[0])*(q[1]-p[1]))/2
    assert {a for a,n in reales.items() if n==1}==exteriores
    assert set(reales.values())=={1,2}
    assert math.isclose(area,len(celdas)*.25,abs_tol=1e-5)
    assert len({tuple(sorted(t[:3])) for t in tri})==len(tri)
    # Varias bandas de Ortigales y el frente par se unen por una esquina.
    # También hay celdas intercaladas que permanecen en el terreno original.
    # Medir V − E + F en la máscara discreta y en la malla a resolución real.
    soporte={p for arista in previstas for p in arista}
    euler=len(soporte)-len(previstas)+len(celdas)
    assert len(v)-len(reales)+len(tri)==euler==-38
    assert len(exteriores)==2654 and len(set(v))==len(v)
    assert n==10673 and nv==12489 and nt==22400 and partes=={0:21668,1:690,2:42}
    contorno=[(a[:2],b[:2]) for a,b in exteriores]
    return dict(celdas=n,caras=nt,vertices=nv,euler=euler,aristas_coincidentes=len(exteriores),
                area_horizontal_m2=area,caras_relieve_total=744200-2*n+nt),contorno

def comprobar_galibo():
    # Cruce analítico entre las caras horizontales del dintel en SPL1 y las
    # caras de suelo LDR1. La diferencia de altura en cada región recortada
    # es afín y alcanza sus extremos en el perímetro. No se muestrea un eje.
    g=(datos/'Suelo2025.spl').read_bytes()
    m=(datos/'Maqueta.spl').read_bytes()
    assert struct.unpack_from('<4sI',g)==(b'LDR1',611)
    sig,n,version=struct.unpack_from('<4sII',m)
    assert sig==b'SPL1' and version==0
    offset=12
    techos=[]
    for _ in range(n):
        k,nv,nt=struct.unpack_from('<iII',m,offset)
        offset+=12
        if k==-2:
            vv=list(struct.iter_unpack('<fff',m[offset:offset+12*nv]))
            tt=list(struct.iter_unpack('<III',m[offset+12*nv:offset+12*(nv+nt)]))
            def area(p,q,r):
                return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            zmin=min(z for x,y,z in vv)
            zmax=max(z for x,y,z in vv)
            for i,j,h in tt:
                p,q,r=vv[i],vv[j],vv[h]
                if p[2]!=q[2] or p[2]!=r[2]: continue
                # La pieza norte es cóncava. Un abanico desde una esquina
                # inadecuada invierte un triángulo en cada tapa.
                assert area(p,q,r)*(1 if p[2]==zmax else -1)>0
                if zmin<p[2]<zmax: techos.append((r,q,p))
        offset+=12*(nv+nt)
    assert offset==len(m) and len(techos)==2
    assert len({p[2] for t in techos for p in t})==1
    def vertice(i,j):
        return (.5*j-152.5,152.5-.5*i,struct.unpack_from('<f',g,8+4*(611*i+j))[0])
    def recortar(v,p,q):
        salida=[]
        for a,b in zip(v,v[1:]+v[:1]):
            u,vb=area(p,q,a),area(p,q,b)
            if u>=0: salida.append(a)
            if u*vb<0:
                t=u/(u-vb)
                salida.append(tuple(x+(y-x)*t for x,y in zip(a,b)))
        return salida
    def indice(t,f):
        ar=[f(p) for p in t]
        return range(math.floor(min(ar)),math.ceil(max(ar)))
    superficie=0
    celdas=set()
    caras=set()
    cruces=[]
    for t in techos:
        for i in indice(t,lambda p:(152.5-p[1])*2):
            for j in indice(t,lambda p:(p[0]+152.5)*2):
                no,so,ne,se=(vertice(i+f,j+c) for f,c in [(0,0),(1,0),(0,1),(1,1)])
                for l,v in enumerate(([no,so,ne],[so,se,ne])):
                    for p,q in zip(t,t[1:]+t[:1]):
                        v=recortar(v,p,q)
                    a=sum(area(v[0],b,c) for b,c in zip(v[1:],v[2:]))/2
                    if a<1e-12: continue
                    superficie+=a
                    celdas.add((i,j))
                    caras.add((i,j,l))
                    cruces.extend((t[0][2]-p[2],p) for p in v)
    assert math.isclose(sum(area(*t)/2 for t in techos),superficie,abs_tol=1e-8)
    b=(datos/'Borde.spl').read_bytes()
    n=struct.unpack_from('<I',b,4)[0]
    assert not celdas.intersection(struct.iter_unpack('<II',b[16:16+8*n]))
    minimo,p=min(cruces)
    maximo=max(cruces)[0]
    assert minimo>1.88
    return dict(metodo='Intersección en planta de las caras del dintel SPL1 con cada triángulo de la rasante LDR1 bajo él. Extremos de la distancia vertical entre planos en los vértices de cada intersección. Dintel y terreno interpolados, sin comprobación sobre el terreno.',
                superficie_m2=round(superficie,5),celdas=len(celdas),caras_suelo=len(caras),caras_dintel=len(techos),
                cota_dintel_local_m=round(techos[0][0][2],4),minimo_m=round(minimo,4),maximo_m=round(maximo,4),
                punto_minimo_ENU_local_m=[round(c,4) for c in p],margen_capsula_Elvira_170_m=round(minimo-1.70,4),
                margen_barrido_mula_188_m=round(minimo-1.88,4))

def preparar_obstaculos():
    # Huellas más cercanas por celdas espaciales, respetando los patios interiores.
    indice={}
    def incluir(id,p,q):
        for i in range(math.floor((min(p[0],q[0])-6)/8),math.floor((max(p[0],q[0])+6)/8)+1):
            for j in range(math.floor((min(p[1],q[1])-6)/8),math.floor((max(p[1],q[1])+6)/8)+1):
                indice.setdefault((i,j),[]).append((id,p,q))
    for k,rings in huellas:
        for ring in rings:
            for a,b in zip(ring,ring[1:]+ring[:1]): incluir(k,a,b)
    troncos=[]
    for i,o in enumerate(vuelo):
        if o['conflicto']:continue
        if o['tipo']=='vehiculo':
            a=math.radians(o['azimut'])
            l,w=o['largo']*.5,o['ancho']*.5
            v=[[o['x']+math.sin(a)*s+math.cos(a)*t,o['y']+math.cos(a)*s-math.sin(a)*t]
               for s,t in [(l,w),(l,-w),(-l,-w),(-l,w)]]
            for p,q in zip(v,v[1:]+v[:1]): incluir(20000+i,p,q)
        else: troncos.append((20000+i,[o['x'],o['y']],.195))
    def distancia(p):
        cell=math.floor(p[0]/8),math.floor(p[1]/8)
        return min([(segmento(p,a,b),id) for id,a,b in indice.get(cell,[])]+
                   [(math.dist(p,c)-r,id) for id,c,r in troncos])
    return distancia

def eje(*segmentos):
    puntos=list(segmentos[0])
    for s in segmentos[1:]:
        assert math.dist(s[0],puntos[-1])<.0001
        puntos.extend(s[1:])
    return puntos
def interpolar(p,d):
    for a,b in zip(p,p[1:]):
        largo=math.dist(a,b)
        if d<=largo:
            return [x+(y-x)*d/largo for x,y in zip(a,b)]
        d-=largo
    return p[-1][:]
def recorrer(p,radio,desde=0,hasta=None):
    if hasta is None: hasta=sum(math.dist(a,b) for a,b in zip(p,p[1:]))
    mejor=(1e9,None,None,None)
    bordes=[]
    n=math.ceil((hasta-desde)/.05)
    for i in range(n+1):
        m=desde+(hasta-desde)*i/n
        q=interpolar(p,m)
        dist,id=distancia(q)
        mejor=min(mejor,(dist,id,m,q))
        if 9<=q[0]<=26 and 24<=q[1]<=48:
            bordes.append(min(segmento(q,a,b) for a,b in perimetro))
    d,id,m,q=mejor
    return dict(estaciones=n+1,radio_m=radio,tramo_m=round(hasta-desde,4),minimo_centro_m=round(d,4),
                holgura_m=round(d-radio,4),referencia=id,estacion_m=round(m,4),
                p_local_m=[round(c,4) for c in q],distancia_banda_m=round(min(bordes),4) if bordes else None)

borde,perimetro=analizar_borde()
distancia=preparar_obstaculos()
r=dict(leer(datos/'EjesOSM.json'))
ejes=[r[k] for k in ('292739224','32451203','32451172')]
original=r['31729919'][:6]
paso=leer(datos/'PasoAzogue.json')
assert paso['eje']=='31729919' and paso['indice']==2 and original[2]==paso['punto_osm']
camino_osm=eje(*ejes,original)
camino=eje(*ejes,original[:2]+paso['umbrales']+original[3:])
subida=r['292662915'][::-1]
radio,animal=control['radioElvira'],control['radioMula']
def correccion_pie(m):
    x,y=interpolar(subida,m)
    lateral=.20*max(0,min(1,(6-m)/3))
    return [x-.4004*lateral,y-.9163*lateral]
guia_pie=[correccion_pie(m) for m in (0,3,6)]+subida[1:]
pruebas={
    'trigo_museo':recorrer(camino,radio),
    'trigo_museo_OSM_integro':recorrer(camino_osm,radio),
    'umbral_ensayo':recorrer(paso['umbrales'],radio),
    'ida_mula_al_corral':recorrer(camino,animal,20.5,158.),
    'ronda_lope':recorrer(camino,.257,161.,184.9+paso['diferencia_m']),
    'entrada_mula':recorrer(camino,animal,0,20.5),
    'salida_patio':recorrer([interpolar(camino,20.5),[31,-36.8]],animal),
    'subida_OSM_integra':recorrer(subida,radio),
    'subida_control_anterior':recorrer([[20.94,2.156]]+subida[1:],radio),
    'subida_objetivos_marcha':recorrer(guia_pie,radio),
    'subida_desde_apoyo':recorrer([[21.21,1.8867]]+subida[1:],radio)
}
assert pruebas['subida_OSM_integra']['holgura_m']<0
assert pruebas['subida_control_anterior']['holgura_m']<0
assert pruebas['trigo_museo_OSM_integro']['holgura_m']<0
assert all(v['holgura_m']>0 for k,v in pruebas.items() if k not in (
    'subida_OSM_integra','subida_control_anterior','trigo_museo_OSM_integro'))
assert pruebas['subida_desde_apoyo']['tramo_m']>=pruebas['subida_OSM_integra']['tramo_m']
assert pruebas['trigo_museo']['distancia_banda_m']>1.10
for id,f in pruebas.items():
    print(f"{id} · {f['estaciones']} estaciones, holgura de planta {f['holgura_m']:+.3f} m en {f['referencia']}.")
print('BOR1 ·',borde)
galibo=comprobar_galibo()
print('Gálibo vertical SPL1–LDR1 ·',galibo)
salida=dict(metodo='Ensayo por el eje en planta cada 5 cm o menos. Incluye huellas, pies provisionales del Azogue, mueble experimental, coches y troncos. Excluye personas, desniveles, tiempo de respuesta y obstáculos móviles. Mínimos muestreados, sin certificación de paso. 10000+ son muebles y 20000+ corresponden al vuelo PNOA.',borde=borde,galibo=galibo,rutas=pruebas)
destino=Path(__file__).with_name('pasos.json')
if '--comprobar' in sys.argv:
    assert leer(destino)==salida
else: destino.write_text(json.dumps(salida,ensure_ascii=False,indent=2),encoding='utf-8')

# Lista textual de los mismos puntos para ensayar el seguidor C++ sin Unreal.
guia=Path(__file__).with_name('guia.txt')
texto=''
for linea in [camino,subida,paso['umbrales']+[coordenadas['ines']]]:
    texto+=str(len(linea))+'\n'+''.join(f'{x:.4f} {y:.4f}\n' for x,y in linea)
if '--comprobar' in sys.argv:
    assert guia.read_text(encoding='ascii')==texto
else: guia.write_text(texto,encoding='ascii')
