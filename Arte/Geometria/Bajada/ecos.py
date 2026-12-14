"""Contraste independiente de rasante en la Bajada de San Esteban.
Entrada, las dos teselas PNOA LAZ de 2025 437-4572 y 437-4573.
Esta comprobación no usa la malla interpolada ni edita suelo o geometrías.
"""
from pathlib import Path
import numpy as np, laspy,sys,json,hashlib,csv,math
from shapely import LineString,Point
from collections import Counter
base=Path(__file__).parent.resolve()
src=base.parents[2]/'BaseOriginal'/'Base_Sepulveda'/'Calles_OSM.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
raw=json.loads(src.read_text(encoding="utf-8"))
axes={int(r[-1]):LineString(r[2]) for r in raw}
via=axes[1080409812];entrada=axes[1080409811];salida=axes[292739245];alto=axes[35913295]
assert entrada.coords[-1]==via.coords[0] and salida.coords[0]==via.coords[-1] and len(via.coords)==2
cruce=via.intersection(alto)
assert cruce.geom_type=='Point'
E=np.asarray(via.coords[0]);F=np.asarray(via.coords[-1])
L=via.length;T=(F-E)/L;N=np.array([T[1],-T[0]])
def recorte(p):
    tablas=[]
    with laspy.open(p)as f:
        for a in f.chunk_iterator(200000):
            x=np.asarray(a.x)-437250;y=np.asarray(a.y)-4572050
            ok=(abs(x-E[0])<25)&(abs(y-E[1])<25)
            if not np.any(ok):continue
            u=x[ok];v=y[ok];w=np.asarray(a.z)[ok]-900
            tablas.append(np.column_stack([u,v,w,a.classification[ok],a.withheld[ok],a.return_number[ok],a.number_of_returns[ok],a.point_source_id[ok]]))
    return np.concatenate(tablas) if tablas else np.empty((0,8))
def describir(v):
    if not len(v):return None
    return np.round(np.percentile(v,[0,50,100]),5).tolist()
def informe(u):
    return {'n':int(len(u)),
            'clase':dict(sorted(Counter(int(i) for i in u[:,3]).items())),
            'Z_local':describir(u[:,2]),'Z_suelo':describir(u[u[:,3]==2,2]),
            'retornos_no_primeros':int(np.sum(u[:,5]>1)),
            'pasadas':dict(sorted(Counter(int(i)for i in u[:,7]).items()))}
files=[Path(t) for t in sys.argv[1:]]
assert len(files)==2
A=np.vstack([recorte(p)for p in files]);q=A[:,:2]-E
s=q@T;d=q@N
ok=(A[:,3]!=7)&(A[:,4]==0)
eje=(s>=0)&(s<=L)
def rec(x):
    return np.round(x,4).tolist()
def tramos():
    # Porciones de cada una de las líneas originales, con abscisa común al túnel.
    pares=([(entrada,max(0,entrada.length-8),entrada.length,-entrada.length,'1080409811'),
            (via,0,via.length,0,'1080409812'),(salida,0,min(salida.length,10),via.length,'292739245')])
    for lin,ini,fin,off,clave in pares:
        v=np.unique(np.r_[ini,np.arange(math.ceil(ini*2)*.5,fin,.5),fin])
        for a,b in zip(v,v[1:]):
            p=np.array(lin.interpolate(a).coords[0]);q=np.array(lin.interpolate(b).coords[0])
            t=(q-p)/np.linalg.norm(q-p);n=np.array([t[1],-t[0]])
            u=(A[:,:2]-p)@t;w=(A[:,:2]-p)@n
            dentro=(u>=0)&(u<np.linalg.norm(q-p))&(abs(w)<1.)&ok
            vv=A[dentro];v0=vv[vv[:,3]==2]
            yield [clave,round(a+off,4),round(b+off,4),*rec((p+q)*.5),len(vv),len(v0),*(describir(vv[:,2]) or ['']*3),*(describir(v0[:,2]) or ['']*3)]
