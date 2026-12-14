"""Plaza de España de Sepúlveda. Parte_0821. Faldones según LiDAR. Alzado leído en foto de 2012.
Escala en m. X de izq. a der. del alzado, Y hacia el interior. Sin texturas externas."""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=aqui
from taller import *
s,c,l=setup('Plaza de España · 0821 · frente de tres ejes')
s.render.resolution_x=1024;s.render.resolution_y=1152
M=Model('Plaza821_ensayo',(67.595,-10.325,78.61),'DGC 40227, Parte_0821. Vuelo LiDAR 13/09/2025. Interpretación de CañónDelRiaza20120818173534SAM 0819, Rowanwindwhistler, 18/08/2012. Commons CC BY-SA 3.0. Ver Fotografias.csv y LEEME.md. Estudio sujeto a medición.')
p=list(map(Vector,parts[821][1][0]))
A=p[0];W=(p[7]-A).length;t=(p[7]-A).normalized();n=Vector((-t.y,t.x))
q=[Vector(((v-A).dot(t),(v-A).dot(n))) for v in p]
def marco(v):
    x,y,z=v
    return Vector((*(A+x*t+y*n),78.61+z))
M.map=marco
suelo=read(aqui.parent/'Nube'/'suelo2025.json')
def piso(x,y):
    X,Y=marco((x,y,0)).xy
    i,j=(152.5-Y)*2,(152.5+X)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    # Interpolación sobre los mismos triángulos del laboratorio (diagonal SO–NE no utilizada).
    if u>v:return (1-u)*suelo[a][b]+(u-v)*suelo[a+1][b]+v*suelo[a+1][b+1]-78.61
    return (1-v)*suelo[a][b]+(v-u)*suelo[a][b+1]+u*suelo[a+1][b+1]-78.61
r=M.r
def varias(c,a=.92,b=1.09):return scale(c,r.uniform(a,b))
crudo=col('c7ad94');cal=col('d2b292');mortero=col('ad9986');piedra=col('d2b494')
zocalo=col('c5a587');dintel=col('d2b798');filete=col('e6ceb1');sombra=col('a78b77')
teja=col('975f45');pizarra=col('5e6062');metal=col('343439');hierro=col('201e1c')
puerta=col('4b342b');pino=col('805e42');vidrio=col('7891a4')
# Dos superficies ajustadas a la nube de septiembre de 2025 en las coordenadas del frente.
def F(x,y):return .028382*x+.324335*y+91.50777-78.61
def B(x,y):return -.05677*x-.31872*y+96.21447-78.61
def corte(P,f):
    Q=[]
    for a,b in zip(P,P[1:]+P[:1]):
        u,v=f(*a),f(*b)
        if u>0:Q.append(a)
        if (u>0)!=(v>0):Q.append(a+(b-a)*(u/(u-v)))
    return [v for i,v in enumerate(Q) if (v-Q[i-1]).length>1e-4]
def bloque(P,b,h,c,tag='Piedra'):
    M.prism([(*v,b(*v)) for v in P],[(*v,h(*v)) for v in P],c,tag)
def dividir(P,fn):
    otra=B if fn==F else F
    return corte(P,lambda x,y:otra(x,y)-fn(x,y))
# Recorte a y=.34 del relleno portante. Los quiebros siguen los ocho vértices 0821.
for fn in [F,B]:
    Q=dividir(q,fn)
    bloque(corte(Q,lambda x,y:y-.34),lambda x,y:-5.40,lambda x,y:fn(x,y)-.12,crudo)
    bloque(Q,lambda x,y:fn(x,y)-.145,fn,teja,'Teja')
bloque(corte(q,lambda x,y:.34-y),lambda x,y:12.48,lambda x,y:F(x,y)-.115,cal)
bloque([Vector(v) for v in [(0,0),(0,-.294),(W,-.294),(W,0)]],lambda x,y:F(x,y)-.12,F,teja,'Teja')
# Hiladas frontales, hasta el primer límite confirmado del faldón de la parcela.
for k in range(38):
    x=.151+(k+.5)*(W-.28)/38
    superior=min(6.75-x*.175,(x-.067)*q[1].y/q[1].x)
    M.cyl((x,-.29,F(x,-.29)-.009),(x,superior,F(x,superior)-.009),.063,varias(teja,.78,1.24),'Teja',7)
