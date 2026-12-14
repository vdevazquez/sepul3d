"""Plaza de España de Sepúlveda. Partes 0758 y 0759. Soportal según datos DGC y foto del alzado alto de 2009.
Escala en m. X de izq. a der. del alzado, Y hacia el interior. Sin texturas externas."""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=aqui
from taller import *
s,c,l=setup('Plaza de España 19 · dos pisos de entramado y soportal')
s.render.resolution_x=1350;s.render.resolution_y=1180
M=Model('Sur19_ensayo',(75.86,-45.204,81.64),'DGC 40227, Partes 0758 y 0759. Vuelo LiDAR 13/09/2025. Interpretación de Sepulveda - 037 (31411256005), Luis Rogelio HM, 30/08/2009. Commons CC BY-SA 4.0. Ver Fotografias.csv y LEEME.md. Estudio sujeto a medición.')
p=list(map(Vector,parts[758][1][0]))
A=Vector(parts[759][1][0][2]);W=(p[1]-A).length;t=(p[1]-A).normalized();n=Vector((-t.y,t.x))
q=[Vector(((v-A).dot(t),(v-A).dot(n))) for v in p]
def marco(v):
    x,y,z=v
    return Vector((*(A+x*t+y*n),81.64+z))
M.map=marco
suelo=read(aqui.parent/'Nube'/'suelo2025.json')
def piso(x,y):
    X,Y=marco((x,y,0)).xy
    i,j=(152.5-Y)*2,(152.5+X)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    # Interpolación sobre los mismos triángulos del laboratorio (diagonal SO–NE no utilizada).
    if u>v:return (1-u)*suelo[a][b]+(u-v)*suelo[a+1][b]+v*suelo[a+1][b+1]-81.64
    return (1-v)*suelo[a][b]+(v-u)*suelo[a][b+1]+u*suelo[a+1][b+1]-81.64
r=M.r
def varias(c,a=.92,b=1.09):return scale(c,r.uniform(a,b))
crudo=col('c7ad94');cal=col('d2b292');mortero=col('ad9986');piedra=col('d2b494')
zocalo=col('c5a587');dintel=col('d2b798');filete=col('e6ceb1');sombra=col('a78b77')
teja=col('975f45');pizarra=col('5e6062');metal=col('343439');hierro=col('201e1c')
puerta=col('4b342b');pino=col('805e42');vidrio=col('7891a4')
# Planos de ambos faldones. Origen horizontal en el extremo de la parte oriental 0759.
def F(x,y):return .005922*x+.357052*y+88.15298-81.64
def B(x,y):return -.101416*x-.341056*y+88.80458-81.64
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
# 0758 se completa. 0759 permanece en Casco_2025, solo recibe la parte volada hacia la calle.
for fn in [F,B]:
    Q=dividir(q,fn)
    bloque(Q,lambda x,y:-12.23,lambda x,y:fn(x,y)-.12,crudo)
    bloque(Q,lambda x,y:fn(x,y)-.145,fn,teja,'Teja')
vuelo=[Vector(v) for v in [(0,0),(0,-3.18),(W,-3.18),(W,.001),(4.251,.013)]]
for fn in [F,B]:
    Q=dividir(vuelo,fn)
    if len(Q)<3:continue
    bloque(Q,lambda x,y:fn(x,y)-.155,fn,teja,'Teja')
    Q=corte(Q,lambda x,y:2.461+y)
    bloque(Q,lambda x,y:4.991,lambda x,y:fn(x,y)-.146,crudo)
for i in range(41):
    x=W*(i+.5)/41
    limite=min((B(x,0)-F(x,0))/(.357052+.341056),0.)
    M.cyl((x,-3.18,F(x,-3.18)-.015),(x,limite,F(x,limite)-.015),.051,varias(teja,.72,1.21),'Teja',6)
