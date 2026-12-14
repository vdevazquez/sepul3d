"""Fotointerpretación sobre DGC y recorte PNOA de 2025. No almacena los fotogramas de lectura."""
from pathlib import Path
import numpy as np,math,csv,json,sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
base=root.parents[1]/'BaseOriginal'/'Base_Sepulveda'
parts=read(base/'Volumenes_Catastro.json')
ext=lambda i:parts[i][1][0]
A=np.array([ext(541)[0],ext(541)[5],ext(542)[33],ext(542)[32],ext(542)[31],ext(542)[30],ext(539)[57],ext(539)[56]])
assert list(A[6])==[26.25,-22.11]
raw=np.load(sys.argv[1])
x,y,z=[raw[k] for k in ['x','y','z']]
mask=(raw['c']==6)&(x>13)&(x<38)&(y>-41)&(y<-20)
xy=np.c_[x[mask],y[mask]];heights=z[mask]
levels=[]
for a,b in [(0,1),(1,2),(2,3),(3,4),(6,7)]:
    P,Q=A[a],A[b];W=math.dist(P,Q);T=(Q-P)/W;N=np.array([T[1],-T[0]])
    u=(xy-P)@T;v=(xy-P)@N
    samples=heights[(u>0)&(u<W)&(abs(v)<.37)&(heights>(94 if a==6 else 87))]
    levels.append(dict(inicio=a,fin=b,ancho=round(W,4),n=len(samples),z_mediana=round(float(np.median(samples)),4),z_min=round(float(samples.min()),4),z_max=round(float(samples.max()),4)))
# Puntos de control interpretados en la toma de 2016, ancho 1280 px.
# En la base de las fachadas el suelo LiDAR se mezcla con MDT05, hay escalones
# y oclusiones. Se usan alturas de contraste a 1 m del paramento, con poco peso.
a0=np.c_[A[:5],[77.4,77.64,77.68,77.58,77.3]]
a1=np.c_[A[:5],[levels[0]['z_mediana'],levels[1]['z_mediana'],levels[2]['z_mediana'],levels[2]['z_mediana'],levels[3]['z_mediana']]]
points=np.vstack((a0,a1,[[*A[7],levels[4]['z_mediana']]]))
pix=np.array([(18,892),(557,807),(708,782),(759,778),(1081,777),(116,37),(551,299),(689,383),(743,390),(1035,359),(957,219)])
def project(p,pts,f):
    X,Y,Z,az,el,bank=p
    xyz=(np.array(pts)-[X,Y,Z])@Rotation.from_euler('ZYX',[az,bank,el]).as_matrix()
    x,y,z=xyz.T
    return np.array([x/y,-z/y]).T*f+[640,480]
def solve(f):
    def residual(p):
        err=project(p,points,f)-pix
        err[:5,1]*=.33
        err[1,0]*=.51;err[6,0]*=.51
        return np.r_[(err/5).ravel(),(p[2]-78.99)/.26,p[5]/.05]
    r=least_squares(residual,[17,-51,78.9,-.31,.25,.02],bounds=([12,-58,78,-1,-.5,-.4],[32,-40,81,1,.65,.4]),loss='soft_l1')
    assert r.success
    return r.x
def ray(a,b,px,f,p):
    v,w=A[a],A[b];d=(w-v)/np.linalg.norm(w-v)
    r=least_squares(lambda vars:project(p,[[*(v+d*vars[0]),vars[1]]],f)[0]-px,[1,80])
    return r.x
observed=[
 ('L_PB_puerta',0,2,112,865,188,694),('L_PB_escaparate',0,2,237,837,500,629),('L_PB_columna',0,2,387,821,397,602),
 ('L_PB_reja',0,2,587,706,622,675),('L_PB_portal',0,2,667,766,696,658),
 ('L_P1_A',0,2,262,521,332,414),('L_P1_B',0,2,445,559,488,458),('L_P1_C',0,2,563,587,595,494),('L_P1_D',0,2,649,602,675,519),
 ('L_P2_A',0,2,385,298,414,272),('L_P2_B',0,2,511,362,533,337),('L_P2_C',0,2,602,404,618,383),
 ('L_farol',0,2,551,569,584,538),
 ('C_PB_arco_ciego',2,3,706,637,753,608),
 ('F_PB_portal',3,4,874,760,956,653),('F_P1_izquierda',3,4,761,572,778,547),('F_P1_balcon',3,4,888,601,930,526),('F_P1_derecha',3,4,987,565,1008,534),
 ('F_P2_izquierda',3,4,849,439,865,416),('F_P2_derecha',3,4,927,434,950,397),
 ('F_placa',3,4,1001,663,1016,644),
 ('S_P1_A',6,7,669,385,700,376),('S_P1_B',6,7,788,382,817,364),('S_P1_C',6,7,880,372,902,358),
 ('S_P2_A',6,7,602,333,628,296),('S_P2_B',6,7,672,341,706,287),('S_P2_C',6,7,781,334,815,277),('S_P2_D',6,7,867,307,889,266)]
focal=25*1600/math.hypot(36,24)
study=[]
for f in [focal*.95,focal,focal*1.05]:
    p=solve(f)
    xy0=project(p,points,f)
    deviations=np.linalg.norm(xy0-pix,axis=1)
    print(f,p,np.round(deviations,2))
    study.append({'focal_px':round(float(f),3),'pose':p.round(7).tolist(),'residuo_px':deviations.round(3).tolist(),
        'residuo_mediano_px':round(float(np.median(deviations)),3),'residuo_max_px':round(float(deviations.max()),3)})
with (root/'Carcel.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    w=csv.writer(stream,delimiter=';')
    w.writerow('id inicio fin x_pie_px y_pie_px x_dintel_px y_dintel_px d0_m_est d1_m_est z0_local_m_est z1_local_m_est sensibilidad_m'.split())
    for name,i,j,x,y,X,Y in observed:
        r=[]
        for case in study:
            f=case['focal_px'];p=case['pose']
            r.append([ray(i,j,[x,y],f,p),ray(i,j,[X,Y],f,p)])
        values=np.asarray(r)
        a,b=values[1]
        sd=np.max(np.linalg.norm(values-values[1],axis=2))
        w.writerow([name,i,j,x,y,X,Y,*np.array([a[0],b[0],a[1],b[1],sd]).round(4)])
out={'control_xy_por_indice':A.tolist(),'niveles_alero':levels,'control_camara_xyz':points.tolist(),'observacion_px':pix.tolist(),'focal_candidata_exif_mm_equiv':25,'variantes':study,
    'interpreta':'Cámara oblicua en 2016. Lectura a 1280 por 960 px. La sensibilidad es el mayor desplazamiento calculado al variar ±5 % la focal. No acota la precisión de campo. Las bases están parcialmente ocluidas.',
    'fuente':'Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0. Ver crédito y enlace en Referencias/Fotografias.csv. IGN e ITACyL 2025 para los aleros.'}
(root/'control_carcel.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
