"""Frente claro de Plaza de España. Interpretación de ensayo entre dos tomas históricas."""
from pathlib import Path
import sys,csv
sys.path.insert(0,str(Path(__file__).parent))
from taller import *
s,c,l=setup('Plaza de España · estudio del frente norte')
G=read(root/'control_norte.json')
obs=read(root/'Techos/singulares.json')['Norte']
F={}
with (root/'Norte.csv').open(encoding='utf-8-sig') as f:
    for row in csv.DictReader(f,delimiter=';'):
        F[row['id']]=[float(row[k]) for k in ['d0_m_est','d1_m_est','z0_m_est','z1_m_est']]
P=list(map(Vector,G['XY_tramos_local']))
base=G['rasante_referencia_m'];W=G['ancho_m']
V=[b-a for a,b in zip(P,P[1:])];marks=[0]
for v in V:marks.append(marks[-1]+v.length)
M=Model('Norte_ensayo',(*P[0],base),'0817 y 0819 · norte.jpg de 2012, contraste de 2016, cubierta LiDAR 2025. Ensayo provisional.')
r=M.r
def local(pt):
    x,y,z=pt
    i=0 if x<=marks[1] else (1 if x<=marks[2] else 2)
    D=V[i].normalized();N=Vector((D.y,-D.x))
    return Vector((*(P[i]+D*(x-marks[i])+N*y),base+z))
M.map=local
lime=col('d9cfb8');light=col('e8dfcd');stone=col('cdb390');brown=col('967052')
wood=col('564132');dark=col('463a30');glass=col('48575f');iron=col('302e30')
M.envelope(read(root/'Techos/envolventes.json')['817_819'],73.55,lime,col('946346'))
# Franja baja, zócalo y recercados de huecos. No se repiten en caras que no se ven en las fotos.
for j,(lo,hi) in enumerate(zip(marks,marks[1:])):
    M.box(lo,hi,-.022,.025,-.72,3.98,stone)
    M.box(lo,hi,.022,.048,-.72,.24,brown)
    M.box(lo,hi,.023,.052,.23,.29,lime)
    for h in [3.84,7.246,10.74,13.43]:
        M.box(lo,hi,0,.071,h,h+.078,light)
    M.box(lo,hi,-.026,.108,13.486,13.62,stone)
    M.box(lo,hi,-.094,.324,13.62,13.695,brown,'Madera')
for i in range(10):
    for x in [.12,W-.296]:
        M.box(x,x+r.uniform(.178,.232),-.003,.074,3.92+.942*i,4.846+.942*i,scale(stone,r.uniform(.9,1.1)))
for i in range(19):
    x=.083+(W-.166)*i/18
    M.box(x-.052,x+.052,.033,.324,13.464,13.65,brown,'Madera')
for i in range(54):
    x=(i+.5)*W/54
    M.cyl((x,-.694,14.01),(x,.328,13.668),.078,col('955d48',r.uniform(.82,1.21)),'Teja',7)
