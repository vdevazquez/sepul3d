"""Genera para Blender el mismo suelo de la visita al pie del edificio.
El perímetro se ajusta a la retícula de 1.25 metros. El objeto no se exporta al juego.
"""
from datos import *
from decodificar import terreno,extraer as leer_lote

def tramo():
    perfil=leer(casa/'SanBartolome/Bartolome.json')
    col=perfil['col']
    for A,B in zip(col,col[1:]):
        for a,b,c,d in zip(A,B,B[1:],A[1:]):
            if b[1]!=c[1]:yield a,b,c
            if a[1]!=d[1]:yield a,c,d
def terreno_exterior(x0,y0,x1,y1):
    g=terreno(leer_lote()['Terreno'])
    for k in (x0,y0,x1,y1):assert (k/.125)%10==0
    assert x0>152.5 or y0>152.5 or x1< -152.5 or y1< -152.5
    perfil=leer(casa/'SanBartolome/Bartolome.json')
    picota=leer(casa/'SanBartolome/Picota.json')
    # Solo se lee la ampliación si existe y la ventana alcanza la zona de La Peña.
    acceso=casa/'LaPena/Accesos.json'
    otros=leer(acceso)['suelos'] if y1>490 and acceso.exists() else []
    acceso=casa/'Castron/Accesos.json'
    if y1>540 and acceso.exists():otros+=leer(acceso)['suelos']
    indice={};caras=[]
    def i(q):
        llave=tuple(map(float,q))
        if llave not in indice:indice[llave]=len(indice)
        return indice[llave]
    def p(x,y):
        return x,y,int(g[round((747.5-y)*.8),round((x+747.5)*.8)])/100
    for x in np.arange(x0,x1,1.25):
        for y in np.arange(y0,y1,1.25):
            if perfil['x0']<=x<perfil['x1'] and perfil['y0']<=y<perfil['y1']:continue
            if picota['x0']<=x<picota['x1'] and picota['y0']<=y<picota['y1']:continue
            if any(k['x0']<=x<k['x1'] and k['y0']<=y<k['y1']for k in otros):continue
            a,b,c,d=[i(p(x+u,y+v)) for u,v in [(0,0),(1.25,0),(1.25,1.25),(0,1.25)]]
            caras.extend([[a,b,c],[a,c,d]])
    for t in tramo():
        x,y=np.mean(t,axis=0)[:2]
        if x0<=x<x1 and y0<=y<y1:caras.append([i(q)for q in t])
    for f in picota['tri']:
        t=[picota['puntos'][j]for j in f]
        x,y=np.mean(t,axis=0)[:2]
        if x0<=x<x1 and y0<=y<y1:caras.append([i(q)for q in t])
    for k in otros:
        for f in k['tri']:
            t=[k['puntos'][j]for j in f]
            x,y=np.mean(t,axis=0)[:2]
            if x0<=x<x1 and y0<=y<y1:caras.append([i(q)for q in t])
    return dict(puntos=list(indice),caras=caras)
def guardar(p,*caja):
    p.write_text(json.dumps(terreno_exterior(*caja),separators=(',',':'))+'\n',encoding='utf-8')
if __name__=='__main__':
    guardar(casa/'SanBartolome/Barrio.json',251.25,-62.5,310,-22.5)