for a,b in [(0,.18),(.18,W)]:
    Q=[Vector(v) for v in [(a,-.25),(b,-.25),(b,.015),(a,.015)]]
    bloque(Q,lambda x,y:F(x,y)-.239,lambda x,y:F(x,y)-.095,dintel)
# Revestimiento, cornisa y lectura de los huecos de la toma oblicua de 2012.
# X del eje, ancho, arranque y dintel de cada planta, según Plaza821.csv.
planos=[
    [( .946,.983), (3.835,1.619), (6.291,.779)],
    [(1.824,1.051),(3.927,1.036),(6.081,.985)],
    [(1.819,1.081),(3.926,1.050),(6.102,1.041)],
    [(1.783,1.043),(3.876,1.001),(6.066,.968)]]
altos=[(-5.4,0.,2.629,3.911),(3.911,3.911,6.178,7.248),(7.248,7.248,9.506,10.211),(10.211,10.211,12.235,12.48)]
def perfil(x0,x1,y,z0,z1,a,b,c,tag='Piedra',umbral=True):
    M.box(x0-a,x0,y-b,y,z0,z1,c,tag)
    M.box(x1,x1+a,y-b,y,z0,z1,c,tag)
    M.box(x0-a,x1+a,y-b,y,z1,z1+a,c,tag)
    if umbral:M.box(x0-a,x1+a,y-b,y,z0-a,z0,c,tag)
tono=col('e2c29f');dintel=col('cdaa8a');ojiva=col('ceb396');junquillo=col('f0d7b1')
metal=col('322f2c');pino=col('58453b');postigo=col('332a24');vidrio=col('7e827f')
for j,(inferior,base,techo,limite) in enumerate(altos):
    previo=0.
    for i,(x,ancho) in enumerate(planos[j]):
        h=base if j else min(-.023,piso(x,0)-.02)
        z=techo if j or i!=2 else 2.329
        a=x-ancho*.5;b=x+ancho*.5
        if previo==0:bloque(corte(corte(q,lambda x,y:.34-y),lambda x,y:a-x),lambda x,y:inferior,lambda x,y:limite,cal)
        else:M.box(previo,a,0,.34,inferior,limite,cal)
        M.box(a,b,0,.34,z,limite,cal)
        if not j:M.box(a,b,0,.34,inferior,h,cal)
        previo=b
        # Jambas, recercados, marcos, postigos y cristales.
        M.box(a-.022,a+.025,-.023,.24,h,z,piedra)
        M.box(b-.025,b+.022,-.023,.24,h,z,piedra)
        M.box(a,b,-.023,.24,z-.007,z+.04,piedra)
        M.box(a,b,-.056,.236,h-.034,h+.021,piedra)
        perfil(a,b,.012,h,z,.112,.053,dintel,umbral=False)
        if j<3:perfil(a-.12,b+.12,.003,h,z+.12,.046,.054,tono,umbral=False)
        if j in [1,2]:perfil(a-.141,b+.141,-.032,h,z+.141,.022,.031,junquillo,umbral=False)
        M.box(a,b,.225,.327,h,z,postigo,'Madera')
        M.box(a+.052,b-.052,.169,.24,h+.026,z-.053,pino,'Madera')
        if not j:
            # Cara baja parcialmente tapada por mesas y toldo en la imagen. Se evita el mobiliario no corroborado.
            if i==1:
                for u,v in [(a+.073,x-.056),(x+.056,b-.073)]:
                    M.box(u,v,.143,.177,h+.794,z-.134,col('413e36'),'Cristal')
                    M.box(u,v,.115,.176,h+.134,h+.711,col('65462f'),'Madera')
                    perfil(u,v,.139,h+.134,h+.711,.018,.052,postigo,'Madera')
                    M.box(u,v,.097,.171,h+.823,h+.867,col('a29477'),'Metal')
                M.box(x-.04,x+.04,.063,.12,h+.942,h+1.018,metal,'Metal')
                # Placa neutra, sin reproducir texto de negocio.
                M.box(a-.034,b+.034,-.121,-.015,2.786,3.179,col('947351'),'Madera')
                perfil(a,b,-.106,2.817,3.143,.018,.028,col('b6925d'),'Madera')
            else:
                for k in range(5):M.box(a+.035+k*ancho*.183,a+.035+(k+.972)*ancho*.183,.143,.188,h+.057,z-.076,varias(postigo,.78,1.15),'Madera')
                for Z in [h+.276,h+1.702]:M.box(a+.092,b-.091,.117,.157,Z,Z+.055,col('3b3430'),'Metal')
            continue
        sombra_cristal=col('302e28') if j==3 and i==1 else vidrio
        for d in (-1,1):
            xm=x+d*ancho*.222;u=xm-ancho*.172;v=xm+ancho*.172
            for z0,z1 in [(h+.697,z-.789),(z-.728,z-.1)]:
                M.box(u,v,.145,.186,z0,z1,varias(sombra_cristal,.80,1.13),'Cristal')
            M.box(u,v,.108,.188,h+.11,h+.607,varias(pino),'Madera')
            perfil(u,v,.127,h+.11,h+.607,.021,.051,postigo,'Madera')
        M.box(x-.039,x+.039,.114,.191,h+.042,z-.089,postigo,'Madera')
    bloque(corte(corte(q,lambda x,y:.34-y),lambda x,y:x-previo),lambda x,y:inferior,lambda x,y:limite,cal)
