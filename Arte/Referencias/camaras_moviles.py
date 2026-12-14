"""Fotogramas de control de los bancos. Cámara libre con una parte de los bancos en ajuste y otra en control."""
from lectura_moviles import *
from shapely import contains,distance
from shapely.geometry import Polygon,Point
from pathlib import Path
import numpy as np
base=Path(sys.argv[1])if len(sys.argv)>1 else raiz.parents[1]/'BaseOriginal'
d=leer(raiz/'Lectura_moviles.json')
pol=[Polygon(j[1][0],j[1][1:]) for j in leer(base/'Base_Sepulveda/Volumenes_Catastro.json')]
def distancia(p):
    x,y,z=p[:3]
    q=Point(x,y)
    return dict(dentro_DGC=np.where(contains(pol,q))[0].tolist(),distancia_dgc_m=round(min(distance(pol,q)),4),altura_ojos_m=round(z-piso(x,y),4))
norte=[dict(focal_px=k['focal_px'],pose=k['pose'],**distancia(k['pose'])) for k in d['norte']['poses']]
ref=leer(geom/'Castillo_ensayo.json')['fachada']
a=np.array(ref['inicio']);b=np.array(ref['fin']);t=(b-a)/np.linalg.norm(b-a);n=np.array([t[1],-t[0]])
def B(x,y,z):
    return [*(a+t*x+n*y),ref['z_local_m']+z]
# Alzado del Regidor y esquina izquierda, condición muy débil de profundidad si no se añaden muebles.
pts=np.array([B(0,.15,8.9),B(9.94,.15,8.9),B(.05,.1,.19),B(9.9,.14,.12),
 B(4.723,.04,.63),B(6.6,.04,.63),B(4.72,.05,3.14),B(6.6,.05,3.14),
 B(-.247,.68,4.14),B(10.08,.68,4.14),B(-.243,.61,5.32),B(10.08,.61,5.32),
 B(5.5,.04,9.89),B(2.65,.03,5.81),B(8.42,.03,5.81),B(2.65,.02,8.13),B(8.43,.02,8.13),
 B(5.5,.24,7.47),[39.53,-28.32,86.24],[39.53,-28.32,77.92]])
uv=np.array([(287,570),(746,537),(290,1003),(747,1005),(490,977),(577,976),(490,850),(574,847),
 (275,807),(744,791),(275,754),(744,732),(536,491),(403,716),(664,699),(402,599),(664,576),(537,625),(36,664),(34,1013)])
bs=np.array([q['asiento_xyz_m']for q in d['bancos'][:3]])
refs=np.array([(803,999),(747,1029),(600,1093)])
def foto(p,co):return proyectar(p[:6],co,p[6],[480,621])
salida=[]
for k in range(3):
    libres=[i for i in [0,1,2]if i!=k]
    def f(p):
        return np.r_[(foto(p,pts)-uv).ravel(),(p[2]-80.95)*10.,((foto(p,bs)-refs)[libres]*.5).ravel()]
    res=least_squares(f,[73,-19,80.8,1.42,.29,0,1240],loss='soft_l1',f_scale=3.)
    p=res.x
    salida.append(dict(omitido='E'+str(k+1),focal_px=round(p[6],4),pose=p[:6].round(8).tolist(),**distancia(p),
        control_mediana_max_px=np.percentile(np.linalg.norm(foto(p,pts)-uv,axis=1),[50,100]).round(3).tolist(),
        asientos_xy_px=foto(p,bs).round(2).tolist(),error_omitido_px=round(np.linalg.norm(foto(p,bs)[k]-refs[k]),3)))
out=dict(norte=norte,castillo=salida,castillo_puntos_xyz_m=pts.round(6).tolist(),castillo_puntos_px=uv.tolist(),castillo_asientos_px=refs.tolist(),
    criterio='En norte.jpg solo es exterior a Catastro la variante de foco menor. En castillo.jpg se conserva la cámara con apoyo de los dos bancos próximos y control independiente del tercero al fondo. Las vistas son de contraste, sin garantía de posición real. Sin modelar distorsión ni conocer recorte.')
(raiz/'Camaras_moviles.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(norte[0],salida[0])
