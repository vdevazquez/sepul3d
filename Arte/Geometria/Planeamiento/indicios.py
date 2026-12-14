"""Observaciones exploratorias en dos fotos de Wikimedia con licencia CC BY-SA 4.0.
No lee imágenes, no aplica texturas, no produce elementos 3D. Las marcas son
lecturas manuales en la versión y resolución que se indican. Exige NumPy y SciPy.
"""
from pathlib import Path
import math,json
import numpy as np
from scipy.spatial.transform import Rotation
out=Path(__file__).resolve().parent
geom=out.parent
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
car=read(geom/'control_carcel.json')
azo=read(geom/'control_restitucion.json')
base=read(geom.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')

def frame(a,b):
    a0=np.r_[a,0.]
    e=np.r_[b-a,0.]
    w=np.linalg.norm(e)
    t=e/w
    n=np.r_[t[1],-t[0],0.]
    return a0,t,n,w

def intercept(pixel,origin,direction,system,d):
    a,t,n,w=system
    scale=((a-origin)@n+d)/(direction@n)
    assert scale>0
    q=origin+scale*direction
    return np.r_[(q-a)@t,q[2],q[0],q[1]]

def ray_car(pixel,k,system,d):
    case=car['variantes'][k]
    x,y,z,az,el,bank=case['pose']
    f=case['focal_px']
    r=np.array([(pixel[0]-640)/f,1.,(480-pixel[1])/f])
    direction=Rotation.from_euler('ZYX',[az,bank,el]).as_matrix()@r
    return intercept(pixel,np.r_[x,y,z],direction,system,d)

def ray_azo(pixel,k,system,d):
    x,y,z,f,th,v=azo['camara_local_xyz_fpx_azimutrad_centrov_px']
    axis=np.r_[math.cos(th),math.sin(th),0]
    side=np.r_[axis[1],-axis[0],0]
    r=axis+(pixel[0]-480)/f*side+np.r_[0,0,(v-pixel[1])/f]
    return intercept(pixel,np.r_[x,y,z],r,system,d)

def sensitivity(frame,ray,lo,hi,err,depths,poses):
    mid=(lo+hi)*.5
    main=ray(mid,1,frame,depths[1])
    points=[]
    for d in depths:
        for i in poses:
            for px in (-err,err):
                for py in (-err,err):
                    a=ray(lo+np.r_[px,-py],i,frame,d)
                    b=ray(hi+np.r_[-px,py],i,frame,d)
                    q=ray(mid+np.r_[px,py],i,frame,d)
                    points.append(np.r_[q,np.abs((b-a)[:2])])
    obs=np.array(points)
    names=['centro_abscisa_m','centro_Z_local_m','centro_X_m','centro_Y_m','anchura_aparente_m','altura_aparente_m']
    return {'versiones_camara':poses,'control_px':[lo.tolist(),hi.tolist()],
            'desplazamiento_px':err,'profundidades_m':depths,
            'origen_abscisa_xy_m':frame[0][:2].tolist(),'longitud_frente_m':round(float(frame[3]),5),
            'abscisa_crece_hacia':(frame[0]+frame[1]*frame[3])[:2].round(5).tolist(),
            'centro_caso_medio_s_z_x_y_m':main.round(4).tolist(),
            'sensibilidad_min_max':{key:[round(float(v.min()),4),round(float(v.max()),4)] for key,v in zip(names,obs.T)}}

A,B=np.array(car['control_xy_por_indice'])[3:5]
P,Q=np.array(base[591][1][0])[[0,4]]
solar=sensitivity(frame(A,B),ray_car,np.array([1026.,445.]),np.array([1045.,421.]),3,[.045,.16,.28],[0,1,2])
stone=sensitivity(frame(P,Q),ray_azo,np.array([609.,396.]),np.array([694.,381.]),4,[.0,.10,.20],[1])
record={
'alcance':'Indicios para buscar dos elementos en campo. La incertidumbre de la óptica, la restitución y los planos de fondo impide usar las coordenadas como emplazamientos medidos.',
'metodo':'Intersección de rayos de las cámaras existentes con tres planos paralelos a fachada. El rectángulo aparente se reduce y amplía según la tolerancia y su centro se desplaza en cuatro sentidos. Los extremos no son intervalos de confianza. Ningún plano del PECH sirve de base métrica.',
'reloj_sol':{'fuente':'Benjamín Núñez González, 02/07/2016, Wikimedia Commons, versión 1280 × 960. CC BY-SA 4.0. Véase Referencias/Fotografias.csv y la toma de Cárcel.',
    'frente':'F0542-00-031, encuentro con F0542-00-030',
    'lectura':'Pieza clara sobre la puerta de la antigua cárcel, junto a la esquina derecha y debajo del canalón. Coincidencia probable con el reloj de sol cuya conservación fue autorizada el 21 de noviembre de 2025.',
    'contraste':'La pieza se lee en unos 19 por 24 píxeles. La geometría del ángulo y del vuelo del bloque es incierta. En la toma de 2016 no se atribuye una forma de gnomon.',
    'contraste_2026':'Las fichas RS2, RS5 y RS6 de Fuentes.csv identifican el reloj en la esquina. La memoria RS26 confirma reposición del gnomon el 13/01/2026, 40 cm de parte saliente y 131° respecto al anclaje de 12 cm. La lectura óptica se refiere exclusivamente a la imagen anterior CT16. Las imágenes de 2018 y 2026 distinguen cifras arábigas en el borde inferior pese a la referencia textual a números romanos.',
    **solar},
'resalte':{'fuente':'Jl FilpoC, 18/02/2025, Wikimedia Commons, azogue2025.jpg, 960 × 1280, CC BY-SA 4.0. Véase Referencias/Fotografias.csv.',
    'frente':'F0591-00-004, a la derecha al mirar desde la Plaza hacia el Museo',
    'lectura':'Resalte pétreo inmediatamente sobre el farol. La descripción de los dos salmeres en la memoria del PECH orienta la observación. Identificación del resalte con uno de ellos sin demostrar.',
    'contraste':'Falta comprobar el retorno del resalte al interior y la piedra del apoyo opuesto. La vista no permite cerrar un arco en esa posición.',
    **stone},
'licencia_lecturas':'CC BY-SA 4.0. https://creativecommons.org/licenses/by-sa/4.0/. Observaciones originales sobre las fotografías citadas. Geometría de referencia DGC sin carácter oficial y PNOA 2025, IGN e ITACyL.'}
(out/'Indicios.json').write_text(json.dumps(record,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(solar,stone)
