"""Cotejo de la huella de Barbacana con OSM y LiDAR de 2025. Unidades métricas locales."""
from pathlib import Path
from collections import Counter
import json,csv,hashlib,sys
import numpy as np
from shapely import Point,LineString,Polygon
d=Path(__file__).resolve().parent
g=d.parents[1];arte=g.parent
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
a=read(arte/'Calles/Atributos_OSM.json')
linea=next(i for i in a['vias'] if i['id']==636250181)
assert linea['etiquetas']['barrier']=='city_wall'
muralla=LineString(linea['xy'])
pelda=next(i for i in a['nodos'] if i['id']==13980303220)
xpap=Point(pelda['xy'][0])
src=arte/'Precision/Barbacana/roturas.json'
s=read(src)
O,T,N=[np.array(s[k])for k in ('O_local','T','N')]
mu=lambda p:np.round((np.asarray(p)[:2]-O)@T,6)
mw=lambda p:np.round((np.asarray(p)[:2]-O)@N,6)
mk=lambda p:np.stack([(p[:,:2]-O)@T,(p[:,:2]-O)@N],1)
edge=arte/'Nube/Borde.json'
b=read(edge);V=np.asarray(b['vertices']);F=np.asarray(b['triangulos']);F=F[F[:,3]>=1]
U,W=mk(V).T
Q=np.c_[U,V[:,2]][F[:,:3]];C=Q[:,0,:]
inv=np.linalg.inv((Q[:,1:,:]-C[:,None,:]).transpose(0,2,1))
def valor(pts):
    d=np.einsum('tij,ntj->nti',inv,np.array(pts)[:,None,:]-C)
    v=np.concatenate([1.-d.sum(axis=2,keepdims=True),d],axis=2)
    i=v.min(axis=2).argmax(axis=1);weights=v[np.arange(len(v)),i]
    return (weights*W[F[i,:3]]).sum(axis=1),weights.min(axis=1)>-.0004,F[i,3]
def pulsos(src):
    import laspy
    assert sha(src)=='b3045b595c2072013df96e2b82339e80076faafc784068c0cbeb44eec6fb1af8'
    data=[]
    with laspy.open(src) as f:
        for v in f.chunk_iterator(600000):
            x=np.asarray(v.x)-437250;y=np.asarray(v.y)-4572050
            m=(x>5)&(x<45)&(y>20)&(y<70)&(np.asarray(v.withheld)==0)
            if not m.any():continue
            t=v[m]
            data.append(np.column_stack([x[m],y[m],np.asarray(t.z)-900,t.classification,t.intensity,
               t.red,t.green,t.blue,t.nir,t.gps_time,t.return_number,t.number_of_returns,t.point_source_id,t.scan_angle]))
    return np.vstack(data)
def res(a):
    if len(a)==0:return {'n':0}
    return dict(n=len(a),min_p05_med_p95_max=np.round(np.percentile(a,[0,5,50,95,100]),5).tolist())
