"""Volúmenes de prueba y bolsillo de reanudación, no mobiliario de producción."""
from retal import *
from shapely.ops import nearest_points,unary_union
from shapely.geometry import box
from shapely.geometry.polygon import orient
def puntos4(f,g):
    return [[f['sur_izq'],f['e']],[f['norte_der'],f['e']],[g['norte_der'],g['e']],[g['sur_izq'],g['e']]]
def volumenes():
    l=D['levante'];perfil=l['frentes']+[dict(l['frentes'][-1],e=l['e_reserva'])]
    salida=[]
    poligonos=[]
    for f,g in zip(perfil,perfil[1:]):
        pc=Polygon(q(xy(puntos4(f,g))))
        assert abs(pc.area-pc.convex_hull.area)<1.e-8
        pc=orient(pc,1)
        poligonos.append(pc)
        salida.append(dict(puntos=np.array(pc.exterior.coords)[:-1].tolist(),alto=q(f['z_alto']-108.64),Zsuperior=f['z_alto'],Zinferior=108.64))
    esperado=Polygon(xy(np.array(H.exterior.coords)))
    assert esperado.symmetric_difference(unary_union(poligonos)).area<1.e-7
    assert abs(sum(p.area for p in poligonos)-esperado.area)<1.e-8
    return salida
def bolsa():
    templo=G[394].union(G[396])
    c=np.array(H.exterior.coords)
    pie=np.array(nearest_points(G[394],Point(c[10]))[0].coords)[0]
    o=np.array(nearest_points(G[396],Point(c[6]))[0].coords)[0]
    retranqueo=np.vstack([o,c[6:11],pie,np.array(G[394].exterior.coords)[-2:]])
    rec=Polygon(retranqueo)
    assert rec.is_valid and rec.area>0
    assert rec.intersection(H).area<1.e-7 and rec.intersection(templo).area<1.e-7
    m=[]
    for r in [.205,.210,.225,.250,.265,.270,.2745,.275,.28,.30,.33,.36,.40]:
        muros=templo.buffer(r,quad_segs=96).union(H.buffer(r,quad_segs=96))
        sub=rec.difference(muros)
        componentes=list(muros.interiors)if muros.geom_type=='Polygon'else []
        detras=sum(Polygon(g).intersection(rec).area for g in componentes)
        m.append(dict(radio=r,libre=q(sub.area),aislada=q(detras),comunicada=q(sub.area-detras)))
    huella=Polygon(xy(c));pieza=Polygon(xy(retranqueo))
    # Unir las dos superficies con el mismo redondeo garantiza el lado común.
    area=Polygon(q(xy(c))).union(Polygon(q(xy(retranqueo))))
    assert area.geom_type=='Polygon'and not len(area.interiors)
    return dict(solo_lectura='Validar al reanudar un laboratorio anterior con cápsula de 0,275 m en el conjunto candidato. Incluir además invadido y wall con el radio real. No dibujar esta envolvente como fábrica.',
        frente_xy=q(np.array(huella.exterior.coords)[:-1]),
        bolsa_xy=q(np.array(pieza.exterior.coords)[:-1]),
        reserva_xy=q(np.array(area.exterior.coords)[:-1]),
        area_frente=q(huella.area),area_bolsa=q(pieza.area),area_reserva=q(area.area),
        abertura_posterior=q(np.linalg.norm(c[6]-o)),abertura_043_escalon_4=q(np.linalg.norm(c[10]-pie)),
        limites=q(area.bounds),radios=m)
def apoyo(z,g0,g):
    v=volumenes();V=[]
    for i,p in enumerate(v):
        poly=Polygon(p['puntos'])
        L=poly.exterior.length
        rim=np.array([poly.exterior.interpolate(k).coords[0] for k in np.arange(0.,L,.005)])
        x0,y0,x1,y1=poly.bounds
        m=np.array(np.meshgrid(np.arange(x0,x1,.02),np.arange(y0,y1,.02))).reshape((2,-1)).T
        tierra=np.vstack([rim,m[contains_xy(poly,m[:,0],m[:,1])]])
        actual=interp(g0,tierra);ensayo=interp(g,tierra)
        V.append(dict(n=i+1,muestras=len(tierra),antes=q([actual.min(),actual.max()]),despues=q([ensayo.min(),ensayo.max()]),
           penetracion_min=q(ensayo.min()-p['Zinferior']),visible_min=q(p['Zsuperior']-ensayo.max())))
    return V
if __name__=='__main__':
    r=bolsa();v=volumenes()
    print('bolsa',r['area_bolsa'],r['area_reserva'],r['abertura_043_escalon_4'],r['radios'][7])
    z=Zona(sys.argv[1]);g0=rejilla();g=vertices(g0,z,fit(z)[0])[0];print(apoyo(z,g0,g))
    if '--guardar'in sys.argv:
        guardar('Prismas_estudio.json',v);guardar('Reserva_estudio.json',r)
