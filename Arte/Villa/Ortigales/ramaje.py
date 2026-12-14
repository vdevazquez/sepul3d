"""Tres envolventes al paso del Vado y un apoyo en el borde de la plaza.
El índice de infrarrojo también reacciona al verde en el propio piso.
El vuelo de 2018 solo sirve de contraste, sin mover las ramas de 2025.
"""
from medidas import *
def calcular(p,ant,origen,nir):
    ids=p[:,4].astype(np.int32)
    q=np.load(origen,mmap_mode='r')[ids]
    canal=np.load(nir,mmap_mode='r')[ids].astype('f')
    rojo=q['rgb'][:,0].astype('f')
    ndvi=(canal-rojo)/(canal+rojo+.001)
    x,y,z,g,n=p.T
    m=(g==5)&(z>71.56)&(ndvi>.27)
    # Bajo los tres recintos los ecos de suelo bajan varios metros, mientras
    # la pasarela permanece a 74.025. Separar las ramas altas de la baranda.
    grupos=[]
    for j,(sx,sy,a,b,c,d,h)in enumerate([
        (30.59375,79.875,74,78.1,-13.6,-10,76.94),
        (34.9375,83.5,73.,77.,-10,-7.2,76.15),
        (35.03125,87.6875,75.99,77.,-7,-2.36,74.21)]):
        w=m&(x>a)&(x<=b)&(y>c)&(y<=d)&(z>h)
        X,Y,Z,G=ant.T[:4]
        vieja=(G==5)&(X>a)&(X<=b)&(Y>c)&(Y<=d)
        u,v,t=np.median(p[w,:3],axis=0)
        # Los apoyos son hipótesis. El tramo aéreo se apoya al costado
        # de la pasarela. El centro mediano de follaje se conserva sobre ella.
        if j==0:
            apoyo=[76.79,v];a1,b1,giro=2.531,2.025,1.126
            espesor=1.43
        elif j==1:
            apoyo=[77.125,-8.827];a1,b1,giro=2.43,1.812,-.703
            espesor=.65
        else:
            apoyo=[u,v];a1,b1=2.024,.441
            giro=float(np.arctan2(V[1],V[0]));espesor=2.47
        pos=xy([u,v])
        pieza=dict(x=round(float(pos[0]),6),y=round(float(pos[1]),6),z=round(float(np.max(z[w])),5),
            pie=xy(apoyo).round(6).tolist()if apoyo else None,a=a1,b=b1,giro=round(giro,7),espesor=espesor,bordes=[.05,.05,.04,.05],
            tinte=[.118,.189,.067])
        if j==1:
            # La copa nace ladeada entre la calle y el vano. El tronco y las
            # ramas superiores se estrechan antes de alcanzar su parte alta.
            pieza.update(eje_inclinado=[.538,.458,1.096])
        grupos.append(dict(x=sx,y=sy,grupos=int(w.sum()),alturas=stats(z[w]),centro_uvz=np.round([u,v,t],5).tolist(),
             indice=stats(ndvi[w]),clasificados2018=stats(Z[vieja]),recinto=[a,b,c,d,h],envolvente=pieza))
    # La cuarta copa cae en la coronación de la tapia. Los ecos bajos
    # de su cara norte confirman que es posible dar apoyo en el talud.
    t=(g==5)&(z<68.70)&(z>63)&(ndvi>.27)&(abs(x-60)<1.36)&(y>11.8)&(y<13.44)
    posicion=np.median(p[t,:3],axis=0)
    costado=dict(x=57.25,y=89.21875,grupos=int(t.sum()),centro_uvz=posicion.round(4).tolist(),
       envolvente=dict(pie=xy(posicion[:2]).round(6).tolist(),espesor=4.79))
    return dict(pieza='AV03',costado=costado,fuente='LiDAR PNOA 2025, clase 5 e índice de vegetación superior a 0,27. Cotas locales en metros.',
       estado='Los centros siguen la mediana de las muestras altas. Apoyos, tonos, contornos y espesor de follaje aproximados. Sin identificación de especie.',
       grupos=grupos)
if __name__=='__main__':
    r=Path(sys.argv[1])
    d=calcular(np.load(r/'eco3.npy'),np.load(r/'eco18.npy'),sys.argv[2],sys.argv[3])
    escribir(aqui/'Ramaje.json',d)
    for t in d['grupos']:print(t['grupos'],t['centro_uvz'],t['envolvente'])
