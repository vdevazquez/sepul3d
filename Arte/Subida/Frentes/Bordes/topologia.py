"""Verifica el recinto aislado, el suelo bajo los muros y los desfases si la colisión del patio se conservara íntegra."""
from contraste import *
from shapely.ops import unary_union
from shapely.geometry import Point
from shapely import contains_xy
from shapely.validation import explain_validity
def particion(poly):
    g=poly.geoms if hasattr(poly,'geoms')else[poly]
    return [Polygon(r)for q in g for r in q.interiors]
def revisar(f):
    d=f['direcciones'];p=f['posiciones'];h=f['alto'];b=f['base']
    candidatos=[];bases=[]
    for i,tag in enumerate(f['tramos']):
        m=np.linspace(0,1,1+int(np.ceil(np.linalg.norm(np.array(p[i+1])-p[i])/.012)))
        def interp(A):
            a,c=A[i:i+2]
            return np.atleast_1d(a)[None,:]*(1-m[:,None])+np.atleast_1d(c)[None,:]*m[:,None]
        for x in [-1,0,1]:
            xy=interp(p)+interp(d)*(x*f['ancho']/2)
            candidatos.append(xy);bases.append(np.column_stack([interp(h),interp(b)]))
    q=np.vstack(candidatos);z=M.suelo(q);a=np.vstack(bases)
    return dict(n_recorrido=len(q),min_visto_m=round(float((a[:,0]-z).min()),5),
            apoyo_inferior_min_m=round(float((z-a[:,1]).min()),5),muestras_en_vacio=int((z<a[:,1]).sum()),muestras_con_remate_bajo_cota=int((z>a[:,0]).sum()))
def evaluar(v):
    cp=leer('Contraste.json');d=leer('Formas.json');r=leer('Marcha.json')['radio_m'];series={}
    for nombre,partes in [('Cierre',[506,507]),('Patio',[514,515])]:
        mov=leer('prismas_'+nombre.lower()+'.json');cand=[Polygon(u['puntos'])for u in mov]
        for p in cand:assert p.is_valid and p.area>0 and abs(p.area-p.convex_hull.area)<1.e-6
        existing=unary_union([Polygon(M.huella(i))for i in partes])
        nuevo=unary_union(cand)
        union=unary_union([existing,nuevo] if nombre=='Cierre'else[Polygon(M.huella(512)),nuevo])
        data=dict(n=len(mov),convexos=True,solape_m2=round(sum(p.area for p in cand)-nuevo.area,6),contacto=revisar(d[nombre]),ancho_franja_m=d[nombre]['ancho'],
              distancia_eje_m=round(nuevo.distance(LineString(M.eje)),4),distancia_entre_piezas_m=round(nuevo.distance(existing),5),islas={})
        for radio in [0,r]:
            huecos=particion(union.buffer(radio,quad_segs=12))
            ids=[]
            for p in cp['PV37']['puntos']:
                q=Point(p['xyz'][:2])
                ids.append([p['id'],'interior'if any(w.contains(q)for w in huecos)else'pared'if union.buffer(radio).contains(q)else'exterior'])
            data['islas'][str(radio)]=dict(superficie_restante_m2=[round(w.area,5)for w in huecos if w.area>.005],puntos_en_estudio=ids if nombre=='Cierre'else[])
        if nombre=='Patio':
            p=Polygon(M.huella(515))
            cota=v[:,3]==2
            exterior=existing.difference(union)
            for w in particion(union):exterior=exterior.difference(w)
            data.update(placa_visible_con_colision_m2=round(exterior.area,4),
            ecos_clase_2_en_placa=int(np.sum(cota&contains_xy(exterior,*v[:,:2].T))),area_515_bajo_tapia_m2=round(p.intersection(nuevo).area,4))
        series[nombre]=data
    return series
if __name__=='__main__':
    d=evaluar(np.load(sys.argv[1]));print(d)
    if '--guardar' in sys.argv:guardar('Topologia.json',d)