# PB. El vuelo superior sitúa el intradós por encima del espacio de paso.
# Se omitieron rótulos, identificadores y mobiliario temporal de las dos fechas.
metal=col('342c2b');madera=col('4a3229');viga=col('3b2a25');cal=col('e8dfd1');sombra=col('c5b4a1')
puerta=col('66432e');gris=col('86817b');vidrio=col('777e81')
M.box(.002,W-.003,-.146,-.004,-5.51,-.246,sombra)
for a,b,h,H in [(.198,1.218,-4.393,-.667),(1.541,4.35,-4.273,-.665),(4.836,6.253,-4.188,-.725),(6.51,7.19,-2.613,-1.496)]:
    M.box(a,b,-.217,-.125,h,H,col('352b23'),'Madera')
    M.box(a-.066,a,-.248,-.146,h,H+.087,piedra)
    M.box(b,b+.066,-.248,-.146,h,H+.087,piedra)
    M.box(a,b,-.248,-.146,H,H+.106,piedra)
    if a<1.3:
        for i in range(7):
            x0=a+(b-a)*i/7
            M.box(x0+.023,x0+.073,-.236,-.188,h,H,col('392823'),'Madera')
        for i in range(4):M.box(a,b,-.247,-.197,-1.07-.492*i,-1.018-.492*i,metal,'Metal')
    if a>4.5:
        for i in range(2):
            u=a+(b-a)*i/2+.033;v=a+(b-a)*(i+1)/2-.033
            M.box(u,v,-.243,-.183,h+.062,H-.039,puerta,'Madera')
            M.box(u+.066,v-.066,-.267,-.233,H-1.10,H-.124,col('49413d'),'Cristal')
            if h<-3.5:M.box(u+.063,v-.061,-.269,-.213,h+.197,H-1.15,varias(puerta),'Madera')
    if 1.3<a<4.2:
        # Cierre metálico de tijera. Contorno y dibujo, sin nombre de establecimiento.
        for i in range(11):
            x0=a+(b-a)*i/10
            M.box(x0-.017,x0+.017,-.289,-.232,h,H,gris,'Metal')
        for i in range(10):
            x0=a+(b-a)*i/10;x1=a+(b-a)*(i+1)/10
            for j in range(4):
                z0=-3.288+j*.60;z1=z0+.602
                M.cyl((x0,-.268,z0),(x1,-.268,z1),.0128,gris,'Metal',5)
                M.cyl((x0,-.267,z1),(x1,-.267,z0),.0128,gris,'Metal',5)
        for h0 in [-1.832,-.938]:M.box(a,b,-.318,-.248,h0,h0+.059,gris,'Metal')
M.box(.014,W-.014,-2.083,.011,-.229,-.023,madera,'Madera')
M.box(.019,W-.02,-2.262,-1.934,-.397,-.157,viga,'Madera')
M.box(.002,W-.002,-3.13,-2.031,-.155,.017,madera,'Madera')
for i in range(20):
    x=.12+(W-.24)*i/19
    M.box(x-.057,x+.057,-3.109,-.081,-.252,-.117,varias(viga),'Madera')
# Tres apoyos. Las medidas de las basas y los fustes son aproximaciones.
muebles=[]
for x,y in [(.192,-2.101),(3.909,-2.097),(7.473,-2.111)]:
    h=piso(x,y);u=-.403
    k=col('b3a793')
    M.box(x-.197,x+.197,y-.202,y+.202,h-.211,h+.099,varias(k))
    M.box(x-.166,x+.166,y-.166,y+.166,h+.099,h+.197,varias(k))
    for z,Z,ra,rb in [(h+.167,h+.225,.184,.174),(h+.225,h+.298,.138,.148),(h+.298,u-.274,.135,.109),(u-.274,u-.213,.133,.122),(u-.213,u-.123,.123,.192)]:
        M.cyl((x,y,z),(x,y,Z),ra,varias(k),'Piedra',12,rb)
    M.box(x-.197,x+.197,y-.197,y+.197,u-.135,u-.071,varias(k))
    M.box(x-.229,x+.229,y-.207,y+.207,u-.071,u+.025,varias(k))
    muebles.append({'puntos':[[round(v,3)for v in marco((x+sx*.202,y+sy*.202,0))[:2]]for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]],'alto':round(u-h,3)})
