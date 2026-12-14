"""Contraste de apoyo del tramo de levante. No hay generación de superficies."""
from optica import Camara,np,ROOT
import json,sys
def restituir(n,v):
    c=v['camaras'][str(n)]
    return Camara(np.r_[c['centro_sez'],c['angulos']],[c['f'],c['k']],n,np.array(c['centro_px'])-[480.,{25:360.,28:360.,41:270.}[n]])
# Alcance aparente visible entre paramentos. La derecha contacta con la pared del ábside.
EXTREMOS_25=[[92,390],[95,388],[101,379],[119,374],[144,366],[157,324],[177,301],[179,300]]
def extremos(v,compensar=0.):
    c=restituir(25,v)
    w=json.loads((ROOT/'Lectura.json').read_text())['25']['lineas']
    out=[]
    for j,(a,b)in enumerate(EXTREMOS_25):
        z=w[str(j)]
        x=np.array([a,b])
        px=np.column_stack([x,z['ordenada_x240']+(x-240)*z['pendiente']])
        e,alt=v['bordes'][j]['ez']
        out.append(c.plano(px,1,e+compensar))
    return np.array(out)
if __name__=='__main__':
    datos=json.load(open(sys.argv[1]))
    for k in ['comun','separadas','focal_EXIF','sin_2017','solo_2012']:
        if k not in datos['E']:continue
        v=datos['E'][k]
        p=extremos(v)
        print(k,np.column_stack([p[:,:,0],p[:,0,1],p[:,:,2].mean(1)]).round(3).tolist())
