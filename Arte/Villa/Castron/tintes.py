"""Revisión local de las copas con las dos vistas del Castrón.
La dominante RGB de una copa no determina una especie ni el número de pies.
No se infiere que el centro de cada grupo láser sea un tronco.
"""
from ajuste import *
from Vegetacion import distribuir
from camaras import proyectar
from relieve import evaluar
# Grupo láser más próximo en U, V. Aproximación inicial del apoyo. Píxel del pie.
lecturas={
 'Impares':[(1.54,3.83,4.12,4.23,665,448),(6.1,6.5,None,None,None,None),
            (9.69,3.05,11.38,4.15,None,None),(13.22,6.82,None,None,None,None),(15.29,3.5,14.22,4.43,None,None)],
 'Pares':[(3.37,5.46,3.38,4.5,394,435),(7.21,5.47,6.37,5.1,276,402),
          (11.11,4.40,11,5.06,161,386),(16.17,4.5,15.78,4.81,85,368),(None,None,20.3,5.07,30,350)]}
def generar(archivo,base):
    D=distribuir.leer(distribuir.abrir(leer(ruta.parent/'Vegetacion/Ramas.json')))
    m=leer_muestras(Path(archivo))
    X=m[(m['E']>-100000)&(m['E']< -66500)&(m['N']>533000)&(m['N']<579000)&(m['clase']==5)]
    def columna(t):return np.stack([X[k]for k in t],axis=1).astype(float)
    xyz=columna(['E','N','Z'])*.001
    rgb=X['rgb'].astype(float)
    g=np.load(base/'Cotas.npy')*.01
    lista=[];alta=None
    for k,lect in lecturas.items():
        _,_,uv,en,_=marco(k)
        cam=leer(ruta/'Camaras.json')[k]['local']
        grupos=uv(D)
        for i,j,x,y,a,b in lect:
            if x is None:
                # Dos centros del lado oeste dividen cada masa en partes
                # laterales. Solo hay una lectura clara de fuste en la primera.
                q=None;root=None
            else:
                q=[x,y]
                if a is not None:
                    def error(p):
                        z=evaluar(g,en([p]))[0]
                        return np.r_[(proyectar(k,cam,[[*p,z]])[0]-[a,b])/[3,7],(p-[x,y])/[.756,.578]]
                    lim=6.659 if a==276 else 22.87
                    sol=least_squares(error,q,bounds=([.9,1.96],[lim,5.624]))
                    q=sol.x
                root=en(q)
            if i is not None:
                distancia=np.linalg.norm(grupos-[i,j],axis=1)
                assert distancia.min()<.033
                p=D[np.argmin(distancia),:3]
            else:
                # Quinto árbol del lado de los pares. Se observa un rebrote alto
                # sobre la posición visible en la foto y separado del anterior
                # por un descenso de la envolvente a U=18,5 metros.
                s,t=uv(xyz).T
                sector=(s>18.91)&(s<24.32)&(t>1.16)&(t<7.47)
                grupo=xyz[sector]
                z=float(np.quantile(grupo[:,2],.97))
                borde=grupo[grupo[:,2]>z-1.719,:2]
                posicion=np.median(borde,axis=0)
                V=grupo[grupo[:,2]>z-.286]
                p=V[np.argmin(np.linalg.norm(V[:,:2]-posicion,axis=1))]
                e,f=np.percentile(uv(borde),[1,99],axis=0)
                a0,b0=(f-e)*.5
                t=en([1,0])-en([0,0])
                alta=dict(x=float(p[0]),y=float(p[1]),z=float(p[2]),a=round(float(a0),4),b=round(float(b0),4),
                   giro=round(float(np.arctan2(t[1],t[0])),7),base=.47,indice=.431,luz=65,bordes=[.15,.12,.19,.09],
                   puntos=len(grupo),puntos_altos=len(V))
            sub=rgb[(np.linalg.norm(xyz[:,:2]-p[:2],axis=1)<2.06)&(xyz[:,2]>p[2]-4.1)]
            drg=float(np.median(sub[:,0]-sub[:,1]))
            color=[.191,.068,.107]if k=='Pares'and drg>2 else None
            if root is not None:
                assert q[1]<5.76 and min(abs(q[0]-w) for w in [8.22,24.63])>1.51
            lista.append(dict(lado=k,x=float(p[0]),y=float(p[1]),muestras=len(sub),dominante=drg,
                rgb=np.median(sub,axis=0).tolist(),tinte=color,
                apoyo=None if root is None else root.round(6).tolist(),uv=None if q is None else np.round(q,5).tolist(),
                referencia=None if a is None else [a,b],error_px=None if a is None else round(float(np.linalg.norm(error(q)[:2]*[3,7])),3)))
    assert len([p for p in lista if p['tinte']])==2
    print(alta)
    print([(p['uv'],p['error_px'])for p in lista])
    escribir(ruta/'Copas.json',dict(estado='Contraste local del pie con las dos fotografías del Catastro. Ajustes orientativos. Los dos centros de copa que caían en la calzada ya no reciben un fuste. Los apoyos se estiman dentro del parterre, tres son solo una hipótesis de agrupación. La copa adicional tiene un núcleo en el vuelo de 2025 y un pie en la foto. Tinte aproximado en dos de los grupos. No hay datación de la foto ni comprobación de campo.',extra=alta,grupos=lista))
if __name__=='__main__':generar(sys.argv[1],Path(sys.argv[2]))
