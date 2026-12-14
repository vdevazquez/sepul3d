"""Devuelve todos los casos de reserva con error mayor de un metro a menos de
1,60 m de un eje completo de OSM. Las vías no se desplazan a la nube.
"""
from relieve import *
from shapely import Point,LineString,STRtree
from collections import Counter
import csv
def localizar(origen,validacion,final,destino):
    xyz=extraer(leer_muestras(origen),2)[0]
    xyz=xyz[np.abs(xyz[:,:2]).max(axis=1)>L-9]
    rng=np.random.default_rng(140409)
    test=xyz[rng.random(len(xyz))<.1]
    radio=np.abs(test[:,:2]).max(axis=1)
    test=test[(radio>L)&(radio<=R)]
    z=np.load(validacion/'Cotas.npy')*.01;zf=np.load(final/'Cotas.npy')*.01
    res=abs(evaluar(z,test[:,:2])-test[:,2])
    vias=[q for q in leer(base/'Calles_OSM.json') if not q[3] and not q[4] and len(q[2])>1]
    ejes=[LineString(q[2])for q in vias];tree=STRtree(ejes)
    casos=[];denso=cKDTree(calles())
    casas=[huella(i)for i in range(len(partes))];ct=STRtree(casas)
    for x,y,h in test[res>1]:
        p=Point(x,y)
        j=tree.nearest(p)
        d=ejes[j].distance(p)
        if d>1.6:continue
        cad=ejes[j].project(p)
        u=ejes[j].interpolate(cad)
        pos=np.asarray([[x,y],u.coords[0]])
        v=evaluar(z,pos);vf=evaluar(zf,pos)
        via,t,xy,b,k,i=vias[j]
        parte=int(ct.nearest(p));c=casas[parte]
        casos.append([i,via,t,round(cad,3),round(d,3),round(x+437250,3),round(y+4572050,3),round(h+900,3),round(v[0]+900,3),round(v[0]-h,3),round(vf[0]+900,3),round(vf[1]+900,3),parte,round(c.distance(p),3),int(c.contains(p)),int(denso.query([x,y])[0]<=1.6)])
    casos.sort(key=lambda q:(q[0],q[3]))
    with destino.open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f,delimiter=';')
        w.writerow('via_OSM via clase s_m distancia_al_eje_m E_m N_m Z_observada_m Z_reserva_m diferencia_reserva_m Z_malla_final_m Z_eje_final_m parte distancia_parte_m dentro_huella prueba_discreta'.split())
        w.writerows(casos)
    print(len(casos),sum(r[-1] for r in casos),Counter((r[0],r[1]) for r in casos))
if __name__=='__main__':localizar(*map(Path,sys.argv[1:5]))
