"""Velocidades de cambio de rumbo en los recorridos de Carnegie Mellon.

Se mide la dirección del eje Z del cuerpo proyectado sobre XZ, no el rumbo del
vector velocidad. La diferencia es especialmente importante al dar media vuelta.
Las series son las tomas de control elegidas. No son límites universales.
"""
import numpy as np
from pathlib import Path
import json,argparse
from cinematica import HZ
from scipy.ndimage import gaussian_filter1d as gauss
from scipy.signal import find_peaks
def señales(base,toma):
 p=dict(np.load(base/(toma+'.npz')))
 t=p['t']
 hz=int(p['hz'])
 yaw=lambda a:np.unwrap(np.arctan2(a[:,0,2],a[:,2,2]))
 h=yaw(p['R_root'])
 z=gauss(h,hz*.034)
 omega=np.gradient(z)*hz
 xy=p['root'][:,[0,2]]
 r=gauss(xy,hz*.065,axis=0)
 vel=np.gradient(r,axis=0)*hz
 v=np.linalg.norm(vel,axis=1)
 return hz,t,r,v,z,omega,vel

cuartos={f'16_{a+i}':f'16 · grupo {a}' for a in (17,27,41,51) for i in range(4)}
cuartos.update({f'83_{a}':'83 · grupo 36' for a in range(36,40)})
medias='36_02 36_03 36_09 39_11 47_01'.split()

def ejemplo(base,k):
 hz,t,r,v,z,omega,vel=señales(base,k)
 assert hz==HZ[k]
 indices=[int(np.argmax(np.abs(omega)))] if k in cuartos else find_peaks(abs(omega),distance=int(1.6*hz),prominence=.65)[0]
 res=[]
 for j in indices:
    a,b=(0,len(t)-1) if k in cuartos else (max(0,j-int(1.5*hz)),min(len(t)-1,j+int(1.5*hz)))
    delta=np.degrees(z[b]-z[a])
    if k not in cuartos and (abs(delta)<145 or abs(delta)>220):continue
    if np.sign(delta)!=np.sign(omega[j]):continue
    # Intervalo alrededor del pico de giro a 50 por ciento o más de su rapidez angular.
    li=lf=j
    while li>a and omega[li-1]/omega[j]>.5:li-=1
    while lf<b and omega[lf+1]/omega[j]>.5:lf+=1
    def q(x):return round(float(x),5)
    res.append(dict(toma=k,hz=hz,grupo=cuartos.get(k,'Media vuelta'),desde_s=q(t[a]),hasta_s=q(t[b]),
       pico_s=q(t[j]),giro_grados=q(delta),pico_rad_s=q(abs(omega[j])),
       anchura50_s=q((lf-li+1)/hz),avance_en_pico_m_s=q(v[j]),avance_max_m_s=q(np.max(v[a:b+1]))))
 return res

def estudio(base):
 tomas=sum((ejemplo(base,k) for k in list(cuartos)+medias),[])
 resumen={}
 for grupo in list(dict.fromkeys(t['grupo'] for t in tomas)):
    parte=[r for r in tomas if r['grupo']==grupo]
    def rango(k):
        q=[r[k] for r in parte]
        return dict(minimo=min(q),mediana=round(float(np.median(q)),5),maximo=max(q))
    resumen[grupo]=dict(n=len(parte),pico_rad_s=rango('pico_rad_s'),ancho_s=rango('anchura50_s'),
       avance_m_s_en_pico=rango('avance_en_pico_m_s'))
 return dict(metodo='Giro de pelvis en plano XZ, ángulo desenvuelto y filtro gaussiano de 34 ms, avance filtrado a 65 ms. Media vuelta de 145° a 220° en una ventana de ±1,5 s alrededor de un máximo local del módulo de la velocidad angular.',grupos=resumen,tomas=tomas)

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('directorio',type=Path)
 a.add_argument('--guardar',action='store_true')
 args=a.parse_args()
 x=estudio(args.directorio)
 print(len(x['tomas']),[(k,v['n'],v['pico_rad_s']) for k,v in x['grupos'].items()])
 if args.guardar:
   Path(__file__).with_name('Giros_CMU.json').write_text(json.dumps(x,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
