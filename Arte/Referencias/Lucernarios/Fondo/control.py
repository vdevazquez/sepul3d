"""Control posicional del GLB, pisada, topología, calles y ecos separados de la calibración."""
import sys
sys.dont_write_bytecode=True
from preparar import *
from shapely import LineString,union_all,points,distance,STRtree
from geometria_control import triangulos
vias=leer(base.parents[3]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
ps=[Polygon(h[0],h[1:]) for n,h in P]
roads={r[5]:LineString(r[2])for r in vias if len(r[2])>1 and r[4]!='yes'}
tuneles={r[5]:LineString(r[2])for r in vias if len(r[2])>1 and r[4]=='yes'}
ids=leer(base/'Cubiertas.json')['sustituye_visual']
select=[q for q in leer(base/'Propuestas.json') if q['id']in ids]
def comparar(d):
    restos=leer(base.parents[2]/'Geometria/Techos/partes.json')
    assert not set(restos).intersection(ids)
    nubes=cKDTree(d[:,:2]);ter=soporte()
    t,sha=triangulos(base/'Cubiertas.glb')
    assert len(t)==4*sum(len(q['tri'])+len(q['limite'])for q in select)
    mit=len(t)//2;n=0
    edificios=STRtree(ps)
    mapa=[];trazados=[];listado=[];R=[];S=[];Q=[];H=[]
    for q in select:
        i=q['id'];pol,a,b,c=porcion(i,d,nubes)
        f=2*(len(q['tri'])+len(q['limite']))
        teja=t[n:n+f];muro=t[mit+n:mit+n+f];n+=f
        for tri in (teja,muro):
            vec=tri[:,1:]-tri[:,:1]
            assert np.linalg.norm(np.cross(vec[:,0],vec[:,1]),axis=1).min()>1.e-8
            e=collections.Counter()
            for cara in tri:
                for x,y in zip(cara,np.roll(cara,-1,axis=0)):
                    e[tuple(sorted((tuple(x),tuple(y))))]+=1
            assert min(e.values())==max(e.values())==2
        # Medir en planta sobre las caras ascendentes del archivo exportado.
        up=teja[np.linalg.det(teja[:,1:,:2]-teja[:,:1,:2])>1.e-8]
        geo=union_all([Polygon(tri[:,:2])for tri in up])
        assert geo.is_valid and geo.geom_type=='Polygon'
        dif=pol.symmetric_difference(geo).area
        assert dif<.001,(i,dif)
        vecinos=edificios.query(geo,predicate='intersects')
        inter=[(int(j),geo.intersection(ps[j]).area)for j in vecinos if j!=i]
        assert max([l for j,l in inter]+[0])<.0005
        # Dos mm hacia dentro evitan el contacto numérico con el canto vertical.
        borde=contorno(pol.buffer(-.002,join_style=2),.05)
        suelo=corte_vertical(ter,borde);top=corte_vertical(teja,borde)
        zbase=float(muro[:,:,2].min())
        assert np.isfinite(suelo).all() and np.isfinite(top).all()
        assert np.min(suelo-zbase)>.04 and np.min(top-suelo)>.5,(i,np.min(suelo-zbase),np.min(top-suelo))
        calle=min((geo.distance(v),k)for k,v in roads.items())
        tun=min((geo.distance(v),k)for k,v in tuneles.items())
        assert calle[0]>.30 and tun[0]>0
        r=errores(teja,b);s=errores(teja,c)
        R.extend(np.abs(corte_vertical(teja,b[:,:2])-b[:,2]))
        S.extend(np.abs(vol[i][1]-b[:,2]))
        if len(c):
            Q.extend(np.abs(corte_vertical(teja,c[:,:2])-c[:,2]))
            H.extend(np.abs(vol[i][1]-c[:,2]))
        fila=dict(parte=i,diferencia_area_m2=round(dif,8),
                  solapes_por_redondeo_m2=round(sum(v for j,v in inter),8),n_borde=len(borde),
                  penetracion_minima_bajo_suelo_m=red(np.min(suelo-zbase)),
                  altura_min_max_sobre_el_suelo_m=red([np.min(top-suelo),np.max(top-suelo)]),
                  cenit_m=red(teja[:,:,2].max()),OSM=calle[1],distancia_eje_m=red(calle[0]),
                  OSM_tunel=tun[1],distancia_planta_tunel_m=red(tun[0]),
                  reserva=r,segunda_pasada=s)
        if i==744:
            in6=np.vstack([a,b]);err=corte_vertical(teja,in6[:,:2])-in6[:,2]
            k=err>1
            deep=distance(pol.boundary,points(in6[:,:2]))
            fila['desacuerdo_744']=dict(
                ecos_mas_de_1m_inferiores=int(k.sum()),franja_max_m=red(deep[k].max()),
                tras_retirar_frente_exterior_1_m=errores(teja,in6[deep>1.]))
        listado.append(fila)
        mapa.append(geo)
    camino=union_all(mapa)
    for k,h in roads.items():
        if h.distance(camino)>15:continue
        l=np.arange(0,h.length,.20)
        a=np.array([h.interpolate(x).coords[0] for x in l])
        p=np.gradient(a,axis=0)
        p=p[:,::-1]*[1,-1]/np.maximum(np.linalg.norm(p,axis=1,keepdims=True),1.e-7)
        for b in [-.4,0,.4]:
            xy=a+b*p;gap=distance(camino,points(xy));cerca=gap<15
            if not cerca.any():continue
            assert np.min(gap[cerca])>.30
            yield_row=dict(OSM=k,desplazamiento_lateral_m=b,muestras=int(cerca.sum()),
                           minima_distancia_al_perimetro_m=red(np.min(gap[cerca])),incursiones_radio30cm=int(np.count_nonzero(gap<.30)))
            trazados.append(yield_row)
    def balance(antes,despues):
        return dict(n=len(antes),antes_mediana_p95_m=red(np.percentile(antes,[50,95])),
                    despues_mediana_p95_m=red(np.percentile(despues,[50,95])),
                    a_20cm_pct=red(100*np.mean(np.asarray(despues)<=.20)),maximo_m=red(np.max(despues)))
    out=dict(archivo='Cubiertas.glb',sha256=sha,ids=ids,comparacion_reserva=balance(S,R),comparacion_pasada_7521=balance(H,Q),
        total_borde=sum(v['n_borde']for v in listado),total_muestreo_lateral=sum(v['muestras']for v in trazados),
        numero_ejes_sin_tunel=len(roads),numero_ejes_tunel=len(tuneles),
        peor_distancia_eje_m=min(v['distancia_eje_m']for v in listado),
        peor_distancia_lateral_m=min(v['minima_distancia_al_perimetro_m']for v in trazados),
        solape_total_m2=round(sum(v['solapes_por_redondeo_m2']for v in listado),8),
        control=listado,muestras=trazados)
    return out
if __name__=='__main__':
    out=comparar(np.load(sys.argv[1],allow_pickle=False))
    (base/'Control.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in out.items()if k not in ['control','muestras']})