# Hiladas indicadas en la imagen. Se conserva el sobreancho del quiebro del testero.
for a,b,h,H in [(0,.404,-2,3.2),(1.524,2.872,-2,3.235),(4.791,5.786,-2,3.175),(6.838,W,-2,3.242)]:
    M.box(a,b,-.022,.013,h,H,varias(piedra))
    M.box(a,b,-.058,-.014,h,.558,varias(sombra))
    M.box(a,b,-.075,-.036,.553,.642,zocalo)
    M.box(a,b,-.081,-.026,2.508,2.557,filete)
for j,(inferior,h,z,H) in enumerate(altos[1:3],start=1):
    for x,w in [(.57,.423),(2.887,.403),(4.986,.411),(7.155,.299)]:
        a=x-w;b=x+w
        for side in (-1,1):
            u=x+side*w
            M.box(u-.03,u+.03,-.046,.01,h+.09,z+.062,dintel)
            M.box(u-.012,u+.012,-.056,.01,h+.114,z+.059,junquillo)
            M.pipe([(u,-.04,z+.039),(u-.122*side,-.04,z+.141),(x,-.04,z+.141)],.027,piedra,'Piedra',5)
        for k in range(3):M.box(a,b,-.018,.001,h+.545+k*.632,h+.556+k*.632,sombra)
# Tres cuerpos de forja. Dos balcones corridos, un antepecho menos profundo en la planta superior.
for j,(h,vuelo) in enumerate([(3.911,.731),(7.248,.674),(10.211,.276)],1):
    g=vuelo
    M.box(.011,W-.012,-g,.012,h-.188,h-.026,col('b49279'))
    M.box(-.045,W+.006,-g-.068,.018,h-.066,h+.028,varias(piedra))
    M.box(.018,W-.015,-g+.04,.015,h-.249,h-.181,col('987860'))
    M.box(.02,W+.04,-g+.093,.017,h-.322,h-.243,tono)
    if j<3:
        M.box(.103,W-.062,-.178,.019,h-.451,h-.32,dintel)
        for u in [.31,1.611,3.615,5.747,7.229]:
            M.box(u-.109,u+.109,-g+.108,.01,h-.37,h-.207,piedra)
            M.box(u-.084,u+.084,-.287,.01,h-.526,h-.341,piedra)
    xa,xb=.078,W-.076
    for z in [h+.082,h+1.009]:
        M.box(xa-.019,xb+.019,-g-.005,-g+.04,z-.017,z+.017,metal,'Metal')
    for k in range(49):
        x=xa+(xb-xa)*k/48
        if j==3 and (2.453<x<3.271 or 4.574<x<5.453):continue
        M.cyl((x,-g+.019,h+.038),(x,-g+.019,h+1.022),.0108,hierro,'Metal',5)
        if k%4==0:M.cyl((x,-g+.019,h+.039),(x,-g+.019,h+.218),.026,metal,'Metal',6,.016)
        if k%12==0:
            M.cyl((x,-g+.019,h+1.002),(x,-g+.019,h+1.115),.036,metal,'Metal',6,.012)
    for x in [xa,xb]:
        for k in range(max(1,round(g/.14))):
            y=(k+1)*(-g+.019)/(max(1,round(g/.14))+1)
            M.cyl((x,y,h+.044),(x,y,h+1.005),.011,metal,'Metal',5)
        for z in [h+.082,h+1.009]:M.box(x-.019,x+.019,-g,.007,z-.018,z+.018,metal,'Metal')
    if j==3:
        for x in [.603,2.872,4.963,7.113]:
            M.box(x-.302,x+.302,-.063,.017,h+.109,h+.964,dintel)
            perfil(x-.247,x+.247,-.053,h+.184,h+.905,.043,.039,tono)
            for k in [-1,1]:
                M.pipe([(x,-.104,h+.327),(x+.139*k,-.104,h+.493),(x+.091*k,-.104,h+.683),(x,-.104,h+.708)],.018,sombra,'Piedra',6)
