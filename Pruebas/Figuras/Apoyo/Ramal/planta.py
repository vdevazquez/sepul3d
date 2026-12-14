"""Proyección vectorial de los triángulos de la mula en dos instantes."""
import json, sys, html
from pathlib import Path
import numpy as np
from shapely import Polygon, Point, union_all, polygons, get_parts

D=Path(__file__).resolve().parent
def leer(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))
jambas=union_all([Polygon(x) for x in leer(D.parents[3]/'Arte/Geometria/azogue_pies.json')])
def medir(d):
    piezas=[]
    for p in d['partes']:
        xy=np.asarray(p['xy']).reshape((-1,2))
        tri=xy[np.asarray(p['caras']).reshape((-1,3))]
        caras=polygons(tri)
        piezas.append((p['nombre'],union_all(caras)))
    saco=next(v for k,v in piezas if k=='Saco 2')
    animal=union_all([v for k,v in piezas if k!='Saco 2'])
    todo=animal.union(saco)
    detalle=d['detalle']['detalle']
    x=Point(detalle['origen'])
    y=Point(detalle['jamba'])
    distancia=saco.distance(jambas)
    if d['minimo']>0:
        assert abs(distancia-d['minimo'])<1e-6
    else:
        assert x.within(jambas) and distancia<1e-6
    assert abs(x.distance(y)-abs(d['minimo']))<1e-6
    assert x.distance(saco)<1e-6 and y.distance(jambas.boundary)<1e-6
    return {
        'cuadro':d['detalle']['i'],'visible':d['visible'],'pk':d['detalle']['pkMula'],
        'punto':list(d['detalle']['q']),'distanciaSaco_m':d['minimo'],
        'proyeccionSaco_m2':saco.area,'solapeSaco_m2':saco.intersection(jambas).area,
        'solapeAnimal_m2':todo.intersection(jambas).area,'solapeSinSaco_m2':animal.intersection(jambas).area,
        'distanciaPoligonos_m':distancia,'extremo':list(x.coords[0]),'jamba':list(y.coords[0]),
    },piezas

def numero(x,d=2):return f'{x:.{d}f}'.replace('.',',')
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1740" height="1090" viewBox="0 0 1740 1090">']
verde='#156b60'; tinta='#143436'; sepia='#94562e'; rojo='#a3402f'; marfil='#f7f4e9'
def rect(x,y,w,h,c,borde='none',radio=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radio}" fill="{c}" stroke="{borde}"/>')
def texto(x,y,s,t=24,c=tinta,peso=400,centrado='start',tipo='DejaVu Sans'):
    svg.append(f'<text x="{x}" y="{y}" font-family="{tipo}" font-size="{t}" font-weight="{peso}" fill="{c}" text-anchor="{centrado}">{html.escape(s)}</text>')
def trazo(ps,c=tinta,g=2,ritmo='',relleno='none'):
    sec=f' stroke-dasharray="{ritmo}"'if ritmo else ''
    linea=' '.join(f'{x:.3f},{y:.3f}'for x,y in ps)
    svg.append(f'<polyline points="{linea}" stroke="{c}" stroke-width="{g}" fill="{relleno}" stroke-linejoin="round"{sec}/>')
def aro(x,y,r,c,g=2,relleno='none',ritmo=''):
    sec=f' stroke-dasharray="{ritmo}"'if ritmo else ''
    svg.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{relleno}" stroke="{c}" stroke-width="{g}"{sec}/>')
