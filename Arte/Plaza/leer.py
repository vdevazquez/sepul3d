"""Calibración de la planta del adoquinado con F01 y F02. El material del juego
se genera con medidas y ruido, no incorpora ninguna parte de las fotografías.
"""
from pathlib import Path
import math,sys,hashlib,json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.optimize import brentq
carpeta=Path(__file__).resolve().parent
arte=carpeta.parent
ref=arte/'Referencias'
sys.path.insert(0,str(ref))
from lectura_moviles import proyectar,leer,piso,Rotation
bandas=leer(ref/'Ajuste_P04.json')
A,T,N=(np.array(bandas[k])for k in('A','u','v'))
def xy(u,v):
    return A+T*np.asarray(u)[...,None]+N*np.asarray(v)[...,None]
def uv(pt):
    pt=np.asarray(pt)[...,:2]-A
    return np.stack((pt@T,pt@N),axis=-1)
reg=leer(ref/'Camaras_moviles.json')
F01=[(a['pose'],a['focal_px'],[480.,621.],960,1242)for a in reg['castillo']]
p=leer(arte/'Geometria'/'Castillo'/'control_camaras.json')['camaras'][2]['pose_foco_descentrado']
F01.append((p[:6],p[6],[480+p[7],621+p[8]],960,1242))
F02=[(a['pose'],a['focal_px'],[480.,360.],960,720)for a in reg['norte']]
F02.extend([(a['pose'],a['focal_px'],[480.,360.],960,720)for a in bandas['contraste_2012']['variantes']])
datos={
    'castillo':('9afefbb83282f0da42e7d767c979a14e3e97745642e3d72beea05665e90da43b',
        'https://upload.wikimedia.org/wikipedia/commons/1/17/Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg',2386,3086),
    'norte':('cd20c845728c3fb7f2b538bfffd288349dbe1f6367f3d6387837fdd99f09dd65',
        'https://upload.wikimedia.org/wikipedia/commons/1/16/Ca%C3%B1%C3%B3nDelRiaza20120818173534SAM_0819.jpg',3648,2736)}
def rayo(camara,i,j):
    p,f,centro,_,_=camara
    delta=np.array([i,j])-centro
    v=Rotation.from_euler('ZYX',[p[3],p[5],p[4]]).as_matrix()@np.array([delta[0],f,-delta[1]])
    v/=np.linalg.norm(v)
    def err(a):
        e,n,z=p[:3]+v*a
        return float(z-piso(e,n))
    t=next(k for k in np.arange(.25,42,.25)if err(k)<=0)
    return p[:3]+v*brentq(err,t-.25,t)
def datos_foto(ruta,nombre):
    path=ruta/(nombre+'-original.jpg')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==datos[nombre][0]
    with Image.open(path)as im:
        assert im.size==datos[nombre][2:]
        a=np.array(im,dtype=np.float32)
    return a
def proyectar_uv(cam,u,v):
    p,f,centro,*_=cam
    q=xy(u,v)
    h=piso(*q.T)
    return proyectar(p,np.c_[q,h],f,np.asarray(centro))
def muestra(foto,cam,us,vs):
    u,v=np.meshgrid(us,vs)
    co=proyectar_uv(cam,u.ravel(),v.ravel())
    i,j=(co*np.asarray([foto.shape[1]/cam[-2],foto.shape[0]/cam[-1]])-.5).T
    return map_coordinates(foto,(j,i),order=1,mode='constant',cval=np.nan).reshape(u.shape)
if __name__=='__main__':
    for a,segs in [(F01[0],[(14,15),(60,110),(160,320),(300,485),(510,515),(725,825),(900,953)]),(F02[0],[(35,150),(280,450),(510,670),(790,900)])]:
        print(a)
        for i,j in segs:
            y=[1070,1120,1170,1220,1241] if a[-1]==1242 else [560,600,660,700,719]
            q=[uv(rayo(a,i,k)).round(2).tolist()for k in y]
            print(i,q)
    print([x[1] for x in F01],F01[-1])
    print('P01',uv(leer(arte/'Geometria/firmes.json')[0]['puntos']).round(4))
