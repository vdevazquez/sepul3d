"""Control de contacto con fachadas y apoyo LiDAR. Los datos del juego se abren en lectura."""
from pathlib import Path
import argparse, csv, hashlib, json
import numpy as np
from scipy.ndimage import label
from scipy.spatial import cKDTree
import shapely as sh
from shapely import LineString,Polygon
from shapely.geometry import mapping
import laspy

D=Path(__file__).resolve().parent
BASE=D.parents[2]/'BaseOriginal'/'Base_Sepulveda'
IGN=D.parents[1]/'Referencias'/'IGN'
GEO=D.parents[1]/'Geometria'
SUELO=D.parents[1]/'Nube'/'suelo2025.json'
def leer(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))
def guardar(n,d):
    (D/n).write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def guardar_csv(n,filas):
    with (D/n).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=filas[0].keys(),delimiter=';')
        out.writeheader()
        out.writerows(filas)
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def num(x):return round(float(x),4)
def pares(p):return np.round(p,4).tolist()
def resumen(x):
    return dict(n=int(len(x)),mediana_m=num(np.median(x)),p95_m=num(np.percentile(x,95)),maximo_m=num(max(x)))
volumenes=leer(BASE/'Volumenes_Catastro.json')
v=[Polygon(q[1][0],q[1][1:]) for q in volumenes]
calles={c[5]:LineString(c[2]) for c in leer(BASE/'Calles_OSM.json')}
s=LineString(list(calles['292662915'].coords)[::-1])
t=calles['292739224']
ejes={'Subida':s,'Trigo':t}
# Límite del análisis en la boca con Plaza de España. Solo sirve como máscara.
p0,p1=np.asarray(t.coords)[-2:]
a,b=np.array([33.98,-32.56]),np.array([39.53,-28.32])
corte=a+(b-a)*(((p1-a)@(p1-p0))/((b-a)@(p1-p0)))
plaza=Polygon([(7.66,-41.99),(12.05,-41.46),(13.97,-39.7),(21.85,-32.48),
    (26.02,-28.65),(27.53,-28.4),(33.98,-32.56),tuple(corte),tuple(p1),
    (40.77,-41.27),(28.66,-49.45),(28.35,-49.48),(25.66,-49.75),(20.86,-50.21),(7.66,-46.05)])
carcel=LineString(leer(GEO/'control_pie_carcel.json')['frente_muestreado_m'])
ed=sh.union_all([q for q in v if q.distance(t)<15 or q.distance(s)<15])
muebles=sh.union_all([Polygon(m['puntos']) for m in leer(D.parents[1]/'Referencias'/'mobiliario_trigo.json')])
ambitos={'Subida':s.buffer(4,cap_style='flat'),'Trigo':plaza.difference(carcel.buffer(2.25))}
dom={k:r.difference(ed).difference(muebles) for k,r in ambitos.items()}
for obj in [ed,*dom.values()]:sh.prepare(obj)
dem=np.asarray(leer(SUELO))
dem.flags.writeable=False
def h(q):
    x,y=q.T
    u=2*(152.5+x);r=2*(152.5-y);i=u.astype(int);j=r.astype(int);a=u-i;b=r-j
    return np.where(a+b<=1,dem[j,i]*(1-a-b)+dem[j,i+1]*a+dem[j+1,i]*b,
        dem[j+1,i+1]*(a+b-1)+dem[j+1,i]*(1-a)+dem[j,i+1]*(1-b))
def leer_laz(carpeta):
    data=[]
    for entrada in leer(D.parent/'Teselas_2025.json')[:2]:
        fichero=carpeta/entrada['nombre']
        if not fichero.exists():
            fichero=carpeta/('PNOA_2025_'+entrada['nombre'].split('_')[-2].replace('-','_')+'.laz')
        assert sha(fichero)==entrada['sha256']
        n=laspy.read(fichero)
        x=np.asarray(n.x)-437250; y=np.asarray(n.y)-4572050
        z=np.asarray(n.z)-900; c=np.asarray(n.classification)
        sel=(((x>-70)&(x<30)&(y>-5)&(y<48))|((x>2)&(x<48)&(y>-55)&(y< -20)))&(~np.asarray(n.withheld,dtype=bool))
        data.append(np.stack([x[sel],y[sel],z[sel],c[sel]],axis=1))
        del n
    return np.concatenate(data)
