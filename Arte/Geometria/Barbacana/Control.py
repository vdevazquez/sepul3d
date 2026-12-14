"""Modelos provisionales de los dos frentes de Barbacana para Blender 4.3.2."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from taller import *
from Barbacana.lectura import entries,reports,descriptions
s,c,l=setup('Barbacana · alzados de ensayo')
s.render.resolution_x=1440;s.render.resolution_y=900
M=Model('Barbacana_ensayo',(34.6,22.53,76.1),
    'DGC INSPIRE Edificios y Direcciones 40227 · hecho visible en abril de 2015, sin imagen incluida. Alzados de ensayo y cubiertas según LiDAR de 2025. Sin validación en calle.')
r=M.r
def vary(color,f=.08):return scale(color,r.uniform(1-f,1+f))
iron=col('333237');glass=col('51636c');shadow=col('302e2e');galv=col('777979')
metal=col('363637');dark=col('463732');gold=col('9d784b');cal=col('dec894')
base=col('b3a28d');tile=col('965a42')
neutral=col('c3b9ab')
tints={1:'bea78b',2:'d8c294',3:'cfc3b1',4:'e0d9c6',5:'d8bb7e',6:'ded8c4',8:'e1c385',9:'dfd1af',10:'dfd5ba',12:'dcca9f'}
wood={1:'49352e',2:'5a3b2b',3:'513a2d',4:'755138',5:'485253',6:'49382d',8:'7b4c28',9:'484846',10:'533828',12:'553624'}
blinds={1:'84817d',2:'827f76',3:'9b806e',4:'76907b',6:'a39681',8:'879079',10:'905f3c',12:'937b55'}
facades=read(root/'Techos/Barbacana.json')
terrain=read(root.parent/'Nube'/'suelo2025.json')
B=M.box
def at(x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    g=terrain
    return (1-u-v)*g[a][b]+u*g[a+1][b]+v*g[a][b+1] if u+v<=1 else (u+v-1)*g[a+1][b+1]+(1-u)*g[a][b+1]+(1-v)*g[a+1][b]
def front(v):
    x,d,z=v
    return Vector((*(a+x*T+d*N),datum+z))
def ground_at(x):
    return at(*front((x,.235,0)).xy)-datum
def slab(x0,x1,z,d,project=True):
    # Forja simplificada. Los paños de barandilla se interrumpen en los testeros.
    if project:
        B(x0-.053,x1+.053,.015,d+.045,z-.134,z-.045,vary(stone))
        B(x0-.021,x1+.021,.015,d+.024,z-.046,z,stone)
        B(x0+.028,x1-.028,.019,d-.031,z-.176,z-.135,scale(stone,.89))
    for hh in [.06,.868]:
        B(x0-.015,x1+.015,d-.018,d+.019,z+hh-.021,z+hh+.02,iron,'Metal')
        if project:
            for xx in [x0,x1]:B(xx-.016,xx+.016,.05,d+.013,z+hh-.020,z+hh+.019,iron,'Metal')
    if project:B(x0,x1,d-.008,d+.009,z+.184,z+.202,iron,'Metal')
    count=max(5,round((x1-x0)/.145))
    for j in range(count+1):
        x=x0+(x1-x0)*j/count
        w=.013 if j not in [0,count] else .022
        B(x-w,x+w,d-.012,d+.012,z,z+.872,iron,'Metal')
        if j%3==0 and project:B(x-.021,x+.021,d-.022,d+.022,z+.28,z+.39,iron,'Metal')
    if project:
        for xx in [x0,x1]:
            for j in range(1,4):
                t=.05+(d-.045)*j/4
                B(xx-.013,xx+.013,t-.013,t+.013,z,z+.873,iron,'Metal')
def lamp(x,z):
    # Farol de soporte lateral. La luminaria queda unida al alzado.
    B(x-.086,x+.086,.034,.175,z-.22,z+.163,iron,'Metal')
    M.pipe([(x,.14,z-.124),(x,.39,z-.11),(x,.54,z+.04),(x,.72,z+.03)],.026,iron,res=5)
    M.cyl((x,.72,z+.01),(x,.72,z+.21),.056,iron,res=6,r2=.093)
    def ring(d,h):return [(x+u*d,.72+v*d,z+h) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    M.prism(ring(.109,.192),ring(.169,.619),col('d7cdb5'),'Cristal')
    M.prism(ring(.141,.141),ring(.123,.193),iron,'Metal')
    M.prism(ring(.203,.616),ring(.19,.664),iron,'Metal')
    M.prism(ring(.19,.663),ring(.041,.812),iron,'Metal')
    for p,q in zip(ring(.108,.182),ring(.17,.621)):M.cyl(p,q,.017,iron,res=4)
    M.cyl((x,.72,z+.807),(x,.72,z+.893),.033,iron,res=5,r2=.008)
def finish_box(x,X,z,Z,tone,border):
    B(x,X,.027,.063,z,Z,shadow,'Madera')
    if border:
        for side in [x-.147,X]:
            B(side,side+.147,.015,.098,z-.047,Z+.167,vary(tone))
        B(x-.004,X+.004,.014,.101,Z,Z+.165,vary(tone))
        B(x-.153,X+.153,.011,.133,z-.074,z+.015,scale(tone,1.04))
def insert(kind,center,width,z,Z):
    x=center-width/2;X=center+width/2
    door=kind in ['puerta','portal','escaparate']
    if door:z=min(z,ground_at(center)-.075)
    assert x>0 and X<W and Z<max(top)+.03,(num,kind,center,z,Z,max(top))
    finish_box(x,X,z,Z,stone,num!=5 and num!=1)
    if kind=='portaloculto':return
    if kind in ['puerta','portal']:
        B(x+.04,X-.04,.061,.079,z,Z-.036,woodtone,'Madera')
        count=6 if width>1.3 else 4
        for j in range(count):
            u=x+.073+(width-.146)*j/count
            B(u,u+(width-.146)/count-.019,.078,.092,z+.067,Z-.074,vary(woodtone,.165),'Madera')
        for u in [x+.04,center-.032,X-.10]:
            B(u,u+.06,.089,.111,z,Z-.047,scale(woodtone,.72),'Madera')
        for hh in [z+.18,z+(Z-z)*.54,Z-.19]:B(x+.064,X-.064,.09,.121,hh,hh+.056,scale(woodtone,.87),'Madera')
        B(center+.081,center+.116,.098,.165,1.01,1.15,gold,'Metal')
        if kind=='portal' and num==10:
            for j in range(12):
                u=x+width*j/12
                B(u,u+width/12,.084,.144,Z+sin(pi*(j+.5)/12)*.17-.141,Z+.27,vary(stone))
        return
    if kind=='mirador':
        # Saliente acristalado del remate de poniente.
        B(x-.037,X+.037,.016,.602,z-.683,z+.070,wall)
        B(x-.047,X+.047,.02,.619,z-.689,z-.607,scale(woodtone,.77),'Madera')
        B(x,X,.022,.56,z+.071,Z,glass,'Cristal')
        for u in [x,x+.29*width,x+.69*width,X]:
            B(u-.025,u+.025,.549,.61,z+.066,Z,woodtone,'Madera')
        for h in [z+.067,Z-.031]:B(x-.04,X+.04,.03,.615,h,h+.041,woodtone,'Madera')
        return
    B(x+.036,X-.036,.061,.076,z+.06,Z-.059,vary(glass,.1),'Cristal')
    for u in [x+.012,center-.024,X-.06]:
        B(u,u+.048,.074,.096,z+.019,Z-.029,woodtone,'Madera')
    for h in [z+.041,(z+Z)*.5,Z-.083]:
        B(x+.024,X-.024,.074,.096,h,h+.042,woodtone,'Madera')
    if kind=='escaparate':B(x,X,.067,.111,z,z+.74,woodtone,'Madera')
    if kind=='reja':
        for j in range(1,9):
            u=x+(X-x)*j/9
            B(u-.013,u+.013,.105,.133,z,Z,iron,'Metal')
        for h in [(z+Z)*.5,z+.152,Z-.15]:B(x,X,.103,.134,h-.013,h+.011,iron,'Metal')
    if kind in ['balcon','balcondoble','frances','ventana','persiana'] and num in blinds:
        # Cada fachada conserva la familia de contraventana observada.
        cut={1:.05,2:.28,3:.08,4:.05,6:.16,8:.12,10:.56,12:.58}[num]
        if num!=1 or kind=='persiana':
            lo=z+cut*(Z-z)
            if num==8 and kind=='ventana' and z>6:lo=z+.65*(Z-z)
            color=col(blinds[num])
            B(x+.029,X-.029,.086,.102,lo,Z-.021,vary(color,.085),'Madera')
            for j in range(1,6):
                h=lo+(Z-lo)*j/6
                B(x+.028,X-.028,.103,.111,h,h+.014,scale(color,.78),'Madera')
    if kind in ['frances','balconbajo']:slab(x-.035,X+.035,z,.17,False)
    if kind=='balcon':slab(x-.177,X+.177,z,.516)
def reveals():
    # Cal, juntas, esquinas y zócalos observados por tramo. Los tipos de fábrica y
    # la modulación de los sillares requieren contraste más cercano.
    M.plate([(0,-1.34),(W,-1.34),(W,top[1]-.08),(0,top[0]-.08)],-.013,.027,wall)
    if num not in [1,12]:
        B(0,W,-.012,.041,-1.13,.53 if num!=5 else .96,scale(wall,.71 if num==5 else .83))
    for j in [0,1]:
        low=top[j];x=W*j
        if num in [4,6,9,10]:
            for k in range(math.ceil((low+.4)/.39)):
                off=.27+.17*(k%2);h=-.46+k*.39
                B(x if not j else x-off,x+off if not j else x,.018,.062,h,h+.386,vary(stone))
    bands={1:[2.99],2:[5.58,8.85],3:[2.78],4:[3.02,6.11],5:[2.42,4.87],6:[3.01,6.22],8:[3.21],9:[5.65],10:[3.52],12:[]}
    for h in bands[num]:
        B(.008,W-.008,.023,.073,h,h+(.11 if num!=10 else .17),scale(stone,.94))
    if num in [1,12]:
        upper=7.89 if num==1 else 2.865
        step=.34 if num==1 else .27
        n=math.ceil((upper+.65)/step)
        for k in range(n):
            u=0;z=-.65+step*k
            while W-u>.014:
                v=min(W,u+r.uniform(.48,.82) if num==1 else u+r.uniform(.24,.56))
                if v-u>.014:B(u,v-.012,.026,.043,z,z+step-.012,vary(wall if num==1 else base,.168))
                u=v
    for p,q,d,h,tag in [(0,.25,.16,.069,'Piedra'),(.245,.39,.255,.119,'Madera')]:
        M.plate([(0,top[0]-h),(W,top[1]-h),(W,top[1]-.034),(0,top[0]-.034)],p,q,stone if tag=='Piedra' else dark,tag)
    M.cyl((0,.385,top[0]-.072),(W,.385,top[1]-.072),.056,galv,res=7)
    if num in [2,3,5,10]:
        for j in range(1,round(W/.43)):
            u=.43*j;h=top[0]+(top[1]-top[0])*u/W
            B(u-.041,u+.041,.025,.338,h-.201,h-.1,stone if num in [2,10] else dark,'Madera')
def wire(z,dip=.073):
    M.pipe([(0,.155,z+.026),(W*.18,.151,z),(W*.54,.144,z-dip),(W*.78,.151,z-.019),(W,.155,z+.042)],.014,iron,res=5)
def services():
    for k in {1:[4.98],2:[5.31],3:[2.88],4:[2.947,3.01,6.12],5:[2.49],6:[3.023,3.106,6.18],8:[6.47],9:[5.71],10:[3.52],12:[3.01,5.87]}[num]:wire(k)
    down={1:W-.135,2:.112,3:W-.124,5:W-.167,6:.13,10:W-.12,12:W-.109}
    if num in down:
        u=down[num];h=top[0]+(top[1]-top[0])*u/W
        M.pipe([(u,.36,h-.06),(u,.36,h-.18),(u,.164,h-.371),(u,.164,-.41)],.053,galv,res=7)
        for j in [1.32,3.62,5.82]:B(u-.066,u+.066,.028,.221,j,j+.036,iron,'Metal')
    for x,z in {4:[(4.05,3.33),(6.02,2.77)],6:[(.61,3.26),(.93,3.14)],9:[(8.92,2.97)],12:[(4.79,3.41)]}.get(num,[]):
        B(x-.105,x+.105,.041,.203,z,z+.265,galv,'Metal')
    if num==5:
        u=7.07
        M.cyl((u,.10,2.85),(u,.17,2.85),.27,col('9d3935'),'Metal',24)
        M.cyl((u,.17,2.85),(u,.18,2.85),.215,col('354963'),'Metal',24)
        M.plate([(u-.17,3.002),(u-.13,3.042),(u+.17,2.704),(u+.13,2.664)],.179,.191,col('a63a33'),'Metal')
    if num==10:
        for a1,b1 in [(4.16,9.01),(10.29,15.137)]:slab(a1,b1,3.99,.581)
    if num==2:
        # La lona observada en 2015 se aproxima con los 42 retornos de 2025.
        info=read(root/'Techos/control_terraza.json')['lona']
        outline=[(x,d,q[2]-datum)for (x,d),q in zip(info['esquinas_uw'],info['esquinas_xyz'])]
        M.prism([(x,d,z-.020)for x,d,z in outline],outline,col('d8ceb6'),'Tejido')
        x,d,z=outline[3];X,_,Z=outline[2]
        M.plate([(x,z-.227),(X,Z-.227),(X,Z-.014),(x,z-.014)],d-.046,d,col('c5bca3'),'Tejido')
    if num in [2,4,8,10,12]:
        x,z={2:(W-.17,6.02),4:(3.79,4.71),8:(5.57,4.93),10:(8.93,4.48),12:(.199,4.62)}[num]
        lamp(x,z)
for num,rec in reports.items():
    i=rec['parte']
    a,b=Vector(rec['desde']),Vector(rec['hasta'])
    T=(b-a).normalized();N=Vector((T.y,-T.x));W=(a-b).length
    datum=rec['rasante_a_40cm_m'][1]
    wall=col(tints[num]);woodtone=col(wood[num])
    stone=col('c5b197' if num in [1,2,3,6,8] else 'cba972' if num in [4,10,12] else 'bba48c')
    top=[x-datum for x in rec['alero_Z_local']]
    if str(i) in facades:
        section=facades[str(i)]
        M.envelope(section,section['base'],neutral,vary(tile,.12))
    M.map=front
    reveals()
    for opening in entries[num]:insert(*opening)
    services()
# F0538-00-000 · vano de medio punto observado tras la esquina al norte del n.º 1.
a=Vector(parts[538][1][0][1]);b=Vector(parts[538][1][0][0]);W=(b-a).length
T=(b-a).normalized();N=Vector((T.y,-T.x));datum=77.617
point=1.02;R=.61;spring=1.54
shape=[(point-R,.78),(point+R,.78)]+[(point+R*cos(pi*j/16),spring+R*sin(pi*j/16)) for j in range(17)]
M.plate(shape,.019,.071,shadow,'Cristal')
for j in range(14):
    d0=pi*j/14+.003;d1=pi*(j+1)/14-.003
    q=[(point+t*cos(d),spring+t*sin(d)) for t,d in [(R,d0),(R+.21,d0),(R+.21,d1),(R,d1)]]
    M.plate(q,.003,.111,vary(base))
for j in range(-4,5):
    u=point+j*.134
    M.cyl((u,.088,.784),(u,.088,spring+sqrt(R**2-(u-point)**2)),.013,iron,res=4)
for u in [point-R-.195,point+R]:B(u,u+.197,0,.111,.733,spring,base)
# Portal y dos balcones en el paño que vuelve hacia el torreón. Lectura
# frontal regidor.jpg, control lateral de B1 y alero LiDAR independiente.
from paño import Paño
pa=parts[538][1][0]
f=Paño(M,[pa[3],pa[2]])
rw=col('bba488');rd=col('473730');st=col('c6ae8e')
f.bands(0,f.w,-.011,.034,77.93,86.29,rw)
for row in range(24):
    h=78.013+.344*row
    x=0
    while f.w-x>.016:
        X=min(f.w,x+r.uniform(.412,.739))
        B(x,X-.009,.027,.059,h,h+.334,vary(rw,.095))
        x=X
f.entry(1.043,2.214,78.39,80.771,st,rd,.155,solid=True)
for zz,top in [(81.126,83.17),(83.747,85.80)]:
    f.entry(1.088,2.109,zz,top,st,rd,.124)
    f.slab(.444,2.672,zz,.578,'losa',scale(rw,.82),1)
# La hilera superior se interpreta en la parte visible. Detrás del alero
# hay ecos a la cota del castillo que no se convierten en huecos.
f.bands(0,f.w,.024,.308,86.184,86.277,rd,'Madera')
M.cyl((.138,.303,86.262),(f.w,.283,86.356),.053,galv,res=7)
M.pipe([(f.w-.079,.277,86.32),(f.w-.079,.156,86.10),(f.w-.079,.156,78.38)],.046,galv,res=7)
# Verificación de una vista de calle. Las caras posteriores se dejan neutras.
floor2025(s,l,(32,24),40)
camera(s,l,(40.24,13.43,78.43),(30.61,29.13,79.70),22)
info={'origen':'UTM 30N ETRS89 trasladado. Metros Blender, glTF (x,z,−y).',
   'referencia':M.reference,'sustituye_visual':sorted(int(i) for i in facades),'sobre_parte':[810],
   'colision':'Huella DGC. La terraza se ensaya aparte en Terraza_ensayo.glb. Sin acceso interior ni paso público verificado.',
   'lona_0815':'Techos/control_terraza.json',
   'tramos':'Barbacana/Tramos.csv','huecos_en_ensayo':sum(map(len,entries.values()))+4,
   'retorno':'F0538-00-002. Interpretación de regidor.jpg de Jl FilpoC, 18/02/2025, CC BY-SA 4.0, ver fichas en Referencias. Encuentro de cubierta no observado por completo.',
   'limites':'DGC fachada, 13 y 14 abril de 2015, sin confirmación posterior. Se omiten inscripciones privadas y objetos sin posición segura. Tramos parcialmente visibles. Aberturas, vuelos, tejas, rejas, tendidos y tonos aproximados. Segunda vertiente y encuentros en fondo requieren revisión.'}
write(s,M,info)