# Soportes de forja sobre antepecho, gancho de lámpara lateral y bajante.
for j in (1,2):
    z=altos[j][2]-.30
    for x in [2.242,4.458]:
        M.pipe([(x,-.037,z-.338),(x,-.126,z+.04),(x,-.431,z+.111),(x,-.617,z+.018),(x,-.654,z-.121)],.016,metal,'Metal',6)
        M.pipe([(x,-.026,z-.306),(x,-.284,z+.096)],.013,metal,'Metal',6)
M.cyl((.03,-.301,F(.03,-.301)-.073),(W,-.301,F(W,-.301)-.073),.071,pizarra,'Metal',9)
M.pipe([(.114,-.099,-.55),(.114,-.099,3.353),(.071,-.208,3.5),(.071,-.201,3.979),(.071,-.093,4.122),(.071,-.093,12.391),(.071,-.307,F(.071,-.307))],.049,pizarra,'Metal',9)
for h in [.872,3.146,4.198,7.502,10.41,12.213]:M.cyl((.095,-.083,h),(.095,-.083,h+.067),.073,metal,'Metal',7)
for k in range(2):M.pipe([(.04,-.045,3.318+.064*k),(3.299,-.065,3.305+.053*k),(W,-.048,3.366+.063*k)],.017,hierro,'Metal',6)
floor2025(s,l,(67,-10),29)
def camara(local,objetivo,lente,nombre):
    x,y=local
    cam=camera(s,l,marco((x,y,piso(x,y)+1.65)),marco(objetivo),lente)
    cam.name=nombre+' · 1,65 m'
    return cam
oblicua=camara((-7.055,-14.262),(3.089,-.04,6.165),39.7,'Entrada desde el Trigo')
detalle=camara((3.725,-7.784),(3.356,-.21,3.783),30.7,'Carpintería y forja')
principal=camara((4.015,-15.473),(3.821,0,6.172),40.52,'Lectura de alzado')
# Cielo de estudio. Iluminación directa del frente sur.
w=s.world.node_tree
ilum=w.nodes['Background']
ilum.inputs['Strength'].default_value=.97
sky=w.nodes.new('ShaderNodeBackground')
sky.inputs['Color'].default_value=(.401,.669,1.,1.)
sky.inputs['Strength'].default_value=1.65
mezcla=w.nodes.new('ShaderNodeMixShader')
w.links.new(w.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mezcla.inputs[0])
w.links.new(ilum.outputs[0],mezcla.inputs[1]);w.links.new(sky.outputs[0],mezcla.inputs[2])
w.links.new(mezcla.outputs[0],w.nodes['World Output'].inputs[0])
s.cycles.max_bounces=2
s.cycles.adaptive_threshold=.027
for tag,(vs,fs,_) in M.mesh.items():
    for face in fs:
        assert len(set(tuple(vs[i]) for i in face))==len(face)
write(s,M,{'origen':'EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'sustituye_visual':[821],'colision':'Huella 0821. Sin acceso interior. Sin obstáculos exentos.',
    'ancho_frente_m':round(W,3),'espesor_alzado_m':.34,'ejes_desde_extremo_oeste_m':planos,
    'limites':'Lectura de 2012. Zócalo hacia la plaza y aperturas de planta baja parcialmente ocultas, requieren fotografía reciente. Testeros y trasera sin desarrollar. Sin nombres y sin extrapolar mobiliario al terreno.'})
if os.getenv('RENDER') and not os.getenv('UNICA'):
    for idx,cam in [('detalle',detalle),('oblicua',oblicua)]:
        s.camera=cam
        s.render.filepath=str(root/'Capturas'/('Plaza821_'+idx+'.png'))
        bpy.ops.render.render(write_still=True)
