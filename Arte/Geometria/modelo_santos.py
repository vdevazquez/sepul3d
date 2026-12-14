"""Modelos provisionales del paso entre la puerta y la iglesia. Blender 4.3.2."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from taller import *
s,c,l=setup('Santos Justo y Pastor · dos frentes y aproximación a la puerta')
s.render.resolution_x=1440;s.render.resolution_y=900
M=Model('Santos_ensayo',(-4.,86.,78.5),
    'DGC 40227 · comprobación exterior 13/04/2015. ecce.jpg y azogue2025.jpg, Jl FilpoC, 18/02/2025 y galería municipal de murallas. '
    'LiDAR PNOA 2025 y OSM. Datos y licencias en Docs/Geometria.md y Arte/Referencias/LEEME.md. Escala de maqueta provisional.')
R=M.r
def vary(c,t=.093):return scale(c,R.uniform(1-t,1+t))
iron=col('343439');grey=col('67666b');copper=col('805046');glass=col('586370')
stone=col('bba482');limestone=col('c5b495');ash=col('998871');ochre=col('c2a678')
warm=col('d6c6a9');white=col('d6c8b3');cream=col('decbab');dark=col('46352b');door=col('66716c')
black=col('24262a');tile=col('946248');mortar=col('978168')
mesh=read(root/'Techos/Santos.json')
for n,color in [('590',warm),('583',ash)]:
    M.envelope(mesh[n],mesh[n]['base'],color,tile)
grid=read(root.parent/'Nube'/'suelo2025.json')
B=M.box
furniture=[];frontages=[]
def level(x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    g=grid
    return (1-u-v)*g[a][b]+u*g[a+1][b]+v*g[a][b+1] if u+v<=1 else (u+v-1)*g[a+1][b+1]+(1-u)*g[a][b+1]+(1-v)*g[a+1][b]
def align(a,b):
    global A,T,N,W
    A=Vector(a);T=Vector(b)-A;W=T.length;T.normalize()
    N=Vector((T.y,-T.x))
    M.map=lambda v:Vector((*(A+T*v[0]+N*v[1]),v[2]))
def field(i,j,desc):
    ring=parts[i][1][0]
    align(ring[(j+1)%len(ring)],ring[j])
    frontages.append({'tramo':f'F{i:04d}-00-{j:03d}','ancho_m':round(W,3),'alcance':desc})
def floor_at(x,d=.08):return level(*(A+T*x+N*d))
def solid(p,z,key):
    furniture.append({'puntos':[[round(t,4) for t in pt]for pt in p],'alto':round(z,3),'elemento':key})
def obstacle(u,v,d,D,z,key):
    solid([A+T*x+N*y for x,y in [(u,d),(u,D),(v,D),(v,d)]],z,key)
def masonry(x,X,z,Z,c,lay=.295,block=.465,deck=.045):
    count=round((Z-z)/lay)
    for k in range(count):
        h=z+(Z-z)*k/count
        top=z+(Z-z)*(k+1)/count
        u=x
        while u<X-.055:
            w=block*R.uniform(.69,1.37)
            if k%2 and u==x:w*=.47
            v=min(u+w,X)
            if v>X-.17:v=X
            if A.y<79 and z<76.5:
                # Aparejo irregular de ensayo para el lado oriental de la puerta.
                a=u+.005;b=v-.005;l=h+.004;L=top-.004
                dx=lambda:min((b-a)*.24,R.uniform(.012,.06))
                dz=lambda:min((L-l)*.24,R.uniform(.01,.048))
                poly=[(a,l+dz()),(a+dx(),l),(b-dx(),l),(b,l+dz()),(b,L-dz()),(b-dx(),L),(a+dx(),L),(a,L-dz())]
                M.plate(poly,-.066,deck+R.uniform(-.019,.025),vary(c,.271))
            else:
                B(u+.006,v-.006,-.066,deck+R.uniform(-.011,.012),h+.006,top-.006,vary(c,.205))
            u=v
def rail(x,X,z,d=.41):
    B(x-.058,X+.058,.035,d+.067,z-.147,z-.024,stone)
    B(x-.022,X+.022,.025,d+.032,z-.034,z,limestone)
    for h in [.051,.22,.883]:
        B(x-.02,X+.02,d-.018,d+.019,z+h-.017,z+h+.017,iron,'Metal')
        for q in [x,X]:B(q-.017,q+.017,.07,d+.012,z+h-.017,z+h+.017,iron,'Metal')
    count=round((X-x)/.121)
    for i in range(count+1):
        q=x+(X-x)*i/count
        B(q-.013,q+.013,d-.013,d+.013,z-.011,z+.884,iron,'Metal')
        if i%2==0:B(q-.022,q+.022,d-.022,d+.022,z+.28,z+.387,iron,'Metal')
    for q in [x,X]:
        for k in range(1,4):
            D=.07+(d-.07)*k/4
            B(q-.013,q+.013,D-.013,D+.013,z-.009,z+.884,iron,'Metal')
def aperture(x,w,z,Z,kind='ventana',tone=door,d=.38):
    a=x-w/2;b=x+w/2
    assert a>.02 and b<W-.018,(x,w,W)
    B(a-.136,b+.136,.005,.089,z-.107,Z+.154,vary(stone))
    B(a-.018,b+.018,.085,.116,z-.01,Z+.017,black,'Madera')
    B(a,b,.104,.131,z,Z,tone,'Madera')
    if kind=='puerta':
        for k in range(8):
            u=a+w*k/8
            B(u+.006,u+w/8-.007,.124,.144,z+.023,Z-.018,vary(tone,.15),'Madera')
        B(x-.024,x+.024,.135,.172,z,Z,scale(tone,.85),'Madera')
        B(x+.06,x+.097,.149,.198,z+.91,z+1.052,iron,'Metal')
    else:
        for i in [a,x]:
            low=z+.28 if kind=='balcon' else z+.054
            B(i+.052,i+w*.5-.045,.129,.143,low,Z-.063,vary(glass,.21),'Cristal')
            if kind=='balcon':B(i+.042,i+w*.5-.039,.141,.161,z+.69,z+.728,tone,'Madera')
        if kind=='reja':
            for i in range(5):
                u=a+w*(i+1)/6
                M.cyl((u,.18,z),(u,.18,Z),.015,iron,'Metal',6)
            for h in [z+.148,Z-.143]:B(a,b,.158,.197,h,h+.038,iron,'Metal')
        elif kind=='balcon':rail(a-.194,b+.194,z,d)
def bench(x,X,z):
    B(x,X,.051,.591,z-.174,z,ash)
    B(x-.014,X+.03,.043,.6,z-.046,z+.023,limestone)
    for t in [x+.213,(x+X)/2,X-.193]:
        B(t-.109,t+.109,.076,.57,floor_at(t)-.23,z-.155,vary(ash))
    obstacle(x-.014,X+.029,.03,.607,max(.48,z-floor_at((x+X)/2)),'banco de piedra')
def drains(x,z,Z):
    M.pipe([(x,.111,z),(x,.111,Z-.346),(x,.326,Z-.153),(x,.326,Z)],.052,copper,'Metal',9)
    for i in range(4):
        h=z+(Z-z)*(.17+.235*i)
        M.cyl((x,.111,h),(x,.111,h+.067),.062,iron,'Metal',9)
def eave(z,slope=0,d=.31):
    def along(x):return z+slope*x/W
    for v,h,tone in [(d,-.14,dark),(d*.91,-.028,tile)]:
        M.plate([(0,along(0)+h),(W,along(W)+h),(W,along(W)+h+.12),(0,along(0)+h+.12)],-.083,v,tone,'Madera' if h<-.1 else 'Teja')
    for i in range(round(W/.188)):
        x=(i+.5)*W/round(W/.188);h=along(x)
        M.cyl((x,d+.022,h+.062),(x,-.095,h+.156),.066,vary(tile,.19),'Teja',6)
    M.cyl((0,d-.012,along(0)-.034),(W,d-.012,along(W)-.034),.059,copper,'Metal',9)
def lamp(x,z,d=.745):
    B(x-.07,x+.07,.04,.16,z-.22,z+.191,iron,'Metal')
    M.pipe([(x,.147,z-.173),(x,.336,z-.09),(x,.562,z+.026),(x,d,z+.027)],.023,iron,'Metal',6)
    M.cyl((x,d,z),(x,d,z+.194),.056,iron,'Metal',6,.093)
    def ring(v,h):return [(x+a*v,d+b*v,z+h) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    M.prism(ring(.122,.19),ring(.189,.631),col('cac3aa'),'Cristal')
    M.prism(ring(.152,.136),ring(.141,.196),iron,'Metal')
    M.prism(ring(.212,.624),ring(.207,.675),iron,'Metal')
    M.prism(ring(.208,.672),ring(.034,.818),iron,'Metal')
    for p,q in zip(ring(.124,.184),ring(.19,.636)):M.cyl(p,q,.017,iron,'Metal',4)
    M.cyl((x,d,z+.8),(x,d,z+.928),.036,iron,'Metal',6,.011)
# Cara de la plaza. Cabeza del muro de mampostería y quiebro sobre la boca.
field(583,3,'Retorno de mampostería sin huecos visibles, tendidos. Lateral solo parcialmente visto.')
masonry(0,W,76.32,87.945,stone,.278,.442)
for h in [82.39,82.48,82.57,82.62]:M.pipe([(0,.087,h),(W*.48,.119,h-.099),(W,.082,h-.11)],.021,iron,'Metal',5)
field(583,4,'Testero vertical de mampostería al pie de la pendiente, extensión por confirmar.')
masonry(.085,W,76.27,87.986,stone,.298,.487)
for h in [82.39,82.48,82.57]:M.pipe([(0,.086,h-.03),(W*.6,.08,h-.024),(W,.087,h)],.022,iron,'Metal',5)
field(590,1,'Paño de piedra, revoco claro esgrafiado en planta superior, fuente, papelera y cables.')
masonry(0,W,76.16,85.298,stone,.333,.493,.057)
B(0,W,.001,.038,85.285,87.788,col('e3d6c1'))
# Continuación del revoco con esgrafiado de dos tonos sobre el paso de 0591.
L=4.5131
for j in range(9):
    for i in range(13):
        x=.006+.049*i+.021*(j%2);z=85.345+.248*j
        if L*(x+.029)>W-.079:continue
        poly=[]
        for k in range(5):
            a=k/4
            poly.append((L*(x+.018*sin(a*2.7)),z+.23*a))
        for k in range(4,-1,-1):
            a=k/4
            poly.append((L*(x+.027*sin(a*2.7)+.0015),z+.23*a))
        M.plate(poly,.036,.044,col('b7a283'))
for x in [.643,1.996]:
    B(x,x+.106,.006,.275,87.461,87.651,dark,'Madera')

for h in [81.786,81.843]:M.pipe([(0,.094,h),(.91,.093,h-.062),(W,.08,h-.094)],.014,iron,'Metal',5)
eave(87.794,.024)
# Fuente documentada en 2025. El nodo OSM cae cerca del remate norte, con
# discrepancia respecto a la posición entre la jamba y la papelera fotografiadas.
# Revisión por C48, sin cambiar la distancia perpendicular a la fachada.
# Se mantiene separación con el zócalo de la jamba. Ver control_fuente.json.
x=.375;d=.391;h=floor_at(x,d)
fountain=M.map((x,d,h))
B(x-.249,x+.249,.103,.293,h-.163,h+1.153,ash)
B(x-.202,x+.202,.24,.315,h+.322,h+1.082,limestone)
for i in range(12):
    a=i*pi/12;b=(i+1)*pi/12
    M.plate([(x,h+1.082),(x+.245*cos(a),h+1.082+.245*sin(a)),(x+.245*cos(b),h+1.082+.245*sin(b))],.106,.307,ash)
    M.cyl((x+.203*cos(a),.307,h+1.082+.203*sin(a)),(x+.203*cos(b),.307,h+1.082+.203*sin(b)),.024,limestone,'Piedra',5)
M.cyl((x,.259,h+.948),(x,.473,h+.948),.028,iron,'Metal',8)
M.cyl((x,.479,h+.96),(x,.479,h+.899),.022,iron,'Metal',7)
for z0,z1,t,r in [(-.12,.065,ash,.331),(.062,.164,stone,.315),(.162,.314,ash,.3),(.311,.366,limestone,.321),(.359,.37,grey,.231)]:
    M.cyl((x,.421,h+z0),(x,.421,h+z1),r,t,'Piedra',14)
obstacle(x-.336,x+.336,.072,.756,1.345,'fuente de piedra')
x=1.723;h=floor_at(x,.36)
M.cyl((x,.328,h-.17),(x,.328,h+1.102),.038,grey,'Metal',8)
for z0,z1,r,tone in [(.693,.758,.18,iron),(.755,1.27,.17,grey),(1.264,1.312,.19,iron),(1.308,1.313,.149,black)]:
    M.cyl((x,.385,h+z0),(x,.385,h+z1),r,tone,'Metal',12)
for i in range(12):
    a=tau*i/12
    M.cyl((x+.171*cos(a),.385+.171*sin(a),h+.761),(x+.171*cos(a),.385+.171*sin(a),h+.852),.008,iron,'Metal',4)
obstacle(x-.201,x+.201,.183,.602,1.326,'papelera')
field(590,11,'Dos vanos en cada nivel alto del sector contiguo a la puerta, balcón sobre ménsulas. Extremo norte oculto.')
masonry(0,4.87,76.11,81.11,ash,.294,.533)
for x in [1.238,3.83]:
    aperture(x,.946,81.13,83.074,'balcon',door,.248)
    aperture(x,1.071,84.357,86.241,'ventana')
rail(.128,4.716,84.376,.68)
for x in [.351,1.548,2.795,4.166]:
    B(x-.103,x+.103,.04,.633,84.073,84.272,vary(stone))
    B(x-.081,x+.081,.042,.37,83.908,84.09,vary(ash))
eave(86.892,.13)
# Portal junto al arco, testero y balcones al bajar desde la iglesia.
field(590,4,'Portal estrecho, dos ventanas altas, tendido y bajante según ecce.jpg.')
aperture(.723,.934,78.513,80.913,'puerta')
aperture(.697,.631,82.172,83.287)
aperture(.705,.679,85.126,86.317)
B(.074,1.386,.02,.254,78.229,78.528,ash)
drains(W-.059,78.25,87.86)
for i in range(3):M.pipe([(0,.084,81.45+.048*i),(.643,.098,81.52+i*.046),(W,.074,81.561+i*.052)],.017,iron,'Metal',5)
eave(87.747,.054)
field(590,5,'Dos pares de balcones en el paño legible. Entre ambos extremos la toma es rasante, se dejan las dudas sin completar.')
eave(87.092,.106,.49)
for x in [3.286,7.344]:
    for z in [81.276,84.347]:
        aperture(x,1.032,z,z+2.031,'balcon',door,.525)
for i in range(3):
    M.pipe([(0,.075,84.166+i*.045),(4.13,.084,84.021+i*.046),(9.42,.098,83.998+i*.046),(14.16,.114,81.564+i*.047),(W,.078,81.447+i*.052)],.016,iron,'Metal',5)
drains(5.455,79.212,87.025);lamp(.596,83.719,.83)
# El quiebro en escorzo se lee mejor desde el rincón de la iglesia.
field(590,6,'Portal y ventana con reja, balcón alto y ventana, tendidos, bancos, maceteros y escalinata.')
eave(86.863,.221)
aperture(4.268,1.118,81.254,83.254,'puerta')
aperture(4.342,1.01,84.49,86.352,'balcon',door,.529)
aperture(6.983,.935,82.103,83.249,'reja')
aperture(6.99,.558,85.466,86.187,'ventana')
drains(W-.218,79.723,87.07)
for k in range(2):M.pipe([(0,.12,83.75+k*.055),(3.262,.12,83.799+k*.055),(W,.118,84.091+k*.054)],.018,iron,'Metal',6)
bench(.376,3.247,80.962);bench(5.448,7.863,80.6)
# Seis narices aparentes y un rellano. El LiDAR recoge cotas parciales
# de escalera y la calle contigua. Falta medir cada una de las tabicas.
for i in range(6):
    z=81.258-i*.14
    y=.429+i*.25
    B(3.43,5.333,.02,y,80.192,z,vary(ash))
    B(3.413,5.353,y-.194,y+.021,z-.052,z+.003,vary(limestone))
obstacle(3.425,5.356,.017,1.712,.945,'escalinata del portal')
for n,(X,z) in enumerate([(1.567,82.531),(2.062,82.143),(1.543,81.768)]):
    for j in range(4 if n==1 else 3):
        x=X+(j-1)*.726
        M.cyl((x,.121,z-.142),(x,.165,z+.036),.07,col('995435'),'Piedra',7,.13)
        M.cyl((x,.165,z+.022),(x,.165,z+.061),.133,tile,'Piedra',8)
field(587,2,'Paño reducido con acceso y ventana alta. Envolvente heredada, falta cubierta observada.')
B(0,W,.002,.033,79.64,85.398,white)
aperture(.877,.954,80.133,82.431,'puerta',dark)
aperture(1.134,.59,83.625,84.829,'ventana',dark)
M.pipe([(.731,.113,83.435),(.731,.533,83.435),(1.564,.533,83.435),(1.564,.126,83.435)],.017,grey,'Metal',6)
for i in range(4):M.cyl((.736,.177+i*.107,83.445),(1.563,.177+i*.107,83.445),.008,grey,'Metal',5)
eave(85.367,-.049)
# Muro y jardín del flanco sur. Solo el comienzo visible y contiguo al arco.
field(582,2,'Paño alto en el jardín, una ventana por nivel en la porción observada.')
for z in [84.036,87.201]:aperture(.84,.804,z,z+1.326,'ventana',dark)
M.map=Vector
vtx=[(-4.01,73.69),(-5.395,74.262),(-6.957,77.363),(-8.465,80.612),(-11.167,77.203),(-9.51,75.89),(-6.15,73.22),(-4.74,72.11)]
M.prism([(*v,77.391)for v in vtx],[(*v,80.797)for v in vtx],scale(ash,.778))
for j in range(3):
    align(vtx[j],vtx[j+1])
    masonry(0,W,77.825,80.931,ash,.256,.404,.048)
    B(-.013,W+.014,-.303,.081,80.91,81.094,vary(stone))
    if j<2:continue
    for i in range(3):
        x=(W-.308)*i/2+.154
        B(x-.139,x+.139,-.255,.047,81.04,82.969,vary(ash))
        B(x-.158,x+.158,-.277,.062,82.947,83.013,stone)
        def ring(r,z):return [(x+u*r,-.1+v*r,z)for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        M.prism(ring(.169,83.009),ring(.032,83.148),ash)
    for h in [81.241,82.757]:
        B(.151,W-.137,-.094,-.054,h,h+.026,iron,'Metal')
    for i in range(24):
        x=.319+(W-.648)*i/23
        B(x-.017,x+.017,-.094,-.06,81.096,82.771,dark,'Metal')
# Cuatro polígonos convexos cubren la franja. Evitan atravesar el zócalo de colisión.
for i,vertices in enumerate([[0,1,7],[1,2,6,7],[2,3,4,5],[2,5,6]]):
    solid([vtx[j] for j in vertices],3.311 if i<2 else 4.748,'arranque del muro junto al jardín')
M.map=Vector
floor2025(s,l,(-4,86),25)
camera(s,l,(-16.75,94.46,81.956),(-7.117,96.665,83.179),22)
(root/'mobiliario_santos.json').write_text(json.dumps(furniture,ensure_ascii=False,indent=2),encoding='utf-8')
write(s,M,{'sustituye_visual':[590],'sobre_parte':[582,583,587],'origen':'EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).',
   'referencia':M.reference,'tramos':frontages,'mobiliario':'mobiliario_santos.json','limites':'Lectura exterior parcial, sin acceder a interiores ni asumir el número real de peldaños. Empalme del muro, vuelo, jardinera y verja pendientes de comprobación. Vegetación en la capa PNOA. Se conserva la colisión del ensayo de 0591.',
   'fuente':{'referencia':'azogue2025.jpg. Posición de ensayo sobre el primer tercio de F0590-00-001. Ver control_fuente.json y control_umbrales.json. Contrastar con nodo OSM 2961982964.',
             'OSM_xy':[4.281,78.553],'ensayo_xy':[round(q,4) for q in fountain.xy],'diferencia_m':round((fountain.xy-Vector((4.281,78.553))).length,3)},
   'techo':'Techos/control_santos.json. 0590 se sustituye. Se prolonga la coronación de 0583 sobre la cara documentada y se conserva la pieza de origen.'})
