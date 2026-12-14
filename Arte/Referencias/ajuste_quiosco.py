"""Contraste de la cubierta del quiosco por mínimos cuadrados robustos, con cuatro faldones.
La fotografía abierta de 2015 distingue la cubierta de los toldos de terraza. El ajuste
es local, solo a 72 retornos de la tesela 437-4573 de 2025 y sin corrección instrumental.
"""
from pathlib import Path
import numpy as np,laspy,sys,json
from scipy.optimize import least_squares
root=Path(__file__).resolve().parent
d=laspy.read(sys.argv[1])
m=(d.x>=437330)&(d.x<=437338)&(d.y>=4572027)&(d.y<=4572036)&(d.classification==4)
L=np.column_stack([np.asarray(e)[m] for e in [d.x,d.y,d.z]])-[437250,4572050,900]
A=np.array([78.01,-9.22]);B=np.array([88.14,-12.43]);t=(B-A)/np.linalg.norm(B-A);n=np.array([-t[1],t[0]])
u,v=((L[:,:2]-A)@np.column_stack([t,n])).T
q=(u>6.5)&(u<10.7)&(v<-5.25)&(v>-9.55)&(L[:,2]>81.25)&(L[:,2]<82.4)
franja_baja=(L[:,2]<=81.56)&q
techo=q&~franja_baja
def coords(p):
    cx,cy,r,h,sx,sy=p
    X,Y=u-cx,v-cy
    return X*np.cos(r)+Y*np.sin(r),Y*np.cos(r)-X*np.sin(r)
def error(p):
    x,y=coords(p);h,sx,sy=p[3:]
    return (h-np.maximum(np.abs(x)*sx,np.abs(y)*sy)-L[:,2])[techo]
fit=least_squares(error,[8.6,-7.3,0.,82.1,.3,.3],loss='cauchy',f_scale=.025)
assert fit.success and np.all(fit.x[4:]>0)
x,y=coords(fit.x)
cx,cy,r,h,sx,sy=fit.x
centro=A+t*cx+n*cy
theta=np.arctan2(t[1],t[0])+r
datos=dict(fuente='LiDAR PNOA, clase 4. Referencia abierta de octubre de 2015 en Fotografias/plaza2015.jpg.',
    n_total=int(q.sum()),n_cubierta=int(techo.sum()),n_frente_bajo=int(franja_baja.sum()),
    centro_xy_m=centro.round(6).tolist(),angulo_x_este_radianes=round(theta,7),cota_central_m=round(h,6),
    pendiente_x=round(sx,6),pendiente_y=round(sy,6),mediana_p95_maximo_abs_m=np.percentile(abs(fit.fun),[50,95,100]).round(4).tolist(),
    percentiles_1_y_99_en_ejes_cubierta_m=[np.percentile(k[techo],[1,99]).round(4).tolist() for k in [x,y]],
    extremos_xyz_de_franja_baja_m=[np.round([a[franja_baja].min(),a[franja_baja].max()],4).tolist() for a in [x,y,L[:,2]]],
    reservas='La clase 4 es vegetación media según la clasificación automática. La forma piramidal y la referencia de calle sustentan esta interpretación. Verificar posición, marquesina, base y estado actuales.')
(root/'Quiosco.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2),encoding='utf-8')
print(datos)
