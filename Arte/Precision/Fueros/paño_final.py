"""Paño visual separado de los modelos de suelo y colisión. No escribe en el juego."""
from cinta import *
def obs_cinta():
    edges,pts,validos=estimar(dar=True)
    xy,p,t=poligono(edges)
    info=test(p)
    assert info['solapes'].keys()=={'T01'} and info['solapes']['T01'][0]==0.
    assert info['distancia_osm_m']>1.5
    assert info['interior_eje']==info['eje_muestreos']
    assert info['pulso_interior_superior_6500']>.90
    a=np.array([q['ancho']for q in pts]);U=np.arange(-22,26.501,.5)
    eje_banda=eje(U)
    repro=sh.LineString(eje_banda)
    fuera=sh.buffer(p,1.05)
    dist=sh.distance(sh.boundary(p),pt)
    calle=valid&(y>np.interp(x,L[:,0],L[:,1]))
    filas=[]
    for a0 in np.arange(-21.,26.,3.):
        m=calle&(x>=a0)&(x<a0+3)
        dentro=m&sh.contains(p,pt)
        externo=m&sh.contains(fuera,pt)&~dentro&(dist>.22)
        def valor(v):return int(np.median(intensidad[v]))if np.any(v)else None
        filas.append([a0,min(a0+3,26.),int(dentro.sum()),valor(dentro),int(externo.sum()),valor(externo)])
    tabla(D/'Intensidad.csv',[['x0','x1','n_dentro','mediana_dentro','n_exterior','mediana_exterior']]+filas)
    tabla(D/'Cortes.csv',[['x','centro_y','superior_x','superior_y','inferior_x','inferior_y','ancho_aparente','mediana_lidar','mediana_PNOA','pulsos','usar']]+[[red(q['t']),red(q['centro'][1]),*np.round(q['superior'],4),*np.round(q['inferior'],4),red(q['ancho']),red(q['mediana_I']),red(q['mediana_O']),q['n_eco'],int(k)]for q,k in zip(pts,validos)])
    variaciones=[]
    for titulo,umbral,usar in [('bajo',6150.,None),('alto',7600.,None),('ángulo pequeño',7010.,eco[:,9]<15.85),('ángulo grande',7010.,eco[:,9]>=15.85)]:
        ed,r,k=estimar(umbral,peso=usar,dar=True)
        dif=[stats(o(x)-n(x))for o,n,x in zip(edges,ed,[np.linspace(2,25,100),np.linspace(-21,25,180)])]
        datos=dict(titulo=titulo,umbral=umbral,n=int(sum(k)),desvios_inferior=dif[0],desvios_superior=dif[1])
        if usar is not None:
            muestras=calle&(~usar)&sh.contains(fuera,pt)&(x>2.)&(x<25.25)
            caen=muestras&(y>ed[0](x))&(y<ed[1](x))
            datos['retirados']=dict(total=int(muestras.sum()),dentro=stats(intensidad[caen]),fuera=stats(intensidad[muestras&~caen]))
        variaciones.append(datos)
    info.update({'ultimo_x_pegado_al_pretil':red(t),'cortes':len(pts),'usados':int(sum(validos)),'variacion':variaciones,'umbral':7010.,
                 'fuentes_sha256':{str(z.relative_to(R)):sha(z)for z in [D/'4573.csv',D/'Perfil.json',orto,G/'firmes.json']}})
    assert p.intersection(sh.Polygon(np.vstack([L,B[::-1]]))).area<1.e-6
    datos=dict(id='LF01',tipo='losa_clara',puntos=xy.round(8).tolist(),azimut=90,eje=eje_banda.round(6).tolist(),periodo=3.25,origen_uv=[.18,.21],fuente='PNOA MA julio 2023 e intensidad LiDAR 13/09/2025 en Fueros/Contraste_LF01.json. Se conserva libre el corredor oscuro OSM. Unión a T01. El despiece es un ensayo de apariencia.',estado='Límite aproximado. La señal se debilita hacia X 14 y el borde exterior entre X 20 y X 22. Por verificar en campo.')
    guardar(D/'LF01.json',datos);guardar(D/'Contraste_LF01.json',info)
    print(info['area_m2'],info['solapes'],[(r['titulo'],r['n'],r['desvios_superior']['p95_abs'])for r in variaciones])
if __name__=='__main__':obs_cinta()
