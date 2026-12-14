"""Control del GLB, proyección sobre el pretil y muestreo regular por los ejes OSM."""
import sys,struct,argparse
sys.dont_write_bytecode=True
from cubierta import *
from shapely import union_all,points,distance,STRtree
from geometria_control import triangulos,distancia_superficie
def controles(archivo):
    t,sha=triangulos(archivo)
    data=archivo.read_bytes()
    doc=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
    partes=leer(raiz/'Cubiertas.json')['partes']
    ids=[int(k)for k in partes]
    p=0;grupos={}
    for o in doc['nodes']:
        k=o['name'].split(' · ')[1]
        pr=doc['meshes'][o['mesh']]['primitives'][0]
        n=doc['accessors'][pr['indices']]['count']//3
        grupos[k]=t[p:p+n];p+=n
    assert p==len(t)and len(grupos)==6
    assert np.isfinite(t).all()
    areas=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2.
    assert areas.min()>1.e-9
    def pol(i):return Polygon(P[i][1][0],P[i][1][1:])
    originales=[pol(i)for i in range(len(P))]
    entorno=STRtree(originales)
    base=leer(raiz.parents[1]/'Geometria/Techos/partes.json')
    assert not set(int(i)for i in base).intersection(ids)
    ter=soporte()
    nube=datos();n=0;salida={};R=[];S=[];Q=[]
    for k,ficha in partes.items():
        i=int(k);p0=pol(i);lim=2*(len(ficha['tri'])+len(ficha['limite']))
        techo=grupos['Teja'][n:n+lim];pared=grupos['Piedra'][n:n+lim]
        n+=lim
        for a in (techo,pared):
            lados=collections.Counter(tuple(sorted((tuple(x),tuple(y))))for cara in a for x,y in zip(cara,np.roll(cara,-1,axis=0)))
            assert min(lados.values())==max(lados.values())==2
        # Comparar la huella y el volumen base. Los salientes se controlan por separado.
        cara_sup=techo[np.linalg.det(techo[:,1:,:2]-techo[:,0:1,:2])>1.e-8]
        huella=union_all([Polygon(v[:,:2])for v in cara_sup])
        assert huella.geom_type=='Polygon'and huella.is_valid
        error=huella.symmetric_difference(p0).area
        assert error<.001
        solapes=[huella.intersection(originales[j]).area for j in entorno.query(huella)if j!=i]
        assert sum(solapes)<.001
        per=contorno(p0.buffer(-.002,join_style=2),.045)
        suelo=corte_vertical(ter,per)
        alero=corte_vertical(techo,per)
        assert np.isfinite(suelo).all()and np.isfinite(alero).all()
        fondo=pared[:,:,2].min()
        assert min(suelo)-fondo>.04 and min(alero-suelo)>2.
        p,a,h,v,c=separar(i,nube)
        zh=corte_vertical(techo,h[:,:2]);vista=corte_vertical(t,h[:,:2]);z0=vol[i][1]
        assert np.isfinite(zh).all()and np.isfinite(vista).all()
        R.extend(abs(zh-h[:,2]));S.extend(abs(z0-h[:,2]));Q.extend(abs(vista-h[:,2]))
        salida[i]=dict(error_huella_m2=round(error,8),solape_con_vecinos_m2=round(sum(solapes),8),
                 n_perimetro=len(per),penetracion_min_bajo_suelo_m=red(suelo.min()-fondo),
                 altura_sobre_suelo_min_max_m=red([min(alero-suelo),max(alero-suelo)]),
                 reserva_envolvente=errores(techo,h),reserva_incluye_remates=errores(t,h))
    # El lote se comprueba además con salientes, apoyos, luces y remates, tanto en proyección
    # como frente a una muestra del cuerpo a 0.30, 0.92 y 1.65 metros sobre el firme.
    piezas=[Polygon(v[:,:2])for v in t if abs(np.linalg.det(v[1:,:2]-v[:1,:2]))>1.e-8]
    vuelo=union_all(piezas)
    externas=[]
    for j in entorno.query(vuelo):
        if j in ids:continue
        s=vuelo.intersection(originales[j]).area
        if s>.00015:externas.append([int(j),red(s)])
    viales=leer(raiz.parents[2]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
    inicial=union_all([pol(i)for i in ids])
    trazas=[]
    for v in viales:
        if v[4]=='yes' or len(v[2])<2: continue
        eje=LineString(v[2])
        if eje.distance(vuelo)>5.:continue
        for desplaz in [-.6,0,.6]:
            linea=eje.offset_curve(desplaz)if desplaz else eje
            if linea.geom_type!='LineString':continue
            planos=np.array([linea.interpolate(q).coords[0]for q in np.arange(0,linea.length,.095)])
            valid=(planos[:,0]>-98)&(planos[:,0]<-18)&(planos[:,1]>-72)&(planos[:,1]<-25.7)
            a=planos[valid]
            if not len(a):continue
            d=distance(points(a),vuelo)
            a=a[d<8]
            if not len(a):continue
            z=corte_vertical(ter,a);assert np.isfinite(z).all()
            xyz=np.vstack([np.c_[a,z+h]for h in [.3,.92,1.65]])
            # Búsqueda limitada a las muestras dentro de 1,4 m de la proyección.
            crit=xyz[np.tile(d[d<8],3)<1.4]
            minimo=None;nuevos=0
            if len(crit):
                dist=distancia_superficie(t,crit)
                minimo=red(dist.min())
                dprev=distance(points(crit[:,:2]),inicial)
                nuevos=int(np.sum((dprev>=.30)&(dist<.30)))
            d0=distance(points(a),inicial)
            trazas.append(dict(OSM=v[-1],via=v[0],lateral_m=desplaz,n=len(a),
                   distancia_inicial_minima_m=red(min(d0)),dentro_de_estructura_inicial=int(np.sum(d0<.001)),
                   distancia_proyectada_minima_m=red(min(d)),n_control_3d=len(crit),distancia_3d_minima_m=minimo,nuevos_contactos_a_30cm=nuevos))
    def pct(x):return red(np.percentile(x,[50,95,100]))
    return dict(archivo=archivo.name,sha256=sha,triangulos=len(t),primitivas=len(grupos),area_minima_tri_m2=float(areas.min()),
         n_reserva=len(R),error_abs_p50_p95_max_m=dict(plano_inicial=pct(S),envolventes=pct(R),con_remates=pct(Q)),
         proporcion_reserva_a_20cm_pct=red(100*np.mean(np.array(R)<=.2)),
         partes=salida,cruces_exteriores_proyeccion_incluye_vuelos_m2=externas,control_ejes=trazas)
if __name__=='__main__':
    f=Path(sys.argv[1])if sys.argv[1:] else raiz/'Fachadas.glb'
    r=controles(f)
    print(r['n_reserva'],r['error_abs_p50_p95_max_m'])
    print('solape',r['cruces_exteriores_proyeccion_incluye_vuelos_m2'])
    for d in r['control_ejes']:print(d['via'],d['OSM'],d['lateral_m'],d['distancia_proyectada_minima_m'],d['distancia_3d_minima_m'])
    (raiz/('Control.json'if f.name=='Fachadas.glb'else 'Control_Activo.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