campos='eje_OSM|inicio_m|fin_m|x_medio|y_medio|retornos|suelo_clase_2|Zmin|Zmediana|Zmax|suelo_min|suelo_mediana|suelo_max'
with (base/'Bandas.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f,delimiter=';');w.writerow(campos.split('|'));w.writerows(tramos())
informe_base={'fuente':'Vista de prueba sobre el túnel 1080409812 en Calles_OSM.json y todos los retornos de las dos teselas del vuelo. Coordenadas locales en m, alturas sobre 900 m. Orden de percentiles mínimo, mediana, máximo.',
'credito':'© OpenStreetMap contributors, ODbL 1.0. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',
'sha256_ejes':sha(src),'sha256_LAZ':[sha(p)for p in files],'longitud_tunel_en_eje_m':round(L,4),
'cruce_en_planta_con_Los_Fueros':{'via':35913295,'a_desde_inicio_m':round(via.project(cruce),4),'xy':rec(np.array(cruce.coords[0]))},
'alcance':'Bandas laterales de 0,5, 1 y 1,5 m a cada lado del eje. Se mantienen aparte los puntos marcados para excluir o de clase 7. El cruce en planta no implica que ambas vías se conecten.',
'franjas':{},'control_superior':{}}
for m in [.50,1.,1.5]:
    in_eje=eje&(abs(d)<m)
    informe_base['franjas'][str(m)]={'validos':informe(A[in_eje&ok]),'excluidos':informe(A[in_eje&~ok])}
at=alto.project(cruce)
# Ajustar el plano de rodadura de la vía superior en la banda central, fuera del eje inferior.
# La longitud 10+10 y la semi-anchura 1 m son bandas de observación.
proy=np.array([alto.project(Point(p))for p in A[:,:2]])
sep=np.array([alto.distance(Point(p))for p in A[:,:2]])
apoyos=ok&(A[:,3]==2)&(abs(proy-at)<10)&(abs(d)>1.5)&(sep<1.)
c=np.array(cruce.coords[0]);X=np.c_[np.ones(len(A)),A[:,:2]-c]
use=apoyos.copy()
for _ in range(5):
    beta=np.linalg.lstsq(X[use],A[use,2],rcond=None)[0]
    desvio=A[:,2]-X@beta
    use=apoyos&(abs(desvio)<.25)
cruce_xy=eje&(abs(d)<1.)&(sep<1.5)
r_in=cruce_xy&ok
franja=ok&eje&(abs(d)<1.)
informe_base['control_superior']={'referencia':'Plano robusto Z=b0+b1(X−Xcruce)+b2(Y−Ycruce) sobre retornos de suelo de Los Fueros a menos de 1 m de su eje y hasta 10 m de abscisa a ambos lados. Fuera de la franja de 1,5 m del eje del túnel. Se ajusta cinco veces, excluyendo residuos sobre 0,25 m.',
    'ecos_disponibles':int(apoyos.sum()),'ecos_usados':int(use.sum()),'coeficientes':np.round(beta,6).tolist(),
    'residuo_suelo_interno_p95':round(float(np.percentile(abs(desvio[use]),95)),5),
    'cruce':'Hasta 1 m a cada lado del eje del túnel y 1,5 m a ambos lados del de Los Fueros.',
    'en_cruce':informe(A[r_in]),'excluidos_cruce':informe(A[cruce_xy&~ok]),
    'delta_Z_cruce_a_plano':describir(desvio[r_in]),'delta_Z_valido_a_plano_tunel_1m':describir(desvio[franja]),
    'retornos_un_metro_bajo_plano_en_cruce':int(np.sum(desvio[r_in]<-1.)),
    'retornos_un_metro_bajo_plano_en_tunel_1m':int(np.sum(desvio[franja]<-1.))}
informe_base['limite']='Se comprueba si el vuelo muestra una segunda superficie en el cruce. Las marcas de inicio y final son vértices de eje. La detección de suelo en planta no verifica el intradós, las bocas ni el nivel peatonal. Esta prueba no abre el paso.'
(base/'control_ecos.json').write_text(json.dumps(informe_base,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(informe_base['control_superior'])
