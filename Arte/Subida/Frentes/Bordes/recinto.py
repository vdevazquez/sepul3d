"""Efecto lateral sobre las partidas en curso, sin modificar la cartografía ni las partidas."""
from contraste import *
from shapely.ops import unary_union
from shapely.geometry import Point
from topologia import particion
def coordenadas(p):
    return [local(c) for c in p.exterior.coords[:-1]] if isinstance(p,Polygon) else [local(c)for c in p.coords]
def piezas(p):
    q=getattr(p,'geoms',[p])
    return [coordenadas(k)for k in q if k.area>.00001]
def situacion():
    fotos=leer('Contraste.json')['PV37']
    m=leer('prismas_cierre.json')
    b=unary_union([Polygon(M.huella(i)) for i in [506,507]])
    a=unary_union([Polygon(row['puntos'])for row in m])
    assert a.is_valid and b.is_valid and len(particion(a))==0
    fr=[p['puntos'][0] for p in m]+[m[-1]['puntos'][1]]
    fondo=[p['puntos'][3] for p in m]+[m[-1]['puntos'][2]]
    assert all(v['puntos'][1]==w['puntos'][0] and v['puntos'][2]==w['puntos'][3]for v,w in zip(m,m[1:]))
    u=a.union(b)
    assert len(particion(u))==1
    r=particion(u)[0]
    v=Polygon(u.exterior).difference(b)
    via=LineString(M.eje)
    tabla=[]
    for radio in [0,.275,.57]:
        previo=b.buffer(radio,quad_segs=18)
        limite=u.buffer(radio,quad_segs=18)
        interior=particion(limite)
        # La envolvente incluye las partes de edificio previamente vedadas, que se restan al calcular el área nueva.
        nuevo=Polygon(limite.exterior).difference(previo)
        piezas_muro=limite.difference(previo)
        q=min((Point(p['xyz'][:2]).distance(via)for p in fotos['puntos']))
        tabla.append(dict(radio=radio,ancho_libre_al_eje_m=round(via.distance(limite),4),area_nueva_m2=round(nuevo.area,5),area_muro_m2=round(piezas_muro.area,5),islas_m2=[round(w.area,5)for w in interior if w.area>.002],
                     perimetro_bloqueado=coordenadas(Polygon(limite.exterior)),zona_nueva=piezas(nuevo)))
    return dict(uso='Estudio Cierre. Anillos implícitamente cerrados, salvo frente_exterior y cara_interior. Las huellas 0506 y 0507 se conservan. Se presentan las áreas y envolventes barridas por la cápsula sobre las plantas, sin considerar otros obstáculos.',EPSG=25830,origen_local_m=[437250,4572050,900],
         fuente='Dirección General del Catastro 40227, edición 21/08/2026. Producto derivado sin carácter oficial. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © colaboradores de OpenStreetMap ODbL.',
         prismas_sha256=hashlib.sha256((B/'prismas_cierre.json').read_bytes()).hexdigest(),
         frente_exterior=local(fr),cara_interior=local(fondo),cierre_bruto=coordenadas(a),bolsa_segregada=coordenadas(r),bolsa_m2=round(r.area,5),
         muro_m2=round(a.area,5),fuera_de_huellas_m2=round(v.area,5),limites_xy=local(v.bounds),longitud_cara_publica_m=round(LineString(fr).length,5),barrido=tabla)
if __name__=='__main__':
    d=situacion();print(d['bolsa_m2'],d['muro_m2'],d['fuera_de_huellas_m2'],d['limites_xy'])
    print([(a['radio'],a['area_nueva_m2'],a['area_muro_m2'],a['islas_m2'])for a in d['barrido']])
    if '--guardar' in sys.argv:guardar('Recinto.json',d)
