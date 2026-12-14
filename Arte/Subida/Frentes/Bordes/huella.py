"""Contraste BU del elemento global y de cada parte, omitiendo los identificadores del inmueble."""
from contraste import *
from enlace_dgc import read,local as localizar,cod
from shapely.ops import unary_union
BU='a1d4017149a98479ffdacb9f02e9c7bf9a4d6c204a27d999ca654ceed41b83c6'
def poligonos(n):
    a=[]
    for p in n.iterfind('.//{*}PolygonPatch'):
        outer=localizar(p.find('.//{*}exterior//{*}posList').text)
        inner=[localizar(t.text)for t in p.iterfind('.//{*}interior//{*}posList')]
        a.append(Polygon(outer,holes=inner))
    if not a:
        for p in n.iterfind('.//{*}Polygon'):
            outer=localizar(p.find('.//{*}exterior//{*}posList').text)
            inner=[localizar(t.text)for t in p.iterfind('.//{*}interior//{*}posList')]
            a.append(Polygon(outer,holes=inner))
    assert a
    return unary_union(a)
def analiza(p):
    P=read(p,'.buildingpart.gml',BU)
    G=read(p,'.building.gml',BU)
    rela={};alt={};polys={}
    for n in P.iterfind('.//{*}BuildingPart'):
        xyz=localizar(n.find('.//{*}exterior//{*}posList').text)
        if not any(-4<x<11 and -13.9<y<7 for x,y in xyz):continue
        pol=poligonos(n);ref=cod(n)[-1].split('_')[0]
        for j in range(510,516):
            q=Polygon(M.huella(j))
            if q.hausdorff_distance(pol)>.008:continue
            rela[j]=ref
            campos=['beginLifespanVersion','horizontalGeometryReference','horizontalGeometryEstimatedAccuracy','numberOfFloorsAboveGround','numberOfFloorsBelowGround','heightBelowGround']
            alt[j]={k:n.find('.//{*}'+k).text for k in campos}
            polys[j]=pol
    assert len(rela)==6 and len(set(rela.values()))==1
    n=next(n for n in G.iterfind('.//{*}Building')if cod(n)[-1]==rela[514])
    q=poligonos(n)
    out={}
    for j in [514,515]:
        a=polys[j]
        b=unary_union([Polygon(t['puntos'])for t in leer('prismas_patio.json')])
        out[j]=dict(**alt[j],area_BU_m2=round(a.area,5),area_comun_Building_m2=round(a.intersection(q).area,5),area_en_muro_m2=round(a.intersection(b).area,5),
                  cobertura_muro_pct=round(100*a.intersection(b).area/a.area,3),tolerancia_10cm_pct=round(100*a.intersection(b.buffer(.1)).area/a.area,3))
    return dict(sha256=BU,partes=out,area_envuelta_m2=round(q.area,5),area_suma_partes=round(sum(p.area for p in polys.values()),5),
        sin_partes_m2=round(q.difference(unary_union(list(polys.values()))).area,5),
        partes_fuera_m2=round(unary_union(list(polys.values())).difference(q).area,5))
if __name__=='__main__':
    d=analiza(sys.argv[1]);print(d)
    if '--guardar' in sys.argv:guardar('Huella_BU.json',d)