# El fondo de la galería conserva la huella inicial. Sus cercos, reja y vidrios ya visibles
# detienen la cámara mediante diez contornos medidos en el GLB. Se mantienen primero las tres basas.
muebles+=json.loads((aqui.parent/'Geometria/Portales/Soportales/Cierre19.json').read_text(encoding='utf-8'))
assert len(muebles)==13
(aqui/'mobiliario_sur19.json').write_text(json.dumps(muebles,indent=2),encoding='utf-8')
# Despiece leído de la silueta de madera oscura. Juntas y ejes de la imagen de 2009.
def cerco(x,w,h,H,y,i):
    a=x-w*.5;b=x+w*.5
    M.box(a,b,y+.132,y+.208,h,H,col('332722'),'Madera')
    M.box(a+.056,b-.056,y+.112,y+.162,h+.041,H-.058,madera,'Madera')
    M.box(x-.036,x+.036,y+.096,y+.147,h+.012,H-.012,varias(viga),'Madera')
    for u,v in [(a+.093,x-.061),(x+.061,b-.093)]:
        if i:
            M.box(u,v,y+.089,y+.119,h+.076,H-.092,varias(col('738087')),'Cristal')
        else:
            for z0,z1 in [(h+.499,H-.759),(H-.72,H-.071)]:
                M.box(u,v,y+.088,y+.121,z0,z1,varias(col('6f7d83')),'Cristal')
            M.box(u,v,y+.088,y+.148,h+.047,h+.411,varias(puerta),'Madera')
    for sgn in [-1,1]:
        X=x+sgn*(w+.136)*.5
        M.box(X-.079,X+.079,y-.064,y+.15,h-.051,H+.099,varias(viga),'Madera')
    M.box(a-.212,b+.212,y-.071,y+.185,H,H+.143,varias(madera),'Madera')
    M.box(a-.176,b+.176,y-.065,y+.156,h-.105,h,varias(viga),'Madera')
for i,(y,z0,z1,ejes) in enumerate([(-2.082,-.034,2.573,[(2.297,1.15,.016,2.011),(5.317,1.199,.016,2.033)]),(-2.466,2.573,5.013,[(2.188,1.049,3.419,4.862),(5.318,1.085,3.42,4.868)])]):
    previo=0
    for x,w,h,H in ejes:
        a=x-w*.5;b=x+w*.5
        M.box(previo,a,y,.012,z0,z1,varias(cal,.972,1.018))
        M.box(a,b,y,.012,z0,h,cal)
        M.box(a,b,y,.012,H,z1,cal)
        M.box(a,b,y+.21,.012,h,H,sombra)
        cerco(x,w,h,H,y,i)
        previo=b
    M.box(previo,W,y,.012,z0,z1,cal)
    tallos=[.042,.668,1.215,1.644,2.041,2.506,2.951,3.427,3.908,4.365,4.684,5.188,5.605,6.004,6.478,6.996,7.405,W-.022] if i==0 else [.052,.558,1.064,1.532,1.996,2.41,2.793,3.241,3.682,4.034,4.592,4.983,5.463,5.963,6.492,7.02,W-.033]
    for k,x in enumerate(tallos):
        w=.064 if k%4==0 else r.uniform(.027,.051)
        def poste(h,H):
            if H-h<.11:return
            d=r.uniform(-.041,.041)
            M.plate([(x-w,h),(x+w,h),(x+w+d,H),(x-w+d,H)],y-.049,y+.021,varias(viga),'Madera')
        corte0=next(((h,H) for u,an,h,H in ejes if abs(x-u)<an*.5+.039),None)
        if corte0 is None:poste(z0,z1)
        else:
            h,H=corte0;poste(z0,h-.049);poste(H+.063,z1)
    for a,b in ([(0,1.567),(2.785,4.742),(5.894,W)] if i else [(.024,1.508)]):
        h=z0+(.796 if i else 1.21)
        M.box(a,b,y-.038,y+.026,h,h+.079,madera,'Madera')
    M.box(.012,W-.022,y-.073,y+.039,z1-.094,z1+.031,viga,'Madera')
for i in range(16):
    x=.169+i*(W-.328)/15
    M.box(x-.064,x+.064,-2.546,-2.065,2.376,2.586,varias(viga),'Madera')
    M.box(x-.057,x+.057,-3.101,-2.375,4.927,5.049,varias(viga),'Madera')
