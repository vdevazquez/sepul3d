"""Estudio local de las cuatro bandas del escarpe de la Barbacana."""
from pathlib import Path
import argparse, csv, hashlib, json
import numpy as np
from scipy.optimize import least_squares
from shapely import LineString, Polygon
import laspy

DIR = Path(__file__).resolve().parent
BASE = DIR.parents[2] / 'BaseOriginal' / 'Base_Sepulveda'
O = np.array([23.75,26.75])
T = np.array([9.50,51.75])-O
T /= np.linalg.norm(T)
N = np.array([-T[1],T[0]])
CREDITO = ('Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. '
           '© Junta de Castilla y León · ITACyL. Cartografía gratuita en www.jcyl.es. '
           'Ejes © OpenStreetMap contributors ODbL 1.0. Dirección General del Catastro.')
NIVELES=('pie','arranque','coronacion','banda')
def leer(p):
    return json.loads(p.read_text(encoding='utf-8'))
def guardar(nombre,datos):
    (DIR/nombre).write_text(json.dumps(datos,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def xyz(u,w,h):
    return np.round([*(O+T*u+N*w),h],3).tolist()
def distancias(x):
    return np.round(np.percentile(x,[0,5,50,95,100]),3).tolist()
def clasificar(c):
    return {str(k):int((c==k).sum()) for k in np.unique(c)}
def med(x):
    return float(np.median(x))
def re(x):
    return round(float(x),3)
def cargar(ruta):
    ficha=leer(DIR.parent/'Teselas_2025.json')[0]
    with ruta.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==ficha['sha256']
    nube=laspy.read(ruta)
    x,y,z=np.asarray(nube.x)-437250,np.asarray(nube.y)-4572050,np.asarray(nube.z)-900
    c=np.asarray(nube.classification)
    ok=(x>=-4)&(x<=42)&(y>=15)&(y<=76)&(~np.asarray(nube.withheld,dtype=bool))
    r,ir=[np.asarray(nube[k])[ok].astype(float) for k in ['red','nir']]
    ndvi=(ir-r)/(ir+r)
    x,y,z,c=x[ok],y[ok],z[ok],c[ok]
    angulo=np.asarray(nube.scan_angle)[ok]*.006
    tirada=np.asarray(nube.point_source_id)[ok]
    return x,y,z,c,ndvi,angulo,tirada

def calcular(ruta):
    x,y,z,c,ndvi,angulo,tirada=cargar(ruta)
    U=T[0]*(x-O[0])+T[1]*(y-O[1])
    W=N[0]*(x-O[0])+N[1]*(y-O[1])
    calles={k:LineString(r) for _,_,r,_,_,k in leer(BASE/'Calles_OSM.json')}
    via=calles['32451172']
    hasta_barbacana=calles['292739224'].length+calles['32451203'].length
    catastro=leer(BASE/'Volumenes_Catastro.json')
    edificios=[Polygon(r[0],r[1:]) for plantas,r in catastro]
    huella=catastro[585][1][0]
    limites=(np.asarray(huella)-O)@T
    inicio_norte=float(limites.min())
    fin_uso=21.5
    i_franja=(U>=0)&(U<29)&(W>=-6.25)&(W<=3.5)
    arbol=(x>=5)&(x<=10)&(y>43)&(y<47)&(z>=89)
    def zona(f):
        return dict(n=int(f.sum()),clases=clasificar(c[f]),ndvi=distancias(ndvi[f]),z=distancias(z[f]))
    # Ventana ancha de control, independiente de la clase automática.
    # El plano se estima con pérdida robusta en los puntos intermedios.
    cara=(abs(W)<1.50)&(z>=80.40)&(z<85.80)
    def ajustar(a,b):
        f=cara&(U>=a)&(U<b)
        A=np.column_stack([np.ones(f.sum()),U[f]-11.25,z[f]-83.2])
        V=least_squares(lambda v:A@v-W[f],np.zeros(3),loss='soft_l1',f_scale=.1).x
        residuo=np.abs(A@V-W[f])
        retorno=zona(f)
        retorno.update(u_m=[re(a),re(b)],coeficientes=np.round(V,7).tolist(),
            desviacion_abs_m=distancias(residuo),bajo_025_m=int((residuo<=.25).sum()),
            angulo_del_frente_con_vertical_grados=re(np.degrees(np.arctan(abs(V[2])))))
        return V,retorno
    v,principal=ajustar(0,inicio_norte)
    vn,norte=ajustar(inicio_norte,29)
    def frente(u,h):
        p=v if u<inicio_norte else vn
        return float(p@[1,u-11.25,h-83.2])
    piso=(W>.85)&(W<=3)&(z>85.80)&(z<86.40)
    franja=(W>-.35)&(W<1.20)&(z>87.70)&(z<88.30)
    def proyectar(u):
        corte=LineString([xyz(u,-12,0)[:2],xyz(u,0,0)[:2]])
        centro=corte.intersection(via)
        assert centro.geom_type=='Point'
        return float(via.project(centro)),float(centro.distance(corte.boundary.geoms[1]))
    secciones=[]
    controles=[]
    for u in np.arange(.5,29,1):
        s,r=proyectar(u)
        mascara=(np.abs(U-u)<=1.10)&i_franja
        eje=mascara&(np.abs(W+r)<.75)&(c==2)
        ze=med(z[eje])
        # Conservamos el último apoyo bajo, antes de la oclusión o de la subida.
        # Tres retornos de suelo con mayor W, con respecto al eje local.
        suelo=mascara&(W> -3)&(W<0)&(np.abs(z-ze)<=.44)&(c==2)
        ids=np.flatnonzero(suelo)[np.argsort(W[suelo])[-3:]]
        assert len(ids)==3
        wp,hp=med(W[ids]),med(z[ids])
        # Primer conjunto de retornos en la banda del plano casi vertical.
        bajo=mascara&(np.abs(W-frente(u,79))<.29)&(z>=ze+.65)&(z<80.60)
        ia=np.flatnonzero(bajo)[np.argsort(z[bajo])[:3]]
        assert len(ia)>=2
        ha=med(z[ia])
        wa=frente(u,ha)
        # Cota estabilizada del plano alto y aparente franja estrecha superior.
        alto=mascara&piso
        hb=mascara&franja
        assert alto.sum()>=3 and hb.sum()>=2
        hc=med(z[alto])
        wc=frente(u,hc)
        ht=med(z[hb])
        wt=med(W[hb])
        cuerpo=mascara&cara
        dispersa=max(np.ptp(W[ids]),np.max(abs(U[ids]-u)))
        confianza=dict(pie=('media' if dispersa<.84 and np.ptp(z[ids])<.17 else 'baja'),
                        arranque='baja',
                        coronacion=('alta' if cuerpo.sum()>=6 and alto.sum()>=8 and
                          np.ptp(np.percentile(z[alto],[10,90]))<.13 else 'media'),
                        banda=('media' if hb.sum()>=4 and np.ptp(z[hb])<.25 else 'baja'))
        # Bandas para inspección, sin interpretación como intervalos estadísticos.
        def intervalos(w0,w1,h0,h1,n):
            return dict(w_m=[re(w0-.25),re(w1+.25)],z_local_m=[re(h0-.10),re(h1+.10)],n=int(n))
        limites_locales=dict(
           pie=intervalos(W[ids].min(),wa,z[ids].min(),z[ids].max(),len(ids)),
           arranque=intervalos(wa-.29,wa+.29,hp,80.60,len(ia)),
           coronacion=intervalos(wc-.20,wc+.20,z[alto].min(),z[alto].max(),alto.sum()),
           banda=intervalos(W[hb].min(),W[hb].max(),z[hb].min(),z[hb].max(),hb.sum()))
        puntos=dict(pie=xyz(u,wp,hp),arranque=xyz(u,wa,ha),coronacion=xyz(u,wc,hc),banda=xyz(u,wt,ht))
        assert wp<wa and wc<wt and hp<ha<hc<ht
        secciones.append(dict(u=re(u),s=re(s),s_inicio=re(s+hasta_barbacana),integrar=bool(u<=fin_uso),
            eje=xyz(u,-r,ze),**puntos,confianza=confianza,intervalos=limites_locales,
            retornos_eje=int(eje.sum()),retornos_cara=int(cuerpo.sum()),suelo_en_plano_alto=int((alto&(c==2)).sum())))
        controles.append((u,re(s),re(900+ze),re(900+hp),re(900+ha),re(900+hc),re(900+ht),
                         re(hc-ze),re(wp+r),re(wc+r),int(cuerpo.sum()),int(alto.sum()),int(hb.sum()),int(u<=fin_uso)))
    # El primer cruce con Parte_0585 impide prolongar la superficie hacia el norte.
    # Probamos todas las caras propuestas, incluidos los dos hombros de apoyo.
    min_dist=float('inf')
    permitidas=[s for s in secciones if s['integrar']]
    for a,b in zip(permitidas,permitidas[1:]):
        p=Polygon([a['pie'][:2],b['pie'][:2],b['banda'][:2],a['banda'][:2]])
        assert p.is_valid
        min_dist=min(min_dist,p.distance(edificios[585]))
        assert not any(e.intersects(p) for e in edificios)
    principal_franja=(U>=0)&(U<inicio_norte)
    informe=dict(tesela=leer(DIR.parent/'Teselas_2025.json')[0]['nombre'],
        por_orden=['mínimo','p05','mediana','p95','máximo'],
        pasadas=np.unique(tirada[i_franja]).tolist(),angulo_escaneo_grados=distancias(angulo[i_franja]),
        recorte=zona(i_franja),frente=principal,frente_norte=norte,
        banda_alta=zona(principal_franja&franja),plano_alto=zona(principal_franja&piso),
        copa_referencia=zona(arbol),secciones=len(secciones),integrables=len(permitidas),
        distancia_minima_0585_m=re(min_dist),cruces_con_catastro_en_tramo_integrable=0,
        desnivel_eje_coronacion_m=distancias([i['coronacion'][2]-i['eje'][2] for i in permitidas]),
        dist_eje_pie_m=distancias([np.linalg.norm(np.subtract(i['pie'][:2],i['eje'][:2])) for i in permitidas]))
    json_borde=dict(version=1,crs='EPSG:25830',orden='X este, Y norte, Z cota en metros locales',
        origen=[437250,4572050,900],O_local=O.tolist(),T=np.round(T,9).tolist(),N=np.round(N,9).tolist(),
        u='Distancia proyectada sobre T desde O, en metros. W crece hacia el plano alto al oeste.',
        s='Distancia XY sobre OSM 32451172 desde su primer vértice, en metros.',
        s_inicio='Distancia XY sobre el recorrido desde Plaza del Trigo, en metros.',
        modelo='Hipótesis geométrica revisable. Sin atribución de material ni función estructural.',
        aplicar='Unir únicamente pares consecutivos con integrar=true. Usar banda como referencia sin cerrar volumen.',
        solape_norte=dict(id='Parte_0585',huella_local=huella,intervalo_u_m=[re(inicio_norte),re(limites.max())],
            ultimo_u_integrable=fin_uso,distancia_minima_m=re(min_dist),
            aviso='Desde la sección u=22,5 m inclusive, conservar solo como control.'),
        credito=CREDITO,secciones=secciones)
    guardar('roturas.json',json_borde)
    guardar('Control.json',informe)
    with (DIR/'Secciones.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,delimiter=';')
        out.writerow('u_m s_m cota_eje cota_pie cota_arranque cota_coronacion cota_banda desnivel_eje_coronacion_m distancia_eje_pie_m distancia_eje_coronacion_m n_cara n_alto n_banda integrar'.split())
        out.writerows(controles)
    with (DIR/'Observaciones.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,delimiter=';')
        out.writerow('u_m w_m z_local_m clase ndvi'.split())
        for i in np.flatnonzero(i_franja):
            out.writerow([re(U[i]),re(W[i]),re(z[i]),int(c[i]),re(ndvi[i])])
    print(json.dumps(informe,ensure_ascii=False))
if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('laz',type=Path)
    calcular(arg.parse_args().laz)
