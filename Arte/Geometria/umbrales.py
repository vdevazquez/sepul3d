"""Prueba de coherencia de los elementos del frente y proyección del firme de Azogue sobre la rasante."""
from restituir import *
from scipy.optimize import brentq
pose=read(root/'control_restitucion.json')['camara_local_xyz_fpx_azimutrad_centrov_px']
X,Y,Z,f,alpha,v=pose
def hit(px,py):
    W=math.cos(alpha)+math.sin(alpha)*(px-480)/f
    N=math.sin(alpha)-math.cos(alpha)*(px-480)/f
    slope=(v-py)/f
    def dist(s):
        return Z+s*slope-ground(X+W*s,Y+N*s)
    # Franja acotada al primer plano. Comprobar el primer cruce con el suelo.
    t=np.linspace(.01,11.1,1000)
    k=next(k for k in range(1,len(t)) if dist(t[k])<=0)
    s=brentq(dist,t[k-1],t[k])
    return np.array([X+W*s,Y+N*s,Z+s*slope])
def fixture(x,d,foot,h):
    axis=(R-B)/np.linalg.norm(R-B)
    n=np.array([axis[1],-axis[0]])
    a=B+axis*x+n*foot
    return np.r_[B+axis*x+n*d,ground(*a)+h]
report={'fuente':'azogue2025.jpg · Jl FilpoC, 18/02/2025 · 960 × 1280 · CC BY-SA 4.0',
    'camara':'C48, estimación en control_restitucion.json','puntos_visuales':[], 'puntos_firme':[]}
def measure(name,px,py,world):
    image=project(world,pose)[0]
    e=np.linalg.norm(image-[px,py])
    report['puntos_visuales'].append(dict(nombre=name,imagen_px=[px,py],modelo_local_m=world.round(5).tolist(),proyeccion_px=image.round(2).tolist(),error_px=round(e,2)))
# Cotas y fracciones del estudio de Blender. El contorno de un objeto fuera
# del plano de la pared puede diferir en perspectiva de su centro volumétrico.
measure('Centro del hueco menor',448,112,frame(.2665,-.012,86.68))
measure('Centro de balcón en barandilla alta',638,134,frame(.80,-.036,86.21))
measure('Arranque derecho del vuelo',621,215,frame(.767,0,85.30))
measure('Remate del farol',677,396,frame(.875,-.110,82.803))
measure('Cima de la placa',686,619,frame(.919,-.014,80.183))
def correct(name,px,py,original,estimated):
    measure(name,px,py,estimated)
    q=report['puntos_visuales'][-1]
    err=np.linalg.norm(project(original,pose)[0]-[px,py])
    q['antes']={'xyz_local_m':original.round(5).tolist(),'proyeccion_px':project(original,pose)[0].round(2).tolist(),'error_px':round(float(err),2)}
correct('Extremo inferior del grifo',751,787,fixture(.791,.479,.391,.677),fixture(.375,.479,.391,.899))
correct('Centro de la boca de papelera',857,764,fixture(2.122,.385,.36,1.076),fixture(1.723,.385,.36,1.312))
measure('Ápice de la bóveda exterior',487,566,frame(.402,.18,81.22))
measure('Arranque sur del arco bajo',374,674,frame(.037,.18,79.66))
measure('Arranque norte del arco bajo',596,674,frame(.767,.18,79.66))
e=[t['error_px']for t in report['puntos_visuales']]
report['residuo_px']={'mediana':round(float(np.median(e)),2),'maximo':max(e)}
e0=[t.get('antes',t)['error_px']for t in report['puntos_visuales']]
report['residuo_antes_px']={'mediana':round(float(np.median(e0)),2),'maximo':max(e0)}
corners=[v for poly in read(root/'firmes.json')if poly['id'].startswith('A')for v in poly['puntos']]
for label,px,py in [('A',302,926),('B',722,933),('C',635,865),('D',246,978),('E',0,1008),('F',956,1083),('G',0,1280),('H',957,1279)]:
    p=hit(px,py)
    nearest=min(corners,key=lambda q:math.dist(q,p[:2]))
    drift=math.dist(nearest,p[:2])
    report['puntos_firme'].append(dict(letra=label,pixel=[px,py],xyz_local_m=p.round(4).tolist(),vertice=nearest,diferencia_con_vertice_m=round(drift,6)))
    assert drift<.001
report['aviso']='Todos los puntos se leyeron en una sola foto empleada para el modelado. Solo muestran la coherencia interna y las discrepancias con la vista elegida. No se puede deducir precisión transversal o longitudinal desde una toma. El contorno de la calle continúa fuera del encuadre.'
print(report['puntos_visuales'])
print(report['residuo_px'])
(root/'control_umbrales.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
