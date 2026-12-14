"""Restitución exploratoria de la boca oriental del Azogue. SciPy y NumPy, sin ficheros privados.
Los residuos son de reproyección monocular y no garantizan la exactitud de la geometría.
"""
from pathlib import Path
import math,json
import numpy as np
from scipy.optimize import least_squares
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
P=read(root.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
g=np.asarray(read(root.parent/'Nube'/'suelo2025.json'))
def ground(x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    return (1-u-v)*g[a,b]+u*g[a+1,b]+v*g[a,b+1] if u+v<=1 else (u+v-1)*g[a+1,b+1]+(1-u)*g[a,b+1]+(1-v)*g[a+1,b]
def project(xyz,pose):
    # Verticales casi paralelas en la imagen. Se permite desplazamiento vertical de lente.
    x,y,z,f,th,v=pose
    co,si=math.cos(th),math.sin(th)
    xx,yy,zz=(xyz-np.array([x,y,z])).T
    X=si*xx-co*yy;Y=co*xx+si*yy
    return np.c_[480+f*X/Y,v-f*zz/Y]
A,D,C,E,B=np.asarray(P[591][1][0])
R=np.asarray(P[590][1][0][1])
F=np.asarray(P[583][1][0][4])
w=math.dist(B,E)/(math.dist(B,E)+math.dist(C,E))
def ends(t):
    return A+(D-A)*t,(B+(E-B)*t/w) if t<w else (E+(C-E)*(t-w)/(1-w))
def frame(u,t,z):
    a,b=ends(t)
    return np.r_[a+(b-a)*u,z]
def lift(px,py,t,pose):
    a,b=ends(t)
    x,y,z,f,th,v=pose
    L=np.array([math.cos(th),math.sin(th)])
    n=np.array([L[1],-L[0]])-L*(px-480)/f
    pos=np.array([x,y])
    u=float(np.dot(pos-a,n)/np.dot(b-a,n))
    h=z+(v-py)/f*np.dot(a+(b-a)*u-pos,L)
    return u,h
# Observaciones a la escala de la miniatura original de Commons, 960 × 1280 px.
# Solo F, A y R son controles, con incertidumbre de arista, alero y pie.
pts=np.vstack([np.r_[F,76.94],np.r_[A,77.35],np.r_[A,87.85],np.r_[R,87.84],np.r_[R,76.90]])
pix=np.array([[284,918],[355,855],[353,23],[943,17],[955,869]],float)
tolerances=np.array([[12,15],[9,17],[8,16],[15,16],[40,16]],float)
def adjust(points,pixels,f0,eye):
    def residual(j):
        x,y,z,f,th,v=j
        return np.r_[((project(points,j)-pixels)/tolerances).flatten(),(z-ground(x,y)-eye)/.36,(f-f0)/320,(v-746)/90]
    sol=least_squares(residual,[12,70.6,77.38,960,2.788,746],bounds=([8,61,76,640,2.51,590],[26,77,80,1720,3.141,930]))
    return sol.x,sol.success
def interpret(j,pt,x=487,y=566):
    u,h=lift(x,y,pt,j)
    l,e=lift(374,674,pt,j)
    r,o=lift(596,674,pt,j)
    return [u,h,.5*(e+o),math.dist(*ends(pt))*(r-l)]
def assess(name,u,t,z,j):
    estimated=project(frame(u,t,z),j)[0]
    return {'centro_u':u,'profundidad_t':t,'apice_m':z,'pixel':estimated.round(3).tolist(),
        'residuo_xy_px':(estimated-np.array([487,566])).round(3).tolist(),'residuo_norma_px':round(math.dist(estimated,(487,566)),3)}
if __name__=='__main__':
    pose,ok=adjust(pts,pix,1080,1.62)
    assert ok
    err=project(pts,pose)-pix
    # El espesor visible del vuelo varía de 0,10 a 0,30 de la profundidad.
    # No se considera un intervalo estadístico de confianza ni altera el modelo.
    rng=np.random.default_rng(591)
    test=[]
    for i in range(192):
        xyz=pts.copy()
        xyz[:,2]+=rng.uniform(-.18,.18,len(pts))
        xyz[:,:2]+=rng.uniform(-.10,.10,(len(pts),2))
        j,ok=adjust(xyz,pix+rng.uniform(-1,1,pix.shape)*tolerances,rng.uniform(840,1320),rng.uniform(1.47,1.82))
        if ok:test.append(interpret(j,rng.uniform(.10,.30),rng.uniform(481,493),rng.uniform(561,571)))
    report=dict(fuente='Arte/Referencias/Fotografias/azogue2025.jpg · Jl FilpoC, 18/02/2025 · Commons CC BY-SA 4.0',
        metodo='Ajuste de cámara de verticales paralelas, lente y centro vertical libres con regularización. Cinco puntos aproximados de esquinas, arranque y alero. Coordenadas de imagen desde la esquina superior izquierda.',
        control_xyz=pts.tolist(),control_px=pix.tolist(),tolerancias_px=tolerances.tolist(),camara_local_xyz_fpx_azimutrad_centrov_px=pose.round(6).tolist(),
        errores_xy_px=err.round(3).tolist(),error_mediano_px=round(float(np.median(np.linalg.norm(err,axis=1))),3),
        error_maximo_px=round(float(np.max(np.linalg.norm(err,axis=1))),3),
        boca='u se mide desde el lado sur de 0591 hacia el norte. t aumenta desde la cara de plaza a la de la iglesia. El ápice exterior se leyó en (487, 566), los hombros en (374, 674) y (596, 674).',
        columnas=['fraccion_centro_u','cota_apice_local_m','cota_arranque_local_m','luz_horizontal_m'],
        estimacion_t018=np.round(interpret(pose,.18),5).tolist(),ensayos_sensibilidad=len(test),
        percentiles_5_50_95=np.percentile(test,[5,50,95],axis=0).round(5).tolist(),
        ensayo_inicial=assess('inicial',.603,.29,82.79,pose),ensayo_propuesto=assess('propuesto',.402,.18,81.22,pose),
        alerta='Comprobación de coherencia en una vista. Se desconoce la lente y la corrección vertical original. El frente de la jamba puede apartarse del perímetro y el alero puede volar. Faltan sección de ambas bocas, eje peatonal, altura libre y cota bajo la bóveda medidas en calle.')
    print(report['estimacion_t018'],report['percentiles_5_50_95'],report['error_mediano_px'],report['error_maximo_px'],report['ensayo_inicial'],report['ensayo_propuesto'])
    (root/'control_restitucion.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
