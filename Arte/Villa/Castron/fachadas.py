"""Huecos, paños, cubiertas y detalles observados de la plaza del Castrón.
Los parámetros de la restitución se documentan en camaras.py. En el bloque
par se invierte el sentido de recorrido de la cornisa para que el normal de
los dos cuerpos mire al exterior.
"""
from ajuste import *
from shapely.geometry.polygon import orient
from alrededor import guardar
from relieve import evaluar
def frentes(k,c,b):
    _,p,u,e,(a,q,z)=marco(k)
    j=1 if k=='Impares'else -1
    frente=[a,q,z][::j]
    l=LineString(frente)
    coords=list(orient(p,sign=1.).exterior.coords)[:-1]
    indice=coords.index(tuple(frente[0]))
    coords=coords[indice:]+coords[:indice]+[coords[indice]]
    assert np.max(abs(np.array(coords[:3])-frente))<.00001
    tramos={'Plaza':(coords[:3],[])}
    for i,(a,b1)in enumerate(zip(coords[2:],coords[3:])):
        tramos['Lateral'+str(i)]=([a,b1],[])
    z,h,d,w,ancho,alto,*ejes=c[7:]
    filas=tramos['Plaza'][1]
    for i,x in enumerate(ejes):
        t=x if j>0 else l.length-x
        for piso in range(3):
            if i%3==1 and piso==0:
                forma='portal';a=z;W,H=ancho,alto
            else:
                forma='postigos'
                if k=='Pares':
                    if piso==2:forma='blanca'
                    elif piso==1:forma='cristal'
                a=z+h+piso*d
                W,H=w,1.414
            filas.append([forma,round(t,6),round(a,6),round(W,6),round(H,6),.184 if forma=='portal'else .113])
    cuerpo=pared(b['malla'],b['base'],tramos)
    assert cuerpo['vanos']==18
    return dict(cuerpo=cuerpo,frentes=tramos,altura_umbral=z,ejes=ejes)
def reinterpretar():
    cub=leer(ruta/'Cubiertas.json')['bloques']
    fotos=leer(ruta/'Camaras.json')
    for k,b in cub.items():b.update(frentes(k,fotos[k]['local'],b))
    a=dict(origen=[437250,4572050,900],
         limites='Las fotos del Catastro no tienen fecha de captura corroborada. Las líneas de cada bloque se ajustan por separado. Los anchos se miden por pareja de ventanas. Las posiciones ocultas en las últimas crujías por los árboles y las de la planta recortada por la foto se han completado por repetición del módulo visible. No se asignan huecos a los traseros sin imagen. Huecos, acometidas, colores y herrajes son aproximaciones sin comprobación sobre el terreno.',
         estado='Estudio de los números 1, 2, 3 y 4 del Castrón en los bloques enfrentados según Direcciones INSPIRE 40227.',
         cuerpos=cub,camaras=fotos)
    escribir(ruta/'Casas.json',a)
    guardar(ruta/'Barrio.json',-121.25,528.75,-48.75,585.)
    print(sum(len(b['cuerpo']['caras'])for b in cub.values()))
if __name__=='__main__':reinterpretar()