def filas_fachada(region,arbol):
    zona=dom[region]
    datos=[]
    for numero,pol in enumerate(v):
        if not pol.intersects(ambitos[region].buffer(.03)):continue
        anillo=np.array(volumenes[numero][1][0])
        sentido=1 if pol.exterior.is_ccw else -1
        for j,(a,b) in enumerate(zip(anillo,np.roll(anillo,-1,axis=0))):
            largo=np.linalg.norm(b-a)
            if largo<.05:continue
            tang=(b-a)/largo
            norm=sentido*np.array([tang[1],-tang[0]])
            x=np.arange(0,largo,.01)
            q=a+x[:,None]*tang
            q0=q+.005*norm
            q1=q+.275*norm
            f=sh.contains_xy(zona,*q0.T)&sh.contains_xy(zona,*q1.T)
            # Dos puntos consecutivos de un vértice aislado no forman tramo.
            if f.sum()<10:continue
            H=h(q);H1=h(q1)
            de=H1-H
            last=0
            for ids in np.split(np.flatnonzero(f),np.flatnonzero(np.diff(np.flatnonzero(f))>1)+1):
                if len(ids)<10:continue
                k=ids[np.argmax(abs(de[ids]))]
                g=arbol.query(q0[ids])[0]
                m=ids[np.argmax(g)]
                z=H[ids]
                last+=1
                datos.append(dict(zona=region,id=f'F{numero:04d}-00-{j:03d}',fragmento=last,n=len(ids),
                    d_desde_m=num(x[ids[0]]),d_hasta_m=num(x[ids[-1]]),x_inicio=num(q[ids[0],0]),y_inicio=num(q[ids[0],1]),
                    x_fin=num(q[ids[-1],0]),y_fin=num(q[ids[-1],1]),z_min_m=num(z.min()+900),z_max_m=num(z.max()+900),
                    salto_max_por_cm_m=num(max(abs(np.diff(z)))),delta_exterior_fachada_m=num(de[k]),
                    x_delta=num(q[k,0]),y_delta=num(q[k,1]),max_d_suelo_m=num(g.max()),
                    x_sin_apoyo=num(q[m,0]),y_sin_apoyo=num(q[m,1])))
    return datos