# Balcón de forja corrido. Se evita rotulación comercial y banderolas temporales.
for z in [.075,.292,1.023]:M.box(.073,W-.064,-3.137,-3.094,z-.016,z+.016,metal,'Metal')
for i in range(55):
    x=.089+(W-.172)*i/54
    M.cyl((x,-3.108,.045),(x,-3.108,1.027),.0118,hierro,'Metal',5)
    if i<54:
        M.pipe([(x,-3.108,1.007),(x+.113,-3.108,.956),(x+.105,-3.108,.914),(x+.042,-3.108,.924),(x+.046,-3.108,.968)],.0072,metal,'Metal',5)
    if i%2==0 and i<54:
        for d0 in (-1,1):
            u=x+.137
            M.pipe([(u,-3.109,.284),(u+d0*.113,-3.109,.23),(u+d0*.093,-3.109,.144),(u+d0*.032,-3.109,.158),(u+d0*.038,-3.109,.212)],.0071,metal,'Metal',5)
for x in [.093,W-.078]:
    for z in [.061,.273,1.018]:M.box(x-.02,x+.02,-3.119,-2.071,z-.015,z+.015,metal,'Metal')
    for k in range(8):
        y=-3.059+.126*k
        M.cyl((x,y,.031),(x,y,1.013),.013,metal,'Metal',5)
# Dos plantas en el vuelo de balcón y luminaria del extremo este.
for x in [1.761,6.112]:
    M.cyl((x,-2.913,.016),(x,-2.913,.207),.109,col('9f664c'),'Piedra',9,.141)
    for j in range(27):
        ang=tau*j/27
        M.cyl((x,-2.913,.192),(x+.153*cos(ang),-2.913+.153*sin(ang),r.uniform(.282,.836)),.034,varias(col('485339'),.61,1.28),'Hoja',6,.017)
x=.021
M.pipe([(x,-2.106,1.952),(x,-2.613,2.285),(x,-2.654,2.407)],.021,metal,'Metal',7)
def luz(w,z):return [(x+u*w,-2.664+v*w,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
M.prism(luz(.107,2.383),luz(.194,2.761),col('e4d8c6'),'Cristal')
M.prism(luz(.209,2.751),luz(.043,2.9),metal,'Metal')
for a,b in zip(luz(.107,2.383),luz(.194,2.761)):M.cyl(a,b,.015,metal,'Metal',6)
M.cyl((.034,-3.196,F(.034,-3.196)-.067),(W,-3.196,F(W,-3.196)-.067),.058,pizarra,'Metal',9)
for i in range(3):M.pipe([(.114,-2.161,2.335+i*.037),(3.625,-2.177,2.349+i*.039),(W-.099,-2.173,2.264+i*.04)],.015,metal,'Metal',5)
floor2025(s,l,(76,-45),24)
def camara(local,objetivo,lente,nombre):
    x,y=local
    cam=camera(s,l,marco((x,y,piso(x,y)+1.65)),marco(objetivo),lente)
    cam.name=nombre+' · 1,65 m'
    return cam
oblicua=camara((-5.455,-11.762),(3.899,-2.04,1.316),37.9,'Entrada desde el Trigo')
detalle=camara((4.203,-6.695),(3.811,-.91,-1.394),24.8,'Carpintería y forja')
principal=camara((3.194,-14.934),(3.917,-2.14,1.266),34.195,'Lectura de alzado')
# Cielo de estudio. Luz del alzado orientado al nordeste.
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
    'sustituye_visual':[758], 'sobre_parte':[759], 'mobiliario':'mobiliario_sur19.json', 'requiere':'Casco_2025.glb','colision':'Huella 0758 y 0759 más mobiliario_sur19.json. Soportal exterior. Sin acceso interior.',
    'ancho_frente_m':round(W,3),'vuelo_balcon_m':3.13,'cota_local_balcon':81.64,
    'limites':'Interpretación de 2009 y control institucional separado. Medir vuelo, pilares y fondo de soportal. Testero y trasera sin desarrollar. Sin rótulos comerciales.'})
if os.getenv('RENDER') and not os.getenv('UNICA'):
    for idx,cam in [('detalle',detalle),('oblicua',oblicua)]:
        s.camera=cam
        s.render.filepath=str(root/'Capturas'/('Sur19_'+idx+'.png'))
        bpy.ops.render.render(write_still=True)
