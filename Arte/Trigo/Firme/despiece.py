"""Juntas ante el Ayuntamiento. Restitución de anchos por rayos en planta.
F05 es la miniatura completa, sin rectificar. Las observaciones en la imagen original 
tienen su origen en el píxel (1040,2001) del cuadro de 4000×2252.
"""
from optica import *
import random
from statistics import median
# Uniones exteriores de hileras. Se llaman h1..h7 hacia la calle, sin presumir
# que se conserven sus medidas en las zonas tapadas por bancos o jardineras.
largas=[
 [(600,50),(902,43),(1060,36),(1250,34)],
 [(595,83),(835,80),(964,76),(1210,70)],
 [(567,111),(795,109),(1040,104),(1300,97),(1710,86)],
 [(73,153),(491,146),(687,141),(913,133),(1137,125),(1289,127),(1580,120),(1920,114)],
 [(135,181),(445,175),(703,166),(914,160),(1145,156),(1410,154),(1665,149)],
 [(126,213),(467,206),(719,202),(968,196),(1147,193),(1386,191),(1610,185),(1952,181)],
 [(1280,251),(1602,244),(1920,237)]]
# Cruces cortos identificables en cada hilada. Se omiten las líneas ocultas.
cortas=[
 [],
 [(681,64),(902,59),(1199,54)],
 [(744,97),(980,91),(1183,83)],
 [(182,138),(529,132),(798,120),(1084,116),(1320,109),(1433,115),(1684,103),(1812,104)],
 [(152,168),(307,166),(517,158),(745,148),(1041,144),(1349,142),(1539,129),(1738,125),(1936,123)],
 [(125,201),(565,184),(779,178),(927,177),(1159,176),(1248,174),(1349,171),(1557,168),(1821,168)],
 [(259,230),(505,227),(641,231),(977,224),(1301,221),(1583,214),(1865,210)]]
def terreno_cam(c,q):
    return rayo(c,(q[0]+1040)*L/4000,(q[1]+2001)*H/2252)
def evaluar():
    c=leer(carpeta/'Optica.json')
    cam=[c['nominal']]+c['sensibilidad']
    dz=[];sd=[]
    for f in largas:
        r=[[terreno_cam(k,pt)[1] for pt in f] for k in cam]
        v,s1,s2=map(median,r)
        dz.append(dict(pixeles=f,n=len(f),d_m=round(v,4),d_mediana_abs_m=round(median([abs(a-v)for a in r[0]]),4),
                d_focal_menos5=round(s1,4),d_focal_mas5=round(s2,4)))
    for f in cortas:
        sd.append([dict(pixeles=p,s_m=round(terreno_cam(cam[0],p)[0],4),d_m=round(terreno_cam(cam[0],p)[1],4),
                 s_focal_menos5=round(terreno_cam(cam[1],p)[0],4),s_focal_mas5=round(terreno_cam(cam[2],p)[0],4)) for p in f])
    return dz,sd
def repartir(x0,x1,gen):
    ancho=x1-x0
    n=max(1,int(ancho/.828+.5))
    mod=np.array([gen.uniform(.65,1.27)for i in range(n)])
    return (x0+ancho*np.cumsum(mod)/sum(mod))[:-1].tolist()
def componer():
    marcas,juntas=evaluar()
    filas=[.0]+[k['d_m']for k in marcas]
    gen=random.Random(551)
    piezas=[]
    while filas[-1]<7.11:filas.append(filas[-1]+gen.uniform(.389,.482))
    for j,(d,e) in enumerate(zip(filas,filas[1:])):
        observadas=[k['s_m']for k in juntas[j]]if j<len(juntas)else []
        puntos=[-1.42]+observadas+[15.52]
        p=[puntos[0]]
        for x,y in zip(puntos,puntos[1:]):
            if y-x>1.36:p+=repartir(x,y,gen)
            p.append(y)
        for x,y in zip(p,p[1:]):
            h=(x in observadas)and(y in observadas)and j>0
            b=gen.randrange(161,190)
            r,g,m=(b+14,b+gen.randrange(3,10),b-gen.randrange(3,13))
            if gen.random()<.14:r,g,m=b+16,b+3,b-8
            tono=r*65536+g*256+m
            assert y-x>.204 and e-d>.24
            piezas.append([round(x+.006,4),round(y-.006,4),round(d+.006,4),round(e-.006,4),tono,int(h)])
    desarrollo={'A':A.tolist(),'T':T.tolist(),'N':N.tolist(),'piezas':piezas}
    anchos=np.array([x[1]-x[0]+.012 for x in piezas if x[5]])
    ficha=dict(hileras=marcas,largueros=juntas,n_observaciones=sum(map(len,cortas))+sum(map(len,largas)),n_apoyadas=int(sum(x[5]for x in piezas)),
        n_piezas_con_margen=len(piezas),mediana_pieza_control=float(np.median(anchos)),p10_p90_m=np.percentile(anchos,[10,90]).round(3).tolist(),
        origen_px=[1040,2001],imagen='Casa consistorial de Sepúlveda. Rastrojo, 11/10/2025. CC BY-SA 4.0, ver Optica.json.',
        leyenda='s0, s1, d0, d1, color sRGB de ensayo y 1 si se observan dos juntas cortas en esa hilera. Las demás son textura orientativa. El ancho de junta de 12 mm, el desgaste y el color se ensayan sin medición directa.')
    (carpeta/'Losas.json').write_text(json.dumps(desarrollo,separators=(',',':'))+'\n',encoding='utf-8')
    (carpeta/'Juntas.json').write_text(json.dumps(ficha,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('filas',filas[:8],ficha['n_observaciones'],len(piezas),ficha['n_apoyadas'],ficha['mediana_pieza_control'],ficha['p10_p90_m'])
if __name__=='__main__':componer()