M.cyl((-.026,.346,13.643),(W+.021,.346,13.643),.059,col('735e4d'))
for k,(x,X,h,H) in F.items():
    center=(x+X)/2
    if k.startswith('PB'):
        # Umbral temporal de ensayo. Su borde inferior se cubre con la rasante 2025.
        hh=-.46
        M.box(x,X,.028,.049,hh,H,dark,'Madera')
        for d in [x-.13,X]:
            M.box(d,d+.13,.023,.085,hh,H,scale(stone,.91))
            M.box(d-.018,d+.144,.079,.102,H-.061,H+.067,light)
        mid=k=='PB_centro'
        # Dintel ligeramente curvo de la entrada central. Profundidad aproximada.
        for j in range(10):
            a=x-.118+(X-x+.236)*j/10;b=x-.118+(X-x+.236)*(j+1)/10
            dz=.183*sin(pi*(j+.5)/10) if mid else 0
            M.box(a,b,.026,.097,H+dz,H+.164+dz,scale(stone,r.uniform(.94,1.078)))
            if dz>0:M.box(a,b,.023,.049,H-.031,H+dz,dark,'Madera')
        if mid:
            for a,b in [(x,center),(center,X)]:
                M.box(a+.012,b-.012,.048,.062,hh,H-.022,wood,'Madera')
                for i in range(4):
                    for j in range(6):
                        d=a+.073+i*(b-a-.145)/4
                        z=.23+j*(H-.31)/6
                        M.box(d,d+(b-a-.17)/4,.061,.079,z,z+(H-.62)/6,dark,'Madera')
            M.cyl((center+.082,.068,1.09),(center+.082,.108,1.09),.041,brown)
        else:
            M.box(x+.075,X-.075,.047,.061,.45,H-.071,col('2b3130'),'Cristal')
            M.box(x,X,.049,.081,hh,.492,wood,'Madera')
            for d in [x+.04,center,X-.04]:M.box(d-.026,d+.026,.06,.097,.491,H,wood,'Madera')
            M.box(x-.062,X+.062,.043,.125,H+.21,H+.508,brown,'Madera')
        continue
    for side in [x-.133,X]:
        M.box(side,side+.133,0,.132,h-.081,H+.15,stone)
        M.box(side,side+.023,.132,.155,h,H+.146,light)
        M.box(side-.049,side+.163,.033,.185,H-.09,H+.017,light)
    M.box(x,X,-.001,.127,H,H+.154,stone)
    M.box(x-.152,X+.152,-.005,.191,H+.126,H+.196,light)
    M.box(x,X,.003,.022,h,H,scale(glass,r.uniform(.85,1.05)),'Cristal')
    for j in range(5):
        d=x+(X-x)*j/4
        w=.022 if j in [0,2,4] else .009
        M.box(d-w,d+w,.021,.051,h,H,light,'Madera')
    for j in range(5):
        z=h+(H-h)*j/4
        M.box(x,X,.023,.046,z-.011,z+.011,light,'Madera')
    M.box(x,X,.022,.063,h,h+.187,lime,'Madera')
# Losas y rejería. Balcón corrido del primer piso y dos series de piezas individuales.
def railing(a,b,h,depth):
    M.box(a-.072,b+.072,-.018,depth+.065,h-.175,h-.065,stone)
    M.box(a-.039,b+.039,.003,depth+.044,h-.082,h,light)
    for d in [a+.157,b-.157]:
        M.box(d-.108,d+.108,.015,depth-.018,h-.213,h-.161,light)
        M.box(d-.078,d+.078,.03,depth-.094,h-.273,h-.202,stone)
        M.box(d-.059,d+.059,.008,depth*.62,h-.368,h-.233,brown)
    def ironwork(x,y,X,Y,count):
        for j in range(count+1):
            u=x+(X-x)*j/count;v=y+(Y-y)*j/count
            M.cyl((u,v,h),(u,v,h+.971),.011 if j%6 else .019,iron,'Metal',5)
        for z,radius in [(h+.081,.014),(h+.168,.012),(h+.838,.011),(h+.968,.024)]:
            M.cyl((x,y,z),(X,Y,z),radius,iron,'Metal',6)
        for j in range(1,count-1,2):
            u=x+(X-x)*j/count;v=y+(Y-y)*j/count
            X0=x+(X-x)*(j+1)/count;Y0=y+(Y-y)*(j+1)/count
            for z0,z1 in [(h+.167,h+.522),(h+.518,h+.851)]:
                M.cyl((u,v,z0),(X0,Y0,z1),.008,iron,'Metal',4)
    ironwork(a,depth,b,depth,round((b-a)/.119))
    for x in [a,b]:ironwork(x,.066,x,depth,5)
railing(.775,W-.783,4.03,.674)
for key in list(F)[6:]:
    x,X,z,Z=F[key]
    railing(x-.237,X+.237,z-.022,.536)