def examinar_zona(k,pts,mask,arbol):
    reg=dom[k]
    eje=ejes[k]
    # Se excluyen del recuento las huellas y el frente ya estudiado de la cárcel.
    uso=mask&sh.contains_xy(reg,pts[:,0],pts[:,1])
    q=pts[uso]
    error=h(q[:,:2])-q[:,2]
    i=np.argmax(abs(error))
    resumen_ecos=resumen(abs(error))
    resumen_ecos.update(mayor_030_m=int((abs(error)>.30).sum()),mayor_050_m=int((abs(error)>.50).sum()),
        peor_xyz_local=pares(q[i,:3]),delta_con_signo_m=num(error[i]),
        distancia_al_eje_m=num(eje.distance(sh.Point(q[i,:2]))))
    resumen_ecos['casos_sobre_030_m']=[dict(xyz_local=pares(p[:3]),residuo_m=num(e),
        distancia_eje_m=num(eje.distance(sh.Point(p[:2])))) for p,e in zip(q,error) if abs(e)>.30]
    eje_xy=sh.get_coordinates(sh.line_interpolate_point(eje,np.r_[np.arange(0,eje.length,.25),eje.length]))
    da=arbol.query(eje_xy)[0]
    xr,yr,Xr,Yr=reg.bounds
    # Retícula independiente de 10 cm para delimitar huecos de apoyo.
    X,Y=np.meshgrid(np.arange(np.floor(xr*10)/10,np.ceil(Xr*10)/10+.001,.10),np.arange(np.floor(yr*10)/10,np.ceil(Yr*10)/10+.001,.10))
    ok=sh.contains_xy(reg,X,Y)
    P=np.stack([X,Y],axis=-1)
    H=h(P.reshape(-1,2)).reshape(ok.shape)
    dist=np.zeros_like(H)
    dist[ok]=arbol.query(P[ok])[0]
    regiones=dist>1.5
    with (D/(k+'_sin_apoyo.csv')).open('w',encoding='utf-8-sig',newline='') as archivo:
        salida=csv.writer(archivo,delimiter=';')
        salida.writerow(['x','y','distancia_terreno_exterior_m'])
        salida.writerows(np.round(np.column_stack((P[regiones],dist[regiones])),4))
    grupos,n=label(regiones)
    vacios=[]
    for g in range(1,n+1):
        sel=grupos==g
        if sel.sum()<5:continue
        ind=np.argmax(dist[sel])
        peor=P[sel][ind]
        near=np.linalg.norm(pts[:,:2]-peor,axis=1)<1.50
        hist=np.bincount(pts[near,3].astype(int),minlength=13)
        vacios.append(dict(zona=k,area_m2=num(sel.sum()*.01),x=num(peor[0]),y=num(peor[1]),
            distancia_clase2_exterior_m=num(dist[sel].max()),d_eje_m=num(eje.distance(sh.Point(peor))),
            s_eje_m=num(eje.project(sh.Point(peor))),n_total_150=int(sum(near)),n_suelo_150=int(hist[2]),
            n_vegetacion_150=int(sum(hist[3:6])),n_edificio_150=int(hist[6])))
    # Destaca reversos locales en perfiles radiales de 10 a 14 cm.
    # No registra como "punta" la mera pendiente monótona de la calle.
    A=np.zeros_like(H)
    for dx,dy in [(1,0),(0,1),(1,1),(1,-1)]:
        ha=np.roll(H,(dx,dy),(0,1));hb=np.roll(H,(-dx,-dy),(0,1))
        sel=ok&np.roll(ok,(dx,dy),(0,1))&np.roll(ok,(-dx,-dy),(0,1))
        sel[[0,-1]]=False;sel[:,[0,-1]]=False
        A=np.maximum(A,np.where(sel,np.maximum(np.minimum(H-ha,H-hb),np.minimum(ha-H,hb-H)),0))
    kmax=np.unravel_index(A.argmax(),A.shape)
    pmax=P[kmax]
    vacios.sort(key=lambda i:-i['area_m2'])
    informe=dict(area_aproximada_m2=num(reg.area),muestras_en_planta=int(ok.sum()),
        distancia_apoyo_de_suelo_en_planta=resumen(dist[ok]),area_d_mayor_150_m2=num(.01*sum(dist[ok]>1.5)),
        diferencia_absoluta_malla_clase2=resumen_ecos,
        distancia_apoyo_de_suelo_sobre_eje=resumen(da),
        maximo_reverso_m=num(A.max()),xy_reverso=pares(pmax),distancia_reverso_a_eje_m=num(eje.distance(sh.Point(pmax))))
    rev=A>.10
    informe['reversos_x_y_amplitud_sobre_010_m']=pares(np.column_stack((P[rev],A[rev])))
    dist_eje=sh.distance(eje,sh.points(q[:,:2]))
    zona_eje=dist_eje<=1.40
    informe['control_dentro_140_m_del_eje']=resumen(abs(error[zona_eje]))
    informe['control_dentro_140_m_del_eje']['supera_030_m']=int(sum(abs(error[zona_eje])>.30))
    return informe,vacios
