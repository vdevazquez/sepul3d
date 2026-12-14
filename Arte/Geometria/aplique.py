"""Contraste de la luminaria a la izquierda de la casa 2 de la plaza.
Usa el ajuste de cámaras de Arte/Referencias, sin alterar sus observaciones.
"""
from pathlib import Path
import numpy as np,json
from scipy.spatial.transform import Rotation
root=Path(__file__).parent.resolve()
read=lambda p: json.loads(p.read_text(encoding="utf-8"))
cams=read(root.parent/'Referencias'/'Camaras_moviles.json')['castillo']
A,B=np.array(read(root/'control_norte.json')['XY_tramos_local'][:2])
T=B-A;T/=np.linalg.norm(T);N=np.array([T[1],-T[0]])
u=.48;d=1.;h=85.12
p=np.r_[A+u*T+d*N,h]
observed=np.array([903,669])
checks=[]
for i,cam in enumerate(cams):
    C=np.array(cam['pose'])[:3];a,b,r=cam['pose'][3:]
    R=Rotation.from_euler('ZYX',[a,r,b]).as_matrix()
    F=cam['focal_px']
    def project(p):
        x,y,z=R.T@(np.array(p)-C)
        return np.array([480+x/y*F,621-z/y*F])
    centre=project(p)
    q=R@[(observed[0]-480)/F,1,(621-observed[1])/F]
    series=[]
    for depth in [.8,.9,1.,1.1,1.2]:
        k=(depth-(C[:2]-A)@N)/(q[:2]@N)
        pt=C+k*q
        series.append(dict(vuelo_m=depth,abscisa_m=round(float((pt[:2]-A)@T),4),z_local_m=round(float(pt[2]),4)))
    checks.append(dict(variante=i,pixel=centre.round(3).tolist(),error_px=round(float(np.linalg.norm(centre-observed)),3),sensibilidad=series))
out={'tramo':'F0817-00-000','fuente':'castillo.jpg, Jl FilpoC, 18/02/2025, CC BY-SA 4.0. Contraste visual DGC exterior n.º 2, 2015. Sin redistribuir la imagen DGC.',
     'observacion_px':observed.tolist(),'propuesta':{'abscisa_m':u,'vuelo_m':d,'z_local_m':h,'centro_XYZ_m':p.round(6).tolist()},
     'ensayos':checks,'aviso':'Solo posición aparente en una imagen. El vuelo depende de la abscisa supuesta y viceversa. No hay altura o longitud medida en la calle.'}
(root/'control_aplique.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print([a['error_px']for a in checks])
