from pathlib import Path
import json,numpy as np,os
OP=Path(os.getenv('OP',Path(__file__).resolve().parent.parent/'Frentes/Bordes/Pavimento/OpticaPuertas'))
axes=np.array(json.load(open(OP/'Geometria.json'))['ejes']['O'])
d=np.load(Path(os.environ['NUBE25']))
s,e=((d[:,:2]-axes[0])@axes[1:].T).T
z,c,i,k,l,t,source,angle=d[:,2:10].T
if __name__=='__main__':
 for p,q in [(-3.5,-.3),(-.3,2.15),(2.15,5.35)]:
    print(p,q)
    j=(s>p)&(s<q)&(e> -1.)&(e<1.)&(z>111.)&(z<115.4)
    vv=np.c_[s,e,z,c,i,k,l,t,angle]
    for r in vv[j][np.argsort(z[j])]:
        print('%5.2f %5.2f %7.3f %d %5d %d %d %d %4.2f'%tuple(r))