def analisis(p):
    u,w=mk(p).T;z=p[:,2]
    m=(w>-2)&(w<1)&(u>.5)&(u<21.5)&(z>75)&(z<87)
    r,val,t=valor(np.c_[u[m],z[m]])
    pt=p[m];uv=u[m];wv=w[m];zv=pt[:,2];e=wv-r
    ndvi=(pt[:,8]-pt[:,5])/(pt[:,8]+pt[:,5])
    rgb=pt[:,5:8]/256
    def stats(ok):
        L=pt[ok,10]==1
        return dict(n=int(ok.sum()),clases=dict(Counter(map(int,pt[ok,3]))),pasadas=dict(Counter(map(int,pt[ok,12]))),
          primeros=int(L.sum()),otros=int((~L).sum()),diferencia_abs_W_m=res(abs(e[ok])),
          intensidad_sin_normalizar=res(pt[ok,4]),ndvi=res(ndvi[ok]),rgb_mediana_8_bit=np.median(rgb[ok],axis=0).round(2).tolist())
    planes=[]
    perfil=[]
    zonas=['eje','pie','arranque','coronacion','banda']
    campos={i:LineString([r[i][:2]for r in s['secciones']if r['integrar']])for i in zonas}
    # La línea de números pares usa puntos de 8, 10 y 12 del ajuste de cubiertas.
    recta=[i for i in read(g/'Techos/control_barbacana.json')if i['numero']in (8,10,12)]
    base=sorted(recta,key=lambda n:-n['numero'])
    frente=LineString([base[0]['desde']]+[n['hasta']for n in base])
    for j,rec in enumerate(r for r in s['secciones']if r['integrar']):
        u0=rec['u'];q=O+u0*T
        normal=LineString([q-12*N,q+4*N])
        M=muralla.intersection(normal);R=frente.intersection(normal)
        assert M.geom_type==R.geom_type=='Point' and not M.is_empty and not R.is_empty
        we,wp,wa,wc,wb=[mw(rec[k])for k in zonas]
        wm=mw(M.coords[0]);wr=mw(R.coords[0])
        alt=rec['coronacion'][2]-rec['pie'][2]
        frente_u=np.linspace(76.9,80.35,70)
        a0,b0=valor(np.c_[np.full(len(frente_u),u0),frente_u])[:2]
        assert b0.all()
        umbral=.15
        trans=np.where(abs(a0-wc)<umbral)[0]
        punto=frente_u[trans[0]] if len(trans) else 80.4
        # El valor usado por el acabado se acota entre el arranque y el apoyo
        # superior del ajuste. No hay una línea de cambio litológico medida.
        punto=np.clip(punto,77.4,80.4)
        ok=val&(abs(e)<.2)&(abs(uv-u0)<.75)
        perfil.append([u0,round(float(punto),3)])
        planes.append(dict(u_m=u0,PK_m=rec['s_inicio'],frente_a_pie_m=wp-wr,frente_a_corona_m=wc-wr,
            frente_a_muralla_osm_m=wm-wr,eje_a_pie_m=wp-we,eje_a_corona_m=wc-we,
            pie_a_corona_m=wc-wp,corona_a_osm_m=wm-wc,banda_a_osm_m=wm-wb,
            pie_z_m=rec['pie'][2],corona_z_m=rec['coronacion'][2],desnivel_m=alt,
            angulo_transversal_grados=np.degrees(np.arctan2(alt,wc-wp)),
            cota_superficie_a_15cm_corona_m=punto,ecos_en_ventana_1_5m=int(ok.sum())))
    for row in planes:
        for k,h in row.items():
            if not isinstance(h,int):row[k]=round(float(h),5)
    with (d/'Anchura.csv').open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.DictWriter(f,fieldnames=list(planes[0]),delimiter=';')
        writer.writeheader();writer.writerows(planes)
    wp=mw(pelda['xy'][0]);up=mu(pelda['xy'][0]);zz=np.linspace(76.,80.,801)
    ww,test,_=valor(np.c_[np.full(len(zz),up),zz])
    interp=np.interp(wp,ww[test],zz[test])
    near=(np.hypot(pt[:,0]-xpap.x,pt[:,1]-xpap.y)<.65)&(zv<80.4)&val
    pp=np.c_[zv[near],e[near],pt[near,3],pt[near,10]]
    sin_eco=int((e[near]<-.30).sum())
    def color(typ):return stats(val&(t==typ)&(abs(e)<.2))
    claves=['celdas','vertices','triangulos']
    out=dict(creditos=['© OpenStreetMap contributors · ODbL 1.0','Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.','Dirección General del Catastro, municipio 40227, producto derivado sin carácter oficial.'],
      fuente_entrada={'OSM':sha(arte/'Calles/Atributos_OSM.json'),'Borde':sha(edge),'roturas':sha(src),'datos_cubiertas':sha(g/'Techos/control_barbacana.json')},
      perimetro_id=linea['id'],clasificacion=linea['etiquetas']['barrier'],edicion=linea['fecha_edicion'],unidades='Este, norte, Z locales en metros. EPSG:25830 restando (437250, 4572050, 900).',
      geometria={k:len(b[k])for k in claves},metodo='Secciones normales a T. Ancho entre la alineación DGC de los pares 8, 10 y 12 y las sucesivas proyecciones horizontales del pie, corona y línea OSM. La confluencia queda fuera. No es ancho transitable. La banda superior se lee por separado de la corona del terreno.',
      distancias_al_eje_OSM_m={k:res([muralla.distance(Point(pt))for pt in campos[k].coords])for k in zonas},
      resumen={k:res([r[k]for r in planes]) for k in list(planes[0])[2:]},
      umbral_W_m=.2,caracterizacion_arranque=color(1),caracterizacion_cara=color(2),
      cautelas='La intensidad varía con el ángulo de incidencia y el número de retornos. El color asignado desde arriba no es albedo de fachada. Ninguna clase del vuelo identifica piedra ni una abertura de desagüe.',
      papelera=dict(id=pelda['id'],alta=pelda['fecha_edicion'],posicion=pelda['xy'][0],distancia_pie_m=round(xpap.distance(campos['pie']),5),
        separacion_planta_corona_m=round(xpap.distance(campos['coronacion']),5),z_sobre_perfil_m=round(float(interp),4),
        aux_menos_65cm_orden_Z_errorW_clase_retorno=pp.round(4).tolist(),ecos_mas_de_30cm_fuera_del_paño=sin_eco,
        estado='Punto de inventario sobre la pendiente de ensayo. Sin forma, apoyo o cota comprobada. No se genera obstáculo.'))
    save(d/'Medidas.json',out)
    save(d/'Perfil.json',dict(n=len(V),caras=len(b['triangulos']),materiales=list(map(int,np.bincount(F[:,3]))),O=O.tolist(),T=T.tolist(),perfil=perfil))
    return out
if __name__=='__main__':
    a=analisis(pulsos(Path(sys.argv[1])))
    print(a['distancias_al_eje_OSM_m'])
    print(a['papelera'])
