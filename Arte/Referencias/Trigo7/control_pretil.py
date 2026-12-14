"""Contraste independiente de la hipótesis de peto, sin sustituir el eje OSM."""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import json,sys
from shapely import LineString,Polygon,MultiPoint,Point
from shapely.ops import substring
sys.dont_write_bytecode=True
from medir import leer,raiz,aqui,triangulos,distancia_superficie,piso,V,cargar
import perfil_pretil as P
def comprobar(p):
    q=p[:,:2]-P.O
    s=q@P.T
    v=q@P.N
    z=p[:,2]
    elegido=(s>-.15)&(s<2.8)&(v>-.239)&(v<.32)&(z>77.94)&(z<79.18)
    k=np.flatnonzero(elegido)
    assert len(k)==11
    def ajustar(ids,rmax=.324):
        def fn(param):
            a,b,c,r,d=param
            w=v[ids]-c-s[ids]*d
            altura=a+s[ids]*b-r+np.sqrt(np.maximum(0,r**2-w**2))
            return np.r_[altura-z[ids],2*np.maximum(0,abs(w)-r)]
        ajuste=least_squares(fn,[79.071,-.31,.04,.274,0],loss='soft_l1',f_scale=.046,
                    bounds=([78.9,-.35,-.06,.213,-.04],[79.2,-.25,.182,rmax,.04]))
        return ajuste.x,ajuste.fun[:len(ids)]
    def stats(x):return np.percentile(x,[0,50,95,100],axis=0).round(5).tolist()
    base,error=ajustar(k)
    assert np.max(abs(base-np.array([P.H,P.D,P.Q,P.R,P.G])))<.0002
    alterna,residuos=ajustar(k,.45)
    prueba=np.array([ajustar(np.delete(k,i))[0]for i in range(len(k))])
    tri,digest=triangulos(aqui/'Pretil_Trigo8.glb')
    frente,_=triangulos(aqui/'Encuentro_Trigo7.glb')
    puntos=p[elegido]
    area=.5*np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
    assert np.min(area)>1.e-10
    alternativa=dict(orden_ajuste=['altura_origen','pendiente','desplazamiento','radio','giro'],
        n=len(k),ajuste=base.round(5).tolist(),error_vertical_m=stats(abs(error)),
        alternativa_con_radio_maximo_045=alterna.round(5).tolist(),error_vertical_alterna_m=stats(abs(residuos)),
        reajuste_omitiendo_un_dato=stats(prueba),
        distancias_espaciales_a_mesh_m=stats(distancia_superficie(tri,puntos)),
        distancias_espaciales_al_testero_solo_m=stats(distancia_superficie(frente,puntos)),
        aviso='Se fuerza la hipótesis de sección semicircular en una ventana escogida. El radio de la solución alcanza el límite impuesto. Ni la base ni su anchura se observaron directamente. No interpretar los residuos como precisión exterior.')
    pie=P.huella();geom=Polygon(pie)
    assert geom.is_valid
    info=leer(raiz.parent/'Calles/Atributos_OSM.json')
    peaton=next(q for q in info['vias']if q['id']==292739242)
    paso=LineString(peaton['xy'])
    calles=leer(raiz.parents[1]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
    eje=substring(LineString([c for j in (292739224,32451203,32451172)for q in calles if int(q[5])==j for c in q[2]]),0,65)
    otros=leer(raiz.parents[1]/'PrototipoWeb/lugares.json')
    actores=MultiPoint(list(otros.values()))
    s1=geom.intersection(paso)
    muebles=[]
    for fn in sorted(raiz.parent.glob('*/mobiliario_*.json')):
        for j,q in enumerate(leer(fn)):
            z1=Polygon(q['puntos']if isinstance(q,dict)else q)
            muebles.append((geom.distance(z1),fn.name,j))
    minimo,archivo,indice=min(muebles)
    dgc=[Polygon(p[1][0],p[1][1:]) for p in V]
    contacto={str(i):round(geom.intersection(g).area,5) for i,g in enumerate(dgc) if geom.intersects(g)}
    assert s1.length>0 and geom.distance(eje)>1. and minimo>.05
    ejes=dict(OSM=peaton['id'],edicion=peaton['fecha_edicion'],longitud_de_cruce_m=round(s1.length,5),
              extremos_de_cruce_xy_m=np.array(s1.coords).round(5).tolist(),contacto_DGC_m2=contacto,
              distancia_eje_65_m=round(geom.distance(eje),5),distancia_actores_m=round(geom.distance(actores),4),
              mueble_proximo=archivo,indice_desde_cero=indice,distancia_mueble_m=round(minimo,4))
    # Sección de comprobación, sin alterar la vía ni conectarla a una calle supuesta.
    cerca=(v>.77)&(v<2.236)&(s>-.65)&(s<4.2)&(abs(z-piso(*p[:,:2].T))<.09)
    soportes=p[cerca]
    longitud=np.linspace(-.144,3.05,65)
    sec=[]
    for x in [.9,1.43,1.96]:
        xy=np.array([P.O+y*P.T+x*P.N for y in longitud])
        h=piso(*xy.T)
        dist,idx=cKDTree(soportes[:,:2]).query(xy)
        sec.append(dict(desfase_normal_m=x,extremos_xy_m=xy[[0,-1]].round(3).tolist(),
             altura_m=stats(h),pendiente_tramos_de_medio_metro_pct=stats(100*(h[10:]-h[:-10])/(longitud[10:]-longitud[:-10])),
             puntos_nube_distintos_proximos=len(set(idx)),distancia_en_planta_a_ecos=stats(dist),
             distancia_huella_m=round(LineString(xy).distance(geom),4),
             distancia_DGC_m=round(min(g.distance(LineString(xy))for g in dgc),4)))
    muestra=tri.reshape(-1,3)
    h=muestra[:,2]-piso(*muestra[:,:2].T)
    return dict(sha256=digest,triangulos=len(tri),area_minima_tri_m2=float(min(area)),area_huella_m2=round(geom.area,5),
        altura_vertices_sobre_suelo=stats(h),orden_estadisticos='Mínimo, mediana, P95 y máximo.',
        hipotesis=alternativa,contactos=ejes,perfiles_adyacentes=sec,
        lectura='Tres secciones longitudinales de análisis bajo el testero, sobre suelo2025 con pendiente elevada y junto a posibles escalones. No forman un eje de sustitución. Hay retornos en la banda meridional de forma no resuelta. No se asigna colisión.',
        credito=leer(aqui/'Medidas.json')['credito']+' © OpenStreetMap contributors · ODbL 1.0.')
if __name__=='__main__':
    d=comprobar(cargar([Path(k)for k in sys.argv[1:]]))
    (aqui/'Control_pretil.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(d['contactos'],d['hipotesis'])
