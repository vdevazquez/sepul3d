"""Poses para la lectura comparativa y controles geométricos. No se incluyen puntos de la prensa."""
import sys
sys.dont_write_bytecode=True
from nube import *
from scipy.spatial.transform import Rotation
from math import atan2,degrees,tan,radians,hypot
def vista(eye,obj,w=1280,h=720,fovy=56.,texto=''):
    dx,dy,dz=np.subtract(obj,eye)
    return dict(pose=[*map(float,eye),-atan2(dx,dy),atan2(dz,hypot(dx,dy)),0.],
                focal_px=h*.5/tan(radians(fovy*.5)),tamano_px=[w,h],descripcion=texto)
def camaras():
    F05=leer(base.parents[1]/'Trigo/Firme/Optica.json')['nominal']
    v={}
    v['F05']=dict(pose=F05['pose'],focal_px=F05['focal_px'],tamano_px=[1280,721],descripcion='Ajuste de los huecos en la foto de Rastrojo, 11/10/2025.')
    # Solo se retienen la estimación tridimensional y los errores de conjunto del contraste externo.
    v['Septiembre']=dict(pose=[23.6178912618,-31.7148528865,79.7757532682,-2.3876540406,-.001576674,-.0054302829],focal_px=427.2415651069,
        tamano_px=[600,450],descripcion='Pose estimada desde el borde opuesto, por encima de la vista peatonal. No representa una posición medida.',
        contraste=dict(anclajes_de_fachada=21,anclajes_de_cumbrera=2,mediana_p95_max_21_px=[1.107,2.575,2.824],
                       centros_cubierta_fuera_de_ajuste=5,mediana_p95_max_5_px=[1.770,5.052,5.410]))
    X,Y=v['Septiembre']['pose'][:2]
    v['Acera']=vista([X,Y,piso(X,Y)+1.65],xyz(7.3,.42,81.9),texto='Mismo punto en planta, cámara de juego a 1,65 m apuntando al edificio.')
    t=leer(base.parents[1]/'Geometria/Castillo_ensayo.json')['torreones'][0]
    v['Torre']=vista([*t['XY_centro'],t['z_p98_interior_m']+1.65],xyz(7.3,1.2,84.6),texto='Vista hipotética sobre el eje del torreón sur, 1,65 m sobre su P98 interior. No implica acceso real.')
    v['Aerea']=vista(xyz(12.4,-5.15,99.1),xyz(7.31,3.12,86.3),fovy=43.,texto='Punto de estudio en el aire a 99,10 m de Z local. Apertura vertical 43°.')
    for d in v.values():
        X,Y,Z=d['pose'][:3]
        d['distancia_al_frente_m']=round(float(-svz(X,Y,Z)[1]),4)
        d['altura_sobre_suelo_m']=round(float(Z-piso(X,Y)),4)
    return v
if __name__=='__main__':
    (base/'Camaras.json').write_text(json.dumps(camaras(),ensure_ascii=False,indent=2)+'\n')