def mapa(k,d,ficha,piezas):
    X=48+k*838;Y=273;W=806;H=530;escala=149
    c=verde if k else rojo
    def xy(x,y):return X+(x+5.88)*escala,Y+(77.625-y)*escala
    def dibujar(fig,color,borde,g=1.5):
        for p in get_parts(fig):
            if p.is_empty or p.area<.0000005:continue
            if p.geom_type!='Polygon':
                dibujar(p,color,borde,g);continue
            dirs=[]
            for anillo in [p.exterior,*p.interiors]:
                dirs.append('M'+' '.join('%.2f,%.2f'%xy(x,y) for x,y in anillo.coords)+'Z')
            svg.append(f'<path d="{" ".join(dirs)}" fill="{color}" fill-rule="evenodd" stroke="{borde}" stroke-width="{g}" stroke-linejoin="round"/>')
    rect(X,165,W,108,tinta)
    texto(X+24,201,'SEGUIMIENTO REVISADO'if k else'TRAYECTORIA ANTERIOR',20,'#dfb777',700)
    texto(X+24,244,f'Cuadro {d["detalle"]["i"]}   ·   Metro {numero(ficha["pk"])} del eje',25,'#ffffff')
    texto(X+W-21,237,('+'if k else'−')+numero(abs(ficha['distanciaSaco_m']*1000),1)+' mm',36,'#98e6cf'if k else'#ffad91',700,'end')
    rect(X,Y,W,H,'#f1efe4')
    svg.append(f'<clipPath id="ventana{k}"><rect x="{X}" y="{Y}" width="{W}" height="{H}"/></clipPath><g clip-path="url(#ventana{k})">')
    for u in range(-6,1):
        trazo([xy(u,74),xy(u,78)],'#d9dccf',1)
    for v in range(74,79):
        trazo([xy(-6,v),xy(0,v)],'#d9dccf',1)
    dibujar(jambas,'#c7c0ad','#6f705f',2)
    trazo([xy(x,y) for x,y in d['tramo']],'#77888a',3,'9 8')
    trazo([xy(t[5],t[6]) for t in d['trayectoria']],c,3)
    def orden(v):
        return {'Casco':0,'Caña y menudillo':1,'Brazuelo':2,'Muslo trasero':2,'Cola':3,
                'Lomo, cinchas, aparejo y esquila':4,'Testera y cabezada':5,'Oreja':6}.get(v[0],7)
    for nombre,p in sorted(piezas,key=orden):
        if nombre=='Saco 2':continue
        color='#b47748' if nombre.startswith('Lomo') else '#935634'
        if nombre in ('Oreja','Cola'):color='#613e2c'
        dibujar(p,color,'#6b422d',1.2)
    saco=next(p for nombre,p in piezas if nombre=='Saco 2')
    dibujar(saco,'#f2bd52','#784718',2)
    dibujar(saco.intersection(jambas),'#d23d24','#b23625',1.5)
    x,y=xy(*ficha['punto'])
    aro(x,y,d['radio']*escala,tinta,3,'none','7 5')
    aro(x,y,5,marfil,1.8,tinta)
    a=xy(*ficha['extremo']);b=xy(*ficha['jamba'])
    trazo([a,b],c,5);aro(*a,6,marfil,1.6,c);aro(*b,4,c,1.7,marfil)
    m=((a[0]+b[0])/2,(a[1]+b[1])/2)
    aro(*m,21,c,2)
    trazo([(m[0]+21,m[1]),(X+600,m[1]),(X+600,Y+342)],c,2)
    rect(X+493,Y+342,289,84,marfil,c,4)
    texto(X+510,Y+376,'Paso libre'if k else'Solape del saco',24,c,700)
    texto(X+510,Y+406,numero(ficha['distanciaSaco_m']*100,1)+' cm de margen'if k else numero(ficha['solapeSaco_m2']*10000,1)+' cm² en planta',20,c)
    svg.append('</g>')
    rect(X,Y,W,H,'none','#a6aa98')
    rect(X+12,Y+H-70,207,56,marfil,'#d7d4c8',3)
    trazo([(X+39,Y+H-42),(X+39,Y+H-31),(X+39+escala,Y+H-31),(X+39+escala,Y+H-42)],tinta,3)
    texto(X+112,Y+H-42,'1 m',19,tinta,500,'middle')
    rect(X+W-71,Y+11,58,98,marfil,'#d7d4c8',3)
    texto(X+W-42,Y+40,'N',20,tinta,700,'middle')
    trazo([(X+W-42,Y+53),(X+W-42,Y+93)],tinta,3)
    trazo([(X+W-51,Y+72),(X+W-42,Y+51),(X+W-33,Y+72)],tinta,2,'',tinta)
    texto(X+10,Y+H+40,'Margen mínimo del disco en todo el cruce',22)
    texto(X+W-10,Y+H+40,numero(1000*d['disco'],1)+' mm',24,tinta,700,'end')

rect(0,0,1740,1090,marfil)
texto(48,45,'SEPÚLVEDA   /   EL PESO DEL AGUA     ·     CONTACTO Y MOVIMIENTO',18,verde,700)
texto(48,108,'La mula y el segundo saco en el Azogue',49,tinta,400,'start','DejaVu Serif')
texto(49,144,'Ida desde el metro 154 hacia la puerta. Se compara el instante de menor holgura del saco derecho en cada maniobra.',22)
rect(1370,50,322,57,'#e5e9d8','#a6aa98',4)
texto(1531,86,'PASO PROVISIONAL',21,verde,700,'middle')
datos=[]
for k,ruta in enumerate(sys.argv[1:3]):
    d=leer(ruta)
    ficha,piezas=medir(d)
    mapa(k,d,ficha,piezas)
    datos.append(ficha)
assert len(datos)==2
for i,(estilo,leyenda) in enumerate([('#c7c0ad','Jambas'),('#b47748','Mula'),('#f2bd52','Saco S2')]):
    x=50+i*195
    rect(x,890,30,22,estilo,'#796d5b',3);texto(x+42,910,leyenda,21)
aro(655,901,15,tinta,2,'none','5 3');texto(682,910,'Radio de 57 cm',21)
trazo([(939,902),(987,902)],'#77888a',3,'9 8');texto(1000,910,'Eje de paso',21)
trazo([(1216,897),(1264,897)],rojo,3);trazo([(1216,907),(1264,907)],verde,3);texto(1278,910,'Trayectoria del centro',21)
trazo([(49,942),(1692,942)],'#bcc4b9',1.5)
texto(50,981,'Las siluetas se calculan con los triángulos de Three.js. El disco describe la colisión del motor y el saco puede sobresalir de él.',21)
texto(50,1017,'Si la cámara oculta la mula, se prolonga la postura con una copia de ensayo. Las jambas son una hipótesis de laboratorio.',21)
texto(50,1055,'ETRS89 / UTM 30N    ·    Norte arriba    ·    Cuadrícula de 1 m    ·    Simulación a 60 Hz    ·    Las dos vistas mantienen la misma escala.',19,verde,500)
svg.append('</svg>')
(D/'Planta.svg').write_text('\n'.join(svg)+'\n',encoding='utf-8')
(D/'planta.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(datos)
