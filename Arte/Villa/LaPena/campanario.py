"""Campanario. Tres órdenes abiertos en cuatro caras. La salida de la cornisa,
el interior de la torre y el mobiliario son aproximaciones para lectura exterior."""
from taller_pena import *
def campana(x,d,z,r,h):
    bronce=col('555048')
    madera=col('614e3f')
    B(x-r*1.83,x+r*1.83,d-.077,d+.077,z+h*1.175,z+h*1.276,madera,'Madera')
    B(x-r*.571,x+r*.571,d-r*.265,d+r*.265,z+h*.936,z+h*1.398,nogal,'Madera')
    for sgn in [-1,1]:
        a=x+r*.424*sgn
        B(a-.026,a+.026,d-r*.318,d+r*.318,z+h*.817,z+h*1.35,hierro,'Metal')
    q=[(.93,.27),(.86,.43),(.79,.54),(.51,.584),(.248,.695),(.14,.841),(.07,.982),(.01,1),(-.012,.929),(.068,.811),(.182,.669),(.515,.485),(.764,.422),(.801,.34)]
    balaustre(x,d,[(z+t*h,u*r)for t,u in q],bronce,'Metal',16)
    for t,b in [(.109,.947),(.741,.56),(.786,.555)]:
        D((x,d,z+t*h),(x,d,z+t*h+.025),b*r,col('908066'),'Metal',16)
    D((x,d,z+h*.48),(x,d,z-.153),.034,hierro,'Metal',6)
    M.sphere((x,d,z-.128),.076,hierro,'Metal',8,4)
def torre():
    for k,(A,Z,w)in P['campanario'].items():
        paño(A,Z)
        nom='torre'+k
        pared(nom,.0,-.224,torreon)
        pared(nom+'Interior',-.223,-.965,scale(torreon,.815))
        u=w*.5
        cornisa(.003,w-.003,0,89.364,.152,ceniza)
        cornisa(-.027,w+.027,0,101.187,.162,torreon)
        # Tras la primera imposta las jambas se ensanchan hacia la cámara.
        for j,(x,r,p,z,h,n)in enumerate(P['muros'][nom]['huecos'][:6]):
            dovelas(x,z,r-.003,h-.003,.197,-.037,.018,piedra,13)
            for signo in [-1,1]:
                a=x+r*signo
                dintel(a+signo*.046,-.032,z+.016,.105,.097,piedra)
                if j>=2:
                    if j>=4 and (a-u)*signo<0:continue
                    columna(a,-.127,p,z+.015,.098,piedra,True)
            if j>=4 and k in 'SE':
                campana(x,-.472,p+.934,.488,1.005)
            if j<2 and k in 'EO':
                D((x-r-.044,-.534,p+1.57),(x+r+.044,-.534,p+1.57),.048,hierro,res=6)
        for t in [-.147,.147]:
            columna(u+t,-.001,96.168,98.689,.102,marco)
        if k in 'EN':
            # Arcos ciegos. Su fondo está 22 cm detrás del plano del fuste.
            for x,r,p,z,h,n in P['muros'][nom]['huecos'][6:8]:
                dovelas(x,z,r-.002,h-.002,.153,-.046,.012,torreon,19)
                B(x-r-.02,x+r+.02,-.219,.025,72.05,77.57,ceniza,mu)
            cornisa(.016,w-.016,.005,77.602,.097,ceniza)
        if k=='E':
            for j,(x,r,p,z,h,n)in enumerate(P['muros'][nom]['huecos'][-2:]):
                baqueton(x,.014,z,r+.023,h+.023,.039,piedra)
                M.plate([(x-r-.037,p-.005),(x+r+.037,p-.005)]+[(x+(r+.038)*cos(t*pi/n),z+(h+.038)*sin(t*pi/n))for t in range(n+1)],-.97,-1.041,sombra)
                if j:
                    for q in (-1,1):
                        columna(x+q*.5,-.043,p,z,.081,marco,True)
                        B(x+q*.127,x+q*.571,-.415,-.485,p-.048,z+.012,piedra,fina)
                    arco(x,-.41,z,.001,.001,[(0,0),(.581,0),(.581,-.071),(0,-.07)],piedra,n=16)
            for h in [82.287,82.602,82.927,83.211]:
                D((w-.138,-.036,h),(w-.138,.139,h),.028,hierro)
                D((w-.138,.139,h-.022),(w-.138,.139,h+.067),.043,nogal,'Metal',7)
            D((w-.138,.111,82.124),(w-.138,.111,83.338),.034,hierro)
        if k=='O':
            x,r,p,z,h,n=P['muros'][nom]['huecos'][-1]
            cornisa(-.037,w+.037,0,86.585,.226,ceniza)
            hilera(.13,w-.13,0,86.424,.64)
            M.plate([(x-r-.021,p-.01),(x+r+.021,p-.01)]+[(x+(r+.03)*cos(t*pi/n),z+(h+.03)*sin(t*pi/n))for t in range(n+1)],-.875,-1.032,nogal,'Madera')
            for i in range(-4,5):B(x+.117*i-.006,x+.117*i+.006,-.867,-.876,p,z+sqrt(max(.001,h*h-(i*.117)**2)),sombra,'Madera')
            dovelas(x,z,r,h,.153,-.031,.036,torreon,13)
    M.map=en
    A,Z,L=P['campanario']['S']
    B(A[0]+.39,Z[0]-.39,A[1]+.38,P['campanario']['N'][0][1]-.38,89.154,89.449,sombra,'Madera')
    # Pequeña veleta y varilla sobre el faldón que se distinguen en la vista de plaza.
    D((19.784,21.11,102.167),(19.784,21.11,103.874),.033,hierro)
    D((19.341,21.11,103.535),(20.261,21.11,103.535),.036,hierro)
    M.sphere((19.784,21.11,103.16),.094,hierro,'Metal',8,4)
    D((21.005,21.395,102.431),(21.005,21.395,106.19),.018,ceniza,res=5)

