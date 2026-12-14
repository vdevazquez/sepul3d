"""Modelos provisionales de bancos de las dos plazas y papelera de la esquina de la cárcel."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
datos=read(aqui/'Lectura_moviles.json')
s,c,l=setup('Bancos del Trigo y España')
s.render.resolution_x=1440;s.render.resolution_y=980;s.cycles.max_bounces=2
floor2025(s,l,(53,-25),44)
M=Model('Moviles_ensayo',(54,-27,79),'PNOA LiDAR 13/09/2025 · siete bancos de España, comprobación con Rowanwindwhistler, 18/08/2012 y Jl FilpoC, 18/02/2025. Trigo, interpretación de Benjamín Núñez González, 02/07/2016. Ver Fotografias.csv y Espacio_publico.md. No se incluyen texturas fotográficas.')
camaras=[]
for nombre,xy,obj,f in [
    ('La papelera de la esquina',(31.28,-35.54),(33.63,-32.675,78.109),42.1),
    ('Bajo la reja del Trigo',(26.61,-33.95),(22.836,-32.251,78.00),49.5),
    ('Bancos hacia el reloj',(71.66,-19.34),(67.35,-15.86,79.70),27.6)]:
    cam=camera(s,l,(*xy,zsuelo(*xy)+1.65),obj,f)
    cam.name=nombre+' · 1,65 m';camaras.append(cam)
muebles=[]
def comenzar(k,p,t,largo,ancho,alto):
    o=Vector(p);u=Vector(t).normalized();v=Vector((u.y,-u.x))
    def marco(q):
        x,y,z=q
        return Vector((*(o+x*u+y*v),z))
    M.map=marco
    puntos=[list(map(lambda v:round(v,5),marco((i*(largo*.5+.002),j*(ancho*.5+.002),0))[:2]))for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]]
    # El contorno de colisión se consume a partir de la esquina 0 en el prototipo.
    # Se parte de la esquina más baja para conservar la tapa horizontal y cubrir toda la altura visible.
    i=min(range(4),key=lambda j:zsuelo(*puntos[j]))
    puntos=puntos[i:]+puntos[:i]
    muebles.append(dict(elemento=k,puntos=puntos,alto=round(alto-zsuelo(*puntos[0])+.003,4)))
    return lambda x,y:zsuelo(*marco((x,y,0)).xy)
def asiento(ficha):
    x,y,z=ficha['asiento_xyz_m']
    L,A=datos['ancho_m'],datos['fondo_m']
    suelo_local=comenzar(ficha['id'],(x,y),datos['t'],L,A,z)
    granito=scale(col('ccb99e'),M.r.uniform(.943,1.055))
    borde=scale(granito,.893)
    # Dos pies independientes con una garganta central y remate ensanchado. La parte enterrada evita huecos por el peralte.
    for pos in (-.442,.442):
        def seccion(z0,a,b):
            return [(pos+i*a,j*b,z0) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        pb=min(suelo_local(pos+i*.104,j*.176)for i in [-1,1]for j in [-1,1])-.036
        tabla=[(pb,.103,.179),(z-.442,.103,.179),(z-.412,.096,.136),
               (z-.330,.078,.115),(z-.251,.078,.132),(z-.188,.089,.198),(z-.164,.097,.210)]
        for idx,(p,q) in enumerate(zip(tabla,tabla[1:])):
            M.prism(seccion(*p),seccion(*q),scale(granito,[.773,.854,.929,.878,.927,.981][idx]))
        M.box(pos-.119,pos+.119,-.208,.208,z-.17,z-.152,borde)
    def redondo(a,b,r,C):
        return [(i*(a-r)+r*cos((k+j/C)*pi/2),h*(b-r)+r*sin((k+j/C)*pi/2))
                for k,(i,h) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])for j in range(C+1)]
    def losa(h,w):
        return [(px,py,z+h)for px,py in redondo(L*.5-w,A*.5-w,.056,3)]
    perfil=[(-.159,.059),(-.138,.061),(-.117,.013),(-.091,.001),(-.064,.0),(-.042,.002),(-.024,.012),(-.010,.026),(-.003,.045),(.0,.076)]
    for j,(p,q) in enumerate(zip(perfil,perfil[1:])):
        M.prism(losa(*p),losa(*q),scale(granito,[.785,.92,.966,1,1.01,1.04,1.07,1.09,1.068][j]))
for ficha in datos['bancos']:asiento(ficha)

def madera_reja(ficha):
    z=ficha['pie_z_m']
    suelo_local=comenzar(ficha['id'],ficha['centro_xy_m'],ficha['t'],ficha['ancho_m'],ficha['fondo_m'],z+ficha['alto_m'])
    acero=col('353332');hierro=col('262626');nogal=col('744632')
    # Listones horizontales con separación y canto. El respaldo no queda vertical.
    for j in range(5):
        y=-.166+j*.094;h=z+.417+.085*(y-.026)**2
        M.box(-.934,.934,y-.043,y+.043,h-.036,h,scale(nogal,M.r.uniform(.79,1.14)),'Madera')
    for j in range(4):
        h=z+.487+j*.101;y=-.178-j*.035
        R=[(-.934,y,h),(-.934,y-.032,h+.093),(-.934,y-.064,h+.082),(-.934,y-.032,h-.011)]
        M.prism(R,[(.934,a,b)for _,a,b in R],scale(nogal,M.r.uniform(.825,1.122)),'Madera')
    for x in [-.696,.696]:
        for y in [-.177,.219]:
            h=suelo_local(x,y)-.045
            M.box(x-.034,x+.034,y-.037,y+.037,h,z+.082,hierro,'Metal')
            M.pipe([(x,y,z+.08),(x,.66*y,z+.207),(x,.64*y,z+.296),(x,y,z+.393)],.026,acero,'Metal',8)
        M.pipe([(x,.291,z+.381),(x,-.178,z+.374),(x,-.231,z+.494),(x,-.314,z+.778)],.023,acero,'Metal',9)
        M.pipe([(x,.176,z+.414),(x,.25,z+.544),(x,.236,z+.619),(x,.182,z+.644),(x,-.188,z+.645)],.018,acero,'Metal',8)
        M.cyl((x,-.164,z+.26),(x,.17,z+.26),.016,hierro)
        for j in range(4):
            h=z+.532+j*.101;y=-.188-j*.035
            M.cyl((x,y-.017,h),(x,y+.009,h),.011,acero,'Metal',8)
    M.cyl((-.706,.005,z+.263),(.706,.005,z+.263),.018,acero)
def papelera(ficha):
    z=ficha['pie_z_m']
    suelo_local=comenzar(ficha['id'],ficha['centro_xy_m'],ficha['t'],ficha['ancho_m'],ficha['fondo_m'],z+ficha['alto_m'])
    gris=col('606364');chapa=col('797b77');sombra=col('292a27')
    M.cyl((0,-.153,suelo_local(0,-.153)-.05),(0,-.153,z+1.141),.034,hierro,'Metal',10)
    M.cyl((0,-.153,z+.011),(0,-.153,z+.099),.052,hierro,'Metal',10,.044)
    C=lambda a,b,r,R,k:M.cyl((0,.012,z+a),(0,.012,z+b),r,k,'Metal',18,R)
    C(.631,.681,.116,.148,gris);C(.678,1.084,.148,.173,chapa)
    C(.684,.699,.152,.152,gris);C(1.079,1.109,.182,.182,gris)
    C(1.105,1.125,.177,.177,sombra)
    for i in range(18):
        a,b=i*tau/18,(i+1)*tau/18
        R=[(r*cos(t),.012+r*sin(t))for t,r in [(a,.182),(b,.182),(b,.16),(a,.16)]]
        M.prism([(*u,z+1.108)for u in R],[(*u,z+1.175)for u in R],gris,'Metal')
    M.box(-.084,.084,-.127,-.088,z+1.139,z+1.192,metal,'Metal')
    for j in range(12):
        t=tau*j/12
        M.cyl((.156*cos(t),.012+.156*sin(t),z+.883),(.167*cos(t),.012+.167*sin(t),z+.883),.009,sombra,'Metal',6)
hierro=col('343637')
madera_reja(datos['trigo']['muebles'][0]);papelera(datos['trigo']['muebles'][1])
(aqui/'mobiliario_moviles.json').write_text(json.dumps(muebles,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
terminar(s,M,camaras,dict(sustituye_visual=[],sobre_parte=[],mobiliario='mobiliario_moviles.json',
    colision='Nueve cajas según huella y tapa de la pieza. No se modifican las calles ni la cota del suelo.',
    lectura='Lectura_moviles.json',orden=[m['elemento']for m in muebles],
    limites='Ensayo sin medición terrestre. Paso regular estimado en siete bancos, cuarto parcialmente oculto. Contrastar si continúan el banco y la papelera del Trigo de 2015 y 2016, cuya presencia en 2025 queda sin verificar.'))
