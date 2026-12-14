"""Contraste angular de las copas con la posición de marcha. No se rasterizan fotos de terceros."""
import sys
import numpy as np
from scipy.spatial import cKDTree
from shapely import contains_xy
from shapely.geometry import Polygon
from estratos import R,B,M,Nube,leer,save,oculta,resumen
from medicion import areas
def proyectar(p,t):
    f=288/np.tan(np.deg2rad(28))
    x,y,z,yaw,pitch=t
    u,v,h=(p-[x,y,z]).T
    derecha=u*np.cos(yaw)-v*np.sin(yaw)
    frente=u*np.sin(yaw)+v*np.cos(yaw)
    arriba=h*np.cos(pitch)-frente*np.sin(pitch)
    profundidad=frente*np.cos(pitch)+h*np.sin(pitch)
    return np.column_stack((512+f*derecha/profundidad,288-f*arriba/profundidad,profundidad))
def verificar(original,borde,pose):
    err=[]
    for i,z,x,y,c in original['muestras']:
        a,b=np.array(borde['posiciones'][i:i+2])
        n,m=np.array(borde['direcciones'][i:i+2])
        u,v=(a+b+.241*(n+m))*.5
        h=np.mean(borde['alto'][i:i+2])+z
        X,Y,Z=proyectar(np.array([[u,v,h]]),pose)[0]
        err.append(max(abs(X-x),abs(Y-1.-y)))
    return np.asarray(err)
def angular(w):
    datos=leer('Copas/Curva/Prueba_Three.json')
    g=leer('Formas.json')['Cierre']
    controles=[];lista=[]
    apoyos=np.array(leer('Copas/Curva/Ramaje.json')['copas'])[:,:3]
    for toma in datos['tomadas']:
        if toma['id']not in ['PI18','PI22','PI26']or toma['modo']!='sin':continue
        pos=np.asarray(toma['pose'])
        controles.extend(verificar(toma,g,pos))
        zonas={}
        for clave,k in [('primeros',oculta(w)),('todos',oculta(w,False)),('anclas',None)]:
            p=w.v[k,:3]if k is not None else apoyos
            coords=proyectar(p,pos)
            x,y,z=coords.T
            a=(z>.2)&(x>=0)&(x<1024)&(y>=0)&(y<576)
            d=dict(en_pantalla=int(a.sum()))
            for nombre in ['abside','torre']:
                pol=Polygon(areas[toma['id']][nombre]);aqui=a&contains_xy(pol,x,y)
                iz,ar,de,ab=np.int32(pol.bounds)
                xx,yy=np.meshgrid(np.arange(iz,de)+.5,np.arange(ar,ab)+.5)
                pix=np.stack((xx,yy),axis=-1)[contains_xy(pol,xx,yy)]
                # Distancia en pantalla a un eco proyectado, no equivale a cobertura física de las hojas.
                radio=cKDTree(coords[a,:2]).query(pix)[0] if a.any()else np.full(len(pix),1.e4)
                d[nombre]=dict(puntos=int(aqui.sum()),profundidad_m=resumen(z[aqui]),separacion_al_eco_px=resumen(radio),
                 fraccion_a_15px_pct=round(float(np.mean(radio<=15.))*100,2),fraccion_a_25px_pct=round(float(np.mean(radio<=25.))*100,2))
            zonas[clave]=d
        lista.append(dict(id=toma['id'],pk_m=toma['pk_m'],pose=pos,regiones=zonas))
    assert max(controles)<=.5001
    return dict(control_webgl_px=resumen(controles),metodo='Proyección central con apertura vertical de 56° en capturas de 1024 por 576. Los ecos se asignan por posición angular a las mismas dos ventanas de inspección que en Medicion.json. Se cuentan únicamente puntos delante del ojo. No se comprueba la profundidad de otros objetos entre el ojo y la copa y no se toma el área como cobertura foliar.',comparacion=lista)
if __name__=='__main__':
    d=angular(Nube(sys.argv[1]))
    for p in d['comparacion']:
        print(p['id'],[(k,v['en_pantalla'],v['abside']['puntos'],v['torre']['puntos']) for k,v in p['regiones'].items()])
    print(d['control_webgl_px'])
    if '--guardar'in sys.argv:save('Perspectiva.json',d)
