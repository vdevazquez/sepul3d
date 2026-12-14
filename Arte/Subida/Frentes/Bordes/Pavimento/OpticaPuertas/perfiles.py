"""Intersección de líneas y estimación condicionada al soporte del terreno."""
from optica import Ajuste,np,least_squares
BANDAS_O={
 'sombra_base':{17:[[198,500.0],[202,500.5],[206,501.1],[210,501.6],[214,502.1],[218,502.6]],19:[[448,635.3],[458,635.5],[468,635.5],[479,635.8],[489,636.1],[499,636.3]]},
 'canto_superior':{17:[[194,502.1],[198,502.9],[202,503.4],[206,503.9],[210,504.7],[212,505.0]],19:[[448,640.3],[458,640.3],[468,640.8],[479,640.5],[489,641.3],[499,641.3]]},
 'canto_inferior':{17:[[194,503.4],[198,503.9],[202,504.5],[206,505.3],[210,505.8],[214,506.1],[218,506.8]],19:[[448,641.3],[458,641.8],[468,642.1],[479,642.1],[489,642.4],[499,642.9],[509,643.2]]}
}
def rayo(c,lista,s=.94):
    xy=np.array(lista)
    rayos=c.rayos(xy)
    u,k,w=np.linalg.svd(rayos,full_matrices=False)
    m=w[-1]
    r=m[1:]
    d=m@c.o-m[0]*s
    return np.r_[r,d]/np.linalg.norm(r)
def reconstruir(a,d,s=.94):
    G=np.array([rayo(a.camaras[k],p,s) for k,p in d.items()if k in a.camaras])
    return np.linalg.lstsq(G[:,:2],G[:,2],rcond=None)[0],np.linalg.cond(G[:,:2]),G
if __name__=='__main__':
    a=Ajuste('O').calcular()
    for n,d in BANDAS_O.items():
        p,c,g=reconstruir(a,d)
        print(n,p,c,g)