def detalle_530(pts):
    a,b=np.array(volumenes[530][1][0][:2])
    tg=(b-a)/np.linalg.norm(b-a)
    nm=np.array([-tg[1],tg[0]])
    assert not sh.contains_xy(ed,*(a+.2*tg+nm*.01))
    ds=np.r_[np.arange(0,np.linalg.norm(b-a),.01),np.linalg.norm(b-a)]
    qs=a+ds[:,None]*tg
    forzados=[]
    serie={}
    for mm in [0,50,100,275,500]:
        serie['a_'+str(mm)+'mm']=h(qs+mm/1000*nm)
    for i,d in enumerate(ds):
        forzados.append(dict(d_m=num(d),x=num(qs[i,0]),y=num(qs[i,1]),**{k:num(900+v[i]) for k,v in serie.items()}))
    guardar_csv('Contacto_0530.csv',forzados)
    diferencia=serie['a_500mm']-serie['a_0mm']
    k=int(np.argmax(abs(diferencia)))
    vert=np.array([-4,20])
    delta=pts[:,:2]-vert
    ady=(np.max(abs(delta),axis=1)<=.5)&(np.abs(delta[:,0]-delta[:,1])<=.5)&(pts[:,3]==2)
    assert v[530].contains(sh.Point(vert))
    return dict(tramo='F0530-00-000',origen=pares(a),fin=pares(b),xyz_enterrado=pares([*vert,h(vert[None])[0]]),
        profundidad_tras_huella_m=num(v[530].boundary.distance(sh.Point(vert))),
        ecos_suelo_en_caras_incidentes=pares(pts[ady,:3]),
        d_mayor_diferencia_m=num(ds[k]),xy_local=pares(qs[k]),
        distancia_al_eje_m=num(s.distance(sh.Point(qs[k]))),s_eje_m=num(s.project(sh.Point(qs[k]))),
        cota_malla_frente_m=num(serie['a_0mm'][k]+900),
        cota_malla_050_m=num(serie['a_500mm'][k]+900),diferencia_m=num(diferencia[k]))
def main(carpeta):
    pts=leer_laz(carpeta)
    mask=(pts[:,3]==2)&~sh.contains_xy(ed,pts[:,0],pts[:,1])
    arbol=cKDTree(pts[mask,:2])
    meta=dict(sha256_suelo=sha(SUELO),sha256_huellas=sha(BASE/'Volumenes_Catastro.json'),
        sha256_ejes=sha(BASE/'Calles_OSM.json'),sha256_pnoa=sha(IGN/'PNOA_2023_07_25cm.jpg'),
        origen=[437250,4572050,900],huso='ETRS89 / UTM 30N',crs='EPSG:25830')
    meta['sha256_carcel']=sha(GEO/'control_pie_carcel.json')
    meta['sha256_mobiliario']=sha(D.parents[1]/'Referencias'/'mobiliario_trigo.json')
    meta['sha256_laz']={t['nombre']:t['sha256'] for t in leer(D.parent/'Teselas_2025.json')[:2]}
    franjas=[];zonas=[]
    for k in dom:
        informe,vacios=examinar_zona(k,pts,mask,arbol)
        fs=filas_fachada(k,arbol)
        informe['fragmentos']=len(fs)
        informe['muestras_frente']=sum(f['n'] for f in fs)
        informe['max_salto_por_cm_m']=max(f['salto_max_por_cm_m'] for f in fs)
        informe['max_delta_fachada_275_m']=max(abs(f['delta_exterior_fachada_m']) for f in fs)
        informe['incidencias_fachada']=[f['id'] for f in fs if abs(f['delta_exterior_fachada_m'])>.25 or f['salto_max_por_cm_m']>.02]
        meta[k]=informe
        franjas.extend(fs);zonas.extend(vacios)
    meta['contacto_0530']=detalle_530(pts)
    guardar_csv('Frentes.csv',franjas)
    guardar_csv('Lagunas.csv',zonas)
    guardar('Control.json',meta)
    guardar('Mascaras.json',{k:mapping(a) for k,a in dom.items()})
    fit=sh.contains_xy(sh.union_all([r.buffer(.35) for r in ambitos.values()]),pts[:,0],pts[:,1])
    extra=(np.linalg.norm(pts[:,:2]-[-4.5,20.0],axis=1)<1.6)
    with (D/'Observaciones.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,delimiter=';')
        out.writerow(['x','y','z_local','clase','clase2_exterior'])
        for i in np.flatnonzero(fit|extra):
            out.writerow([*np.round(pts[i,:3],3),int(pts[i,3]),int(mask[i])])
    print(json.dumps(meta,ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('carpeta',type=Path)
    main(p.parse_args().carpeta)
