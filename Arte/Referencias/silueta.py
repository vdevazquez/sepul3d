"""Contraste proyectivo exploratorio. Lee Castillo.csv. No calibra una fotografía métrica.
Nombres de fuente y atribuciones en LEEME.md. Requiere NumPy y SciPy.
"""
from pathlib import Path
import math,csv
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

raiz=Path(__file__).parent
rows={r['id']:r for r in csv.DictReader(open(raiz/'Castillo.csv',encoding='utf-8'),delimiter=';')}
def punto(i,u=.5,v=.5):
    q=rows[i]
    return [float(q['d0_m_est'])*(1-u)+float(q['d1_m_est'])*u,0,float(q['z0_m_est'])*(1-v)+float(q['z1_m_est'])*v]
# Observaciones manuales de referencias. Fotos de 960 px de anchura a escala proporcional.
puntos=[punto('frente',0,0),punto('frente',1,0),punto('frente',1,1),punto('frente',0,1),
        punto('PB_izquierda'),punto('PB_portal'),punto('PB_derecha'),
        punto('P1_izquierda'),punto('P1_centro'),punto('P1_derecha'),
        punto('P2_izquierda'),punto('P2_derecha'),punto('reloj_esfera')]
vistas=[
('2016',720,25*1200/math.hypot(36,24),[[357,596],[624,585],[613,361],[366,364],
 [430,529],[514,540],[592,525],[432,460],[506,458],[579,456],[433,393],[575,390],[503,336]],(405,205,144,111,250,247)),
('2018',620,24*math.hypot(960,620)/math.hypot(36,24),[[460,513],[740,510],[724,266],[468,277],
 [523,446],[609,461],[693,446],[532,374],[607,372],[686,370],[535,305],[681,296],[607,242]],(536,109,48,13,141,189)),
('2025',1242,1750,[[280,1014],[754,1007],[746,534],[280,557],
 [385,884],[531,912],[676,877],[396,749],[527,743],[666,737],[403,619],[668,601],[535,491]],(413,222,90,8,296,400))]
def cam(p,f,height):
    sx,sy,sz,a,b,c=p
    def proyectar(points):
        xyz=(np.array(points)-[sx,sy,sz])@Rotation.from_euler('ZYX',[a,c,b]).as_matrix()
        px,py,pz=xyz.T
        return np.array([480+f*px/py,height/2-f*pz/py]).T
    return proyectar
orig=np.array([47.35,-20.64])
t=(np.array([50.69,-11.28])-orig)/float(rows['frente']['d1_m_est'])
n=np.array([-t[1],t[0]])
if __name__=='__main__':
    records=[]
    for nombre,h,f0,obs,alto in vistas:
        for f in [f0*.95,f0,f0*1.05]:
            def residuo(p):
                x,y,z,a,b,c=p
                return np.r_[((cam(p,f,h)(puntos)-obs)/5).flatten(),(z-1.6)/.3,c/.035]
            r=least_squares(residuo,[7,-23,1.6,.1,.25,.0],bounds=([-50,-80,.5,-1.2,-1,-.2],[50,-8,3,1.2,1,.2]))
            proy=cam(r.x,f,h)
            err=np.linalg.norm(proy(puntos)-obs,axis=1).mean()
            pos=orig+r.x[0]*t+r.x[1]*n
            record=[nombre,round(f,1),round(err,1),round(pos[0],1),round(pos[1],1)]
            for a,b,verticals in [(41.74,-17.44,alto[1:4]),(46,-9.6,[alto[4]]),(37,-25.5,[alto[5]])]:
                v=np.array([a,b])-orig
                xx,yy=v@t,v@n
                for py in verticals:
                    z=least_squares(lambda z: proy([[xx,yy,z.item()]])[0,1]-py,[15.]).x.item()
                    record.append(round(z,1))
                if a==41.74:record.append(round(proy([[xx,yy,z]])[0,0]-alto[0],1))
            records.append(record)
    with (raiz/'Silueta.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow(['toma','focal_supuesta_px','residuo_medio_px','cam_X_est_m','cam_Y_est_m','torreon_central_z_est_m','espadana_z_est_m','cruz_z_est_m','residuo_lateral_cruz_px','torreon_der_z_est_m','torreon_izq_z_est_m'])
        w.writerows(records)
