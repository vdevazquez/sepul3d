"""Paños con taladros. La sección de cada arco es una interpretación
métrica de las lecturas en Camaras.json. Altura local respecto a 900 m.
Las perforaciones se triangulan antes de entrar en Blender. No se pinta
una mancha oscura en el plano exterior de la pared para simular el vano.
"""
from ajuste import *
from alrededor import guardar
from math import sin,cos,pi

def abertura(x,r,a,z,h,n=16):
    return [x,r,a,z,h,n]
def boca(x,r,a,z,h,n):
    if h==0:return [(x-r,a),(x+r,a),(x+r,z),(x-r,z)]
    return [(x-r,a),(x+r,a)]+[(x+r*cos(t*pi/n),z+h*sin(t*pi/n))for t in range(n+1)]
def paño(a,b,piso,alto,huecos):
    p=Polygon([(a,piso),(b,piso),(b,alto),(a,alto)])
    for h in huecos:
        q=Polygon(boca(*h))
        assert p.intersection(q).area>0
        p=p.difference(q)
    m=cubierta(p,lambda xy:np.zeros(len(xy)))
    return dict(extremos=[a,b,piso,alto],huecos=huecos,puntos=[q[:2]for q in m['puntos']],tri=m['tri'],borde=m['limite'])
def construir():
    m={}
    # Tres vanos sobre la galería. El primero se prolonga bajo el coro alto.
    m['galeria']=paño(-5.579,7.144,69,81.036,[abertura(x,1.514,77.894,79.495,1.018,24)for x in [-1.483,1.91,5.324]])
    m['gemelos']=paño(13.517,16.477,69,80.928,[abertura(x,.526,77.922,79.793,.576)for x in [14.392,15.731]])
    m['portal']=paño(7.127,13.553,76.382,83.662,[abertura(10.318,1.344,76.239,80.829,1.342,36)])
    m['boveda']=paño(.51,4.987,79.707,83.69,[abertura(2.777,1.841,79.425,80.45,1.923,28)])
    m['nave']=paño(-.726,23.272,69,87.767,
        [abertura(x,.52,84.012,85.312,.541)for x in [6.328,19.475]]+[abertura(10.313,1.051,76.46,79.405,.844,24)])
    m['capilla']=paño(16.444,25.721,69,82.878,[abertura(21.54,.414,81.078,82.286,0)])
    m['coro']=paño(-5.505,.057,81.203,84.365,[abertura(-2.717,.711,81.349,83.647,0)])
    datos=leer(ruta/'Cubiertas.json')
    oeste=datos['torre']['abscisa_local_u']
    este=24.66;sur=17.545;norte=25.58
    esquinas=[(oeste,sur),(este,sur),(este,norte),(oeste,norte)]
    tramos={}
    for k,(A,B)in enumerate(zip(esquinas,esquinas[1:]+esquinas[:1])):
        lado='SENO'[k]
        l=round(float(np.linalg.norm(np.subtract(B,A))),6)
        c=l*.5
        tramos[lado]=[A,B,l]
        # Los niveles de las impostas se resuelven de modo continuo en las esquinas.
        pares=[abertura(c+d,r,p,z,r,18)for p,z,r,dx in
               [(89.475,91.523,.614,.974),(92.872,95.077,.642,1.002),(96.157,98.689,.834,1.046)] for d in (-dx,dx)]
        ciegos=[];saeteras=[]
        if lado in 'EN':
            ciegos=[abertura(c+d,1.416,68.62,82.273,1.448,24)for d in (-1.995,1.995)]
        if lado=='E':
            saeteras=[abertura(c+.015,.272,79.299,80.409,.255),abertura(c+.039,.522,84.968,86.671,.517)]
        if lado=='O':
            saeteras=[abertura(c+.176,.589,77.488,79.116,.592)]
        nombre='torre'+lado
        m[nombre]=paño(0,l,69,101.153,pares+ciegos+saeteras)
        m[nombre+'Interior']=paño(0,l,69.012,101.14,[abertura(q[0],q[1]-.087,q[2]+.01,q[3],q[4]-.087,q[5]) for q in pares]+saeteras)
    perfil=dict(estado='Alzados de estudio, alturas y despieces inferidos de fotografías. Vano pasante en el modelo, sin permiso de acceso al interior en la visita.',
        muros=m,campanario=tramos)
    (ruta/'Muros.json').write_text(json.dumps(perfil,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    guardar(ruta/'Barrio.json',-131.25,450.,-37.5,556.25)
    print(sum(len(t['tri'])for t in m.values()),sum(len(t['puntos'])for t in m.values()))
if __name__=='__main__':construir()