# Toldo delantero, dos líneas de fachada, bajante, farol a la derecha.
x,X,z,Z=F['PB_derecha']
M.prism([(x-.04,.104,Z+.135),(X+.035,.104,Z+.135),(X+.035,1.35,Z-.461),(x-.04,1.35,Z-.461)],
        [(x-.04,.104,Z+.164),(X+.035,.104,Z+.164),(X+.035,1.35,Z-.433),(x-.04,1.35,Z-.433)],
        col('e3dbc4'),'Lona')
M.box(x-.04,X+.035,1.32,1.362,Z-.643,Z-.436,light,'Lona')
for d in [x,X]:M.cyl((d,.136,Z-.833),(d,1.342,Z-.451),.018,iron)
for dh in [.0,.054]:
    M.pipe([(-.032,.128,3.638+dh),(2.86,.163,3.431+dh),(6.34,.169,3.647+dh),(9.61,.189,3.62+dh),(W+.1,.138,3.964+dh)],.018,iron)
M.pipe([(W-.137,.153,-.36),(W-.137,.15,13.39),(W-.127,.341,13.64)],.051,col('6a645c'))
x=W-.612
M.box(x-.091,x+.092,.032,.18,4.582,4.937,iron,'Metal')
M.cyl((x,.128,4.837),(x,.81,4.949),.043,iron)
M.cyl((x,.789,4.901),(x,.789,5.014),.113,iron,'Metal',4,.158)
M.cyl((x,.789,5.009),(x,.789,5.546),.14,col('d5c9b0'),'Cristal',4,.209)
for j in range(4):
    a=tau*j/4
    M.cyl((x+.139*cos(a),.789+.139*sin(a),5.008),(x+.211*cos(a),.789+.211*sin(a),5.548),.014,iron,'Metal',5)
M.cyl((x,.789,5.53),(x,.789,5.648),.242,iron,'Metal',4,.046)
M.sphere((x,.789,5.67),.038,iron,'Metal')
# Segundo farol confirmado a la izquierda en la vista exterior de 2015.
# Su posición aparente se compara con el encuadre castillo.jpg en 2025.
applique=read(root/'control_aplique.json')['propuesta']
x=applique['abscisa_m'];d=applique['vuelo_m'];h=applique['z_local_m']-base
M.box(x-.082,x+.081,.029,.158,h-.749,h-.468,iron,'Metal')
M.pipe([(x,.14,h-.51),(x,d-.159,h-.461),(x,d,h-.362)],.031,iron,res=7)
M.pipe([(x,.14,h-.724),(x,.647,h-.481)],.022,iron,res=6)
M.cyl((x,d,h-.395),(x,d,h-.222),.063,iron,res=6,r2=.125)
def ring(w,z):return [(x+u*w,d+v*w,h+z)for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
M.prism(ring(.116,-.224),ring(.169,.225),col('d7cdb5'),'Cristal')
M.prism(ring(.206,.226),ring(.194,.273),iron,'Metal')
M.prism(ring(.191,.269),ring(.041,.403),iron,'Metal')
M.cyl((x,d,h+.403),(x,d,h+.469),.033,iron,res=6,r2=.009)
for a,b in zip(ring(.116,-.224),ring(.17,.225)):M.cyl(a,b,.015,iron,res=5)
floor2025(s,l,(58,-9),25)
cam=camera(s,l,local((2,21.5,1.656)),local((5.75,0,6.383)),43.5)
s.render.resolution_x=1024;s.render.resolution_y=1180
write(s,M,{'origen':'EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'estado':'Sustituye 0817 y 0819 únicamente en ensayo. Fachada superficial. Tres filas de tres balconeras y tres huecos en planta baja. Pie de fachada, remates, materiales y cerrajería aproximados. Sin interiores, identificadores comerciales ni medición actual.',
    'derivacion':'Interpretación de norte.jpg, Rowanwindwhistler, 2012, CC BY-SA 3.0. Contraste de 2016. Consulta las condiciones en Docs/Fuentes.md.',
    'sustituye_visual':[817,819],'sobre_parte':[],'aplique_izquierdo':'control_aplique.json','fachada':G,'cubierta':obs})
