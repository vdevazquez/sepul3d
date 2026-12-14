"""Cuantificar el apoyo de ambas soluciones de poniente frente al suelo activo."""
from propuesta import *
from shapely.geometry import Polygon
def prueba():
    propuesta=data('Geometria.json')
    z=propuesta['poniente']
    o,t,n=plano('O')
    resultados={}
    radios=np.arange(8)*2*np.pi/8
    for nombre,c,r,h in [('original',0.,.862,110.265),('estudio',z['s_centro'],z['radio'],z['z_apoyo'])]:
        x=c+r*(np.arange(13)-6)/6.4
        centros=o+x[:,None]*t-.32*n
        anillos=centros[:,None,:]+.022*np.column_stack([np.cos(radios),np.sin(radios)])[None,:,:]
        i=np.concatenate([centros[:,None,:],anillos],axis=1)
        altura,ids,err=control_suelo(i.reshape(-1,2))
        distancias=(altura-h).reshape(13,9)
        maxi=distancias.max(1);mini=distancias.min(1)
        resultados[nombre]=dict(cota_m=h,eje_positivo_soterrado=q(distancias[:,0]),n_ejes_con_terreno_superior=int(np.sum(distancias[:,0]>0)),
            n_barras_con_cualquier_invasion=int(np.sum(maxi>0)),minimo_por_barra=q(mini),maximo_por_barra=q(maxi),
            maximo_absoluto=q(maxi.max()),media_ejes=q(distancias[:,0].mean()),delta_regular_m=q(err))
    E=propuesta['levante'];f=E['frentes']
    s_izq=[[g['sur_izq'],g['e']]for g in f];s_der=[[g['norte_der'],g['e']]for g in f]
    s_izq.append([s_izq[-1][0],E['e_reserva']]);s_der.append([s_der[-1][0],E['e_reserva']])
    se=np.array(s_izq+s_der[::-1]);w=mundial(plano('E'),se)
    p=Polygon(w)
    assert p.is_valid and p.area>7.
    e=np.arange(.2,2.45,.05);s=np.arange(-1.9,3.1,.05)
    m=np.stack(np.meshgrid(s,e),axis=-1).reshape(-1,2)
    x=mundial(plano('E'),m);x=x[[p.covers(Point(u))for u in x]]
    h,ids,err=control_suelo(x)
    resultados.update(levante=dict(contorno_xy=q(w),area_total_con_retorno=q(p.area),distancia_a_BU={k:q(p.distance(Polygon(M.huella(k))))for k in (394,395,396)},
        superficie_solapada_BU={k:q(p.intersection(Polygon(M.huella(k))).area)for k in (394,395,396)},
        muestras_5cm=len(h),delta_regular_m=q(err),obstaculo_lab_radio_275mm={str(k):ids.count(k)for k in set(ids)}))
    return resultados
if __name__=='__main__':
    r=prueba();print([(n,d['n_barras_con_cualquier_invasion'],d['maximo_absoluto'])for n,d in r.items()if n!='levante'])
    print({k:v for k,v in r['levante'].items()if k!='contorno_xy'})
    if '--guardar'in sys.argv:(ROOT/'Contacto.json').write_text(json.dumps(r,indent=1)+'\n')
