"""Correspondencia con el juego, el viario OSM y la vista V21."""
import sys,json,math
sys.dont_write_bytecode=True
from cubierta import *
def generar():
    vistas={}
    juego=leer(raiz.parents[2]/'Pruebas/Web/Origen/AN4/rayos.json')
    for nombre,j in [('Entrada',0),('Arranque',2)]:
        v=juego['series'][j];d=v['camara']
        w,h=v['anchura'],v['altura']
        vistas[nombre]=dict(pose=[*d['position'],d['z'],-d['yaw'],-d['pitch'],0.],tamano_px=[w,h],
           focal_px=h/2/math.tan(math.radians(28)),fuente='Pruebas/Web/Origen/AN4/rayos.json',serie=j)
    orto=leer(raiz/'V21.json')
    vistas['Valle']={k:orto[k]for k in ['pose','tamano_px','focal_px']}
    vias=leer(raiz.parents[2]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
    eje=LineString(next(t[2]for t in vias if t[-1]=='35913295'))
    terreno=soporte()
    for nombre,x,y,z,objetivo,fov in [
       ('Esquina',-20,-42,1.65,[-34.,-44.5,82.8],54.),
       ('Balcones',-35,-48,1.65,[-42.7,-48.9,82.8],67.),
       ('DosAlas',-66,-59,1.65,[-79,-56,78.2],55.),
       ('Regreso',-59,-57,1.65,[-36,-46.2,82.2],51.),
       ('Remates',-39,-83,107.0,[-54,-44,86.2],51.),
       ('Frente',-34,-75,82.9,[-42,-46,82.8],40.)]:
        datum={}
        if z<3:
            t=eje.project(Point(x,y))
            x,y=eje.interpolate(t).coords[0]
            datum=dict(OSM='35913295',abscisa_m=red(t),altura_sobre_suelo_m=z)
            z+=float(corte_vertical(terreno,np.array([[x,y]]))[0])
            assert math.isfinite(z)
        dx,dy,dz=np.array(objetivo)-[x,y,z]
        vistas[nombre]=dict(pose=[x,y,z,-math.atan2(dx,dy),math.atan2(dz,math.hypot(dx,dy)),0.],
           focal_px=360/math.tan(math.radians(fov*.5)),tamano_px=[1280,720],**datum)
    return vistas
if __name__=='__main__':
    (raiz/'Camaras.json').write_text(json.dumps(generar(),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
