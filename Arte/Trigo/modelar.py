"""Modelos provisionales de Trigo 2, 3, 4 y 9. Cambio de cubierta observado en 0543.
blender -b --factory-startup --python-exit-code 1 --python Arte/Trigo/modelar.py
RENDER=1 opcional. Fuente tridimensional generada solo con coordenadas y geometría propias.
"""
from pathlib import Path
import math,sys,os,json
aqui=Path(__file__).parent.resolve()
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=Path(os.getenv('TALLER_TRIGO',aqui))
from taller import *
roof=read(aqui/'cubiertas.json')
g=read(aqui.parent/'Nube'/'suelo2025.json')
credito='DGC 40227, partes y observación exterior del 13/04/2015. PNOA MA julio 2023 y expedita LiDAR 13/09/2025. Geometría propia de ensayo sin fotografía incorporada. Ausencia de control terrestre.'
tono=col('cfb786');piedra=col('c3a780');cal=col('d7c8ac');pardo=col('846043')
hierro=col('393533');canal=col('6d6960');zinc=col('8b887b');barro=col('a56849')
fondo=col('372f28');madera=col('74513b');vidrio=col('495559')
gris=col('807764');cable=col('2d2926')
def piso(p):
 x,y=p[:2];u=2*(x+152.5);v=2*(152.5-y);i,j=int(u),int(v);u-=i;v-=j
 return g[j][i]*(1-u-v)+g[j][i+1]*u+g[j+1][i]*v if u+v<=1 else g[j+1][i+1]*(u+v-1)+g[j+1][i]*(1-u)+g[j][i+1]*(1-v)
def crear(n,centro,dim):
 global M,B,P,C,W,variacion,s,c,l
 s,c,l=setup('Plaza del Trigo · '+n)
 s.render.resolution_x,s.render.resolution_y=dim
 M=Model(n+'_ensayo',centro,credito)
 B,P,C,W=M.box,M.plate,M.cyl,M.pipe
 variacion=lambda a,v=.09:scale(a,1+M.r.uniform(-v,v))
def ejes(a,b):
 global norte,origen,xaxis,L
 origen=Vector((*a,0));L=math.dist(a,b)
 xaxis=(Vector((*b,0))-origen).normalized();norte=Vector((-xaxis.y,xaxis.x,0))
 M.map=lambda v:origen+v[0]*xaxis+v[1]*norte+Vector((0,0,v[2]))
 return L
def banco(n,color):
 d=roof[n];M.envelope(d,d['z_base_m'],color,barro)
def revelar(x0,x1,z0,z1,tinte=piedra,an=.133,dovela=False):
 # Marco ciego sobre el frente, sin crear un acceso al interior.
 B(x0-.025,x1+.025,-.054,-.008,z0-.02,z1+.02,fondo,'Madera')
 for u in (x0-an,x1):
  if dovela:
   n=max(1,round((z1-z0)/.39))
   for j in range(n):
    v=z0+(z1-z0)*j/n
    B(u,u+an,-.165,-.012,v+.004,v+(z1-z0)/n-.003,variacion(tinte))
  else:B(u,u+an,-.16,-.011,z0,z1,variacion(tinte,.035))
 B(x0-an-.022,x1+an+.022,-.178,-.013,z1,z1+an*1.12,tinte)
 B(x0-an-.024,x1+an+.024,-.19,-.014,z0-an*.69,z0,scale(tinte,.88))
def carpinteria(u,w,z,h,estilo='vidrio',tinte=madera,hojas=2,marco=piedra,an=.133,rayas=0):
 a,b=u-w/2,u+w/2
 revelar(a,b,z,z+h,marco,an,estilo=='tabla')
 for j in range(hojas):
  centro=a+(j+.5)*w/hojas
  iz=a+j*w/hojas+.016;der=a+(j+1)*w/hojas-.016
  B(iz,der,-.093,-.035,z+.026,z+h-.019,variacion(tinte,.04),'Madera')
  if estilo in ('vidrio','porton','reja'):
   bajo=z+.105 if estilo!='porton' else z+.95
   B(iz+.067,der-.067,-.104,-.09,bajo,z+h-.088,variacion(vidrio,.18),'Cristal')
   for k in range(rayas):
    pos=bajo+(k+1)/(rayas+1)*(z+h-.088-bajo)
    B(iz+.051,der-.051,-.112,-.09,pos-.013,pos+.013,tinte,'Madera')
  if estilo in ('tabla','porton'):
   tope=z+h-.05 if estilo=='tabla' else z+.906
   n=max(1,round((tope-z)/.41))
   for k in range(n):
    hpa=(tope-z-.055)/n
    for m in range(2 if estilo=='tabla' else 1):
     wpa=(der-iz-.049)/(2 if estilo=='tabla' else 1)
     sub=iz+.026+m*wpa
     B(sub+.018,sub+wpa-.018,-.109,-.089,z+.081+k*hpa,z+.035+(k+1)*hpa,variacion(tinte,.17),'Madera')
     B(sub+.039,sub+wpa-.039,-.115,-.106,z+.112+k*hpa,z+.004+(k+1)*hpa,variacion(tinte,.12),'Madera')
  if estilo=='persiana':
   B(iz+.025,der-.025,-.104,-.075,z+.04,z+h-.025,col('777967'),'Metal')
   n=max(3,round(h/.074))
   for k in range(n):
    v=z+.045+(h-.071)*(k+.5)/n
    B(iz+.021,der-.021,-.11,-.10,v-.006,v+.006,variacion(col('5e604f'),.06),'Metal')
 if estilo in ('tabla','porton'):
  for x in (u-.068,u+.068):
   B(x-.02,x+.02,-.147,-.093,z+.92,z+1.16,hierro,'Metal')
   C((x,-.15,z+1.02),(x,-.19,z+1.02),.029,col('98774a'),'Metal',7)
def balcon(u,w,z,fondo_b=.53,altura=.949,adornos=False):
 a,b=u-w/2,u+w/2;y=-fondo_b
 if fondo_b>.26:
  B(a-.053,b+.053,y-.039,-.012,z-.131,z-.038,variacion(gris))
  B(a-.018,b+.018,y+.019,-.016,z-.174,z-.130,piedra)
  for t in (a+.23,b-.23):
   P([(t-.027,z-.174),(t+.027,z-.174),(t+.026,z-.262),(t-.026,z-.262)],-.25,-.052,hierro,'Metal')
   C((t,y+.096,z-.175),(t,-.08,z-.32),.017,hierro,'Metal',6)
 for hh in (z+.04,z+altura):
  B(a-.016,b+.016,y-.018,y+.019,hh-.021,hh+.02,hierro,'Metal')
  if fondo_b>.26:
   for x in (a,b):B(x-.014,x+.014,y,-.132,hh-.015,hh+.015,hierro,'Metal')
 n=math.ceil(w/.127)
 for i in range(n+1):
  u=a+(b-a)*i/n
  B(u-.011,u+.011,y-.011,y+.011,z-.038,z+altura,hierro,'Metal')
  if adornos and 0<i<n and i%2==1:
   C((u,y,z+.28),(u,y,z+.335),.028,canal,'Metal',6,.018)
   C((u,y,z+.685),(u,y,z+.741),.017,canal,'Metal',6,.026)
 if fondo_b>.26:
  for x in (a,b):
   for j in range(1,math.ceil((fondo_b-.14)/.128)+1):
    y=-fondo_b+j*(fondo_b-.15)/math.ceil((fondo_b-.14)/.128)
    B(x-.011,x+.011,y-.011,y+.011,z-.038,z+altura,hierro,'Metal')
def bajante(x,z0,h,off=-.149,tono=canal):
 W([(x,off,z0),(x,off,h-.46),(x,-.324,h-.27),(x,-.324,h-.08)],.054,tono,'Metal',8)
 C((x,off,z0),(x,off,z0+.73),.061,hierro,'Metal',8)
 for k in range(math.floor((h-z0-.66)/1.62)):
  z=z0+.79+1.62*k
  C((x,off,z),(x,off,z+.035),.063,variacion(canal),'Metal',8)
def canto(a,b,h,h1=None,an=.32,teja=True):
 h1=h if h1 is None else h1
 M.plate([(a,h-.192),(b,h1-.192),(b,h1-.075),(a,h-.075)],-an,.06,madera,'Madera')
 C((a,-an,h-.10),(b,-an,h1-.10),.063,canal,'Metal',8)
 n=round((b-a)/.186)
 if teja:
  for i in range(n):
   u=a+(b-a)*(i+.5)/n
   z=h+(h1-h)*(i+.5)/n
   C((u,-an-.015,z-.046),(u,.075,z+.005),.081,variacion(barro,.32),'Teja',6,.068)
 for i in range(round((b-a)/.5)):
  u=a+(b-a)*(i+.5)/round((b-a)/.5);z=h+(h1-h)*(u-a)/(b-a)
  B(u-.043,u+.043,-an+.038,.01,z-.265,z-.151,pardo,'Madera')
def acometida(puntos,r=.018):
 W([(u,-.19,z) for u,z in puntos],r,cable,'Metal',5)
def cuadro(u,z,w=.18,h=.275):
 B(u-w*.5,u+w*.5,-.172,-.01,z,z+h,col('a49f91'),'Metal')
 B(u-w*.43,u+w*.43,-.188,-.16,z+.021,z+h-.022,col('c5c6be'),'Metal')
def fondo_ensayo(centro,t=17):
 floor2025(s,l,centro,t)
def guardar(camera1,nombre,info,otros=()):
 pos,to,lens=camera1
 camera(s,l,pos,to,lens)
 ambas={**{'referencia':credito,'sistema':'EPSG:25830. E − 437250, N − 4572050, cota − 900. Metros. glTF con Y arriba.'},**info}
 write(s,M,ambas)
 if os.getenv('RENDER'):
  for i,(eye,aim,k) in enumerate(otros,2):
   s.camera.location=eye;s.camera.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
   s.camera.data.lens=k
   s.render.filepath=str(taller.root/'Capturas'/(nombre+'_'+str(i)+'.png'))
   bpy.ops.render.render(write_still=True)

def sur():
 crear('Sur',(33.5,-47,76.8),(1280,1190))
 banco('Trigo2',col('c1a982'));banco('Trigo9',col('caa469'))
 # El alzado de dos parcelas mantiene los huecos a distinta cota. Las juntas de la
 # envolvente se quedan dentro del resalte del frente, sin alterar los vértices.
 L=ejes((28.35,-49.48),(20.86,-50.21))
 P([(0,76.52),(L,76.55),(L,84.11),(0,83.94)],-.023,.044,col('ceb68b'))
 P([(0,76.40),(L,76.49),(L,77.59),(0,77.68)],-.04,-.015,col('b29a78'))
 for k in range(13):
  x=L-.23-(k%2)*.155
  B(x,L+.01,-.081,-.014,76.68+k*.538,77.211+k*.538,variacion(col('b99c6b'),.11))
 carpinteria(2.544,1.15,76.784,1.94,'porton',col('604734'),2,col('c5a479'),.13,0)
 carpinteria(4.625,1.32,76.76,2.105,'tabla',col('5e402b'),2,col('b59c76'),.113)
 carpinteria(1.622,.973,79.121,1.83,'vidrio',col('736957'),2,tono,.161,2)
 balcon(1.58,1.868,79.165,.556,1.01,True)
 carpinteria(4.312,.631,79.91,.854,'vidrio',col('6a5a49'),2,tono,.138)
 carpinteria(1.818,.662,82.036,.774,'vidrio',col('796c58'),2,col('c0a472'),.142)
 carpinteria(4.457,1.048,81.741,1.51,'vidrio',col('706454'),2,tono,.157,2)
 balcon(4.445,1.553,81.777,.43,.967,True)
 # Sin rótulo particular. La pieza es solo el soporte observado.
 B(3.802,5.506,-.086,-.029,79.13,79.726,col('c8b38f'))
 B(4.596,4.747,-.248,-.055,79.77,79.846,hierro,'Metal')
 canto(.015,L,84.012,84.18,.283)
 bajante(.105,76.73,84.015);bajante(L-.054,76.54,84.18)
 acometida([(0,81.39),(.58,81.37),(2.75,81.34),(3.497,81.323),(5.85,81.335),(L,81.30)],.024)
 acometida([(0,81.345),(.66,81.30),(2.95,81.31),(5.17,81.263),(L,81.22)],.009)
 acometida([(3.362,81.325),(3.48,81.18),(3.48,79.272),(3.57,78.987),(3.82,78.987),(3.88,79.03)],.015)
 cuadro(.25,80.14,.238,.287);cuadro(3.41,78.984,.223,.326)
 cuadro(3.316,78.367,.169,.252);cuadro(3.511,78.367,.169,.252)
 # Trigo 9. Zócalo escalonado y portal ancho, una única vertical en plantas altas.
 L=ejes((45.77,-37.88),(40.77,-41.27))
 B(0,L,-.02,.01,75.44,78.1,col('857968'))
 B(0,L,-.036,-.018,78.09,79.47,col('976e43'))
 panel=col('d9af66'); j=79.476
 B(0,L,-.019,.008,j,84.785,col('785231'))
 for k in range(12):
  h=.304 if k in [0,6,11] else .49
  lim=[0,.525];paso=.682 if k in [0,6,11] else 1.127;ini=.525+paso*(.53 if k%2 else 1.)
  while ini<L-.77:lim.append(ini);ini+=paso
  lim.extend([L-.45,L])
  for a,b in zip(lim,lim[1:]):
   d=col('d0a264') if a==0 or b==L or k in [0,6,11] else panel
   B(a+.008,b-.008,-.034,-.012,j+.008,j+h-.009,variacion(d,.042))
  j+=h
 for k in range(3):
  z=78.13+.44*k
  for x0,x1 in ((.055,2.44),(5.29,L-.06)):
   B(x0,x1,-.05,-.027,z,z+.412,variacion(col('a97b43'),.06))
 carpinteria(3.963,2.151,76.963,2.177,'tabla',col('81502d'),2,col('d6ab72'),.284)
 B(2.548,5.346,-.486,-.023,76.76,76.986,col('a99a85'))
 for h in (79.982,82.478):
  carpinteria(3.871,1.046,h,1.636,'persiana',col('564333'),1,col('d3a665'),.188)
 balcon(3.86,1.847,80.044,.582,.987,True)
 balcon(3.87,1.116,82.517,.176,.94)
 canto(.013,L-.006,84.898,84.857,.356)
 bajante(.064,75.6,84.95);bajante(L-.082,76.84,84.883)
 cuadro(5.858,79.99,.154,.242)
 acometida([(L,79.548),(5.692,79.53),(5.643,79.625),(5.88,79.708),(5.88,80.07)])
 # La chimenea se acota con el grupo alto de la nube. El mástil es indicativo.
 B(4.169,4.71,5.223,5.968,87.29,88.728,col('bdad95'))
 B(4.102,4.777,5.163,6.03,88.72,88.85,col('746459'))
 B(4.235,4.632,5.201,5.238,88.397,88.66,fondo)
 C((4.04,5.017,87.41),(4.04,5.017,89.433),.026,zinc,'Metal',6)
 for h in (88.86,89.242):
  C((4.04,4.646,h),(4.04,5.39,h),.014,zinc,'Metal',5)
  for k in range(5):C((3.9,4.673+k*.15,h),(4.18,4.673+k*.15,h),.009,zinc,'Metal',5)
 # Hueco entre calle y rasante del portal. No se completa la escalera lateral oculta.
 # El cubo se observa sobre un apoyo próximo al salto de cota. Su altura es estimada.
 z=piso(M.map((2.30,-.529,0)))
 C((2.30,-.529,z-.131),(2.30,-.529,z+.692),.172,canal,'Metal',12,.211)
 C((2.30,-.529,z+.675),(2.30,-.529,z+.753),.227,hierro,'Metal',12)
 C((2.30,-.529,z+.756),(2.30,-.529,z+.772),.181,fondo,'Metal',12)
 for x in (2.12,2.48):B(x-.025,x+.025,-.56,-.51,z-.18,z+.792,canal,'Metal')
 mob=[dict(puntos=[[round(a,4) for a in M.map((x,y,0))[:2]] for x,y in [(2.061,-.784),(2.542,-.784),(2.542,-.27),(2.061,-.27)]],alto=.90)]
 (aqui/'mobiliario_sur.json').write_text(json.dumps(mob,indent=2))
 fondo_ensayo((34,-45),18)
 guardar(((23.42,-39.07,78.575),(24.63,-49.9,80.218),33),'Sur',
  {'sustituye_visual':[549,550,552],'sobre_parte':[],'mobiliario':'mobiliario_sur.json',
  'ajuste':'ajuste.json','frentes':['F0549-00-002','F0550-00-000','F0552-00-000'],
  'limites':'Lectura exterior de 2015. Núm. 2 con dos puertas, dos balcones a distinto nivel, huecos menores, cableado y soporte sin identidad comercial. Núm. 9 con portón, franjas de revoco, persianas, balcón, barandilla, mástil y papelera estimada. Sin acceso. Cubiertas interpoladas a partir del LiDAR 2025. Se conservan 0548, 0551 y 0553. Sin interior, útiles ocultos, matrícula o nombre de particulares.'},
   [((36.64,-30.11,78.813),(43.06,-39.97,80.745),34)])

def reja(x,w,z,h,cuantos):
 for k in range(cuantos):
  t=x-w*.5+k*w/(cuantos-1)
  B(t-.012,t+.012,-.19,-.166,z,z+h,hierro,'Metal')
 for hz in (z+.12,z+h*.38,z+h*.78,z+h-.101):
  B(x-.51*w,x+.51*w,-.19,-.151,hz-.017,hz+.017,hierro,'Metal')
def toldo(a,b,z0,z1):
 def f(u):return z0+(u-a)*(z1-z0)/(b-a)
 C((a,-.27,f(a)),(b,-.27,f(b)),.052,hierro,'Metal',8)
 for k in range(25):
  u=a+(b-a)*k/25;v=a+(b-a)*(k+1)/25
  t=variacion(col('bcac78') if k%2 else col('774537'),.084)
  C((u,-.265,f(u)),(v,-.265,f(v)),.078,t,'Lona',7)
  B(u,v,-.309,-.286,f(u)-.117,f(u)-.02,t,'Lona')
 for x in (a+.105,b-.105):
  W([(x,-.27,f(x)-.02),(x,-.12,f(x)-.55),(x,-.06,f(x)-.57)],.0155,hierro,'Metal',6)
def placa(u,z):
 # Letras dibujadas a mano para el nombre público de la plaza.
 d={'P':[[[0,0],[0,1],[.63,1],[.8,.85],[.8,.61],[.64,.47],[0,.47]]],
 'L':[[[0,1],[0,0],[.8,0]]],'A':[[[0,0],[.38,1],[.8,0]],[[.17,.39],[.63,.39]]],
 'Z':[[[0,1],[.75,1],[0,0],[.78,0]]],'D':[[[0,0],[0,1],[.52,1],[.76,.75],[.76,.25],[.52,0],[0,0]]],
 'E':[[[.74,0],[0,0],[0,1],[.74,1]],[[0,.54],[.6,.54]]],
 'T':[[[0,1],[.8,1]],[[.4,1],[.4,0]]],'R':[[[0,0],[0,1],[.62,1],[.8,.86],[.8,.6],[.64,.49],[0,.49]],[[.37,.49],[.79,0]]],
 'I':[[[.11,1],[.69,1]],[[.4,1],[.4,0]],[[.11,0],[.69,0]]],
 'G':[[[.74,.81],[.58,1],[.18,1],[0,.83],[0,.15],[.21,0],[.78,.11],[.78,.48],[.5,.48]]],
 'O':[[[.2,0],[0,.25],[0,.77],[.18,1],[.6,1],[.79,.73],[.79,.21],[.57,0],[.2,0]]]}
 B(u-.257,u+.257,-.112,-.043,z-.263,z+.263,col('998265'))
 B(u-.243,u+.243,-.13,-.101,z-.253,z+.253,col('e3dbbf'))
 for name,yp,h in [('PLAZA',.107,.059),('DEL',.018,.041),('TRIGO',-.109,.072)]:
  for j,txt in enumerate(name):
   for dots in d[txt]:
    W([(u+(x+(j-(len(name)-1)/2)*1.23-.4)*h,-.132,z+yp+y*h) for x,y in dots],.0035,col('374b57'),'Piedra',4)
def soporte_solar():
 # Componentes cerradas, sin caras internas entre prismas ni aristas
 # prolongadas hacia el retorno aislado de la esquina de Los Fueros.
 puntos,caras,colores=M.mesh.setdefault('Residuo de altura',([],[],[]))
 for d in read(Path(os.getenv('SOPORTE_0543',aqui/'Solar'/'inferior.json'))):
  ini=len(puntos);n=len(d['techo'])
  for x,y,z in d['techo']:
   puntos.append(Vector((x,y,z))-M.center)
   colores.append(variacion(col('9f9380'),.155))
  for (x,y,_),z in zip(d['techo'],d['base']):
   puntos.append(Vector((x,y,z))-M.center)
   colores.append(variacion(col('827563'),.13))
  for a,b,c in d['caras']:
   caras.extend([[ini+a,ini+b,ini+c],[ini+n+c,ini+n+b,ini+n+a]])
  for a,b in d['extremos']:
   caras.append([ini+b,ini+a,ini+n+a,ini+n+b])
def llegada():
 # Encuadre de Los Fueros observado en la simulación tras tres segundos.
 ojo=Vector((16.12226146,-47.71969177,79.53257765))
 yaw,pitch=-.909535833,.1866801935
 destino=ojo+10*Vector((sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),-sin(pitch)))
 s.render.resolution_x=1280;s.render.resolution_y=720
 s.camera.location=ojo;s.camera.rotation_euler=(destino-ojo).to_track_quat('-Z','Y').to_euler()
 s.camera.data.lens=36/(2*math.tan(radians(28))*16/9)
 s.cycles.samples=int(os.getenv('MUESTRAS',6))
 s.render.filepath=str(taller.root/'Capturas'/'Oeste_Llegada.png')
 bpy.ops.render.render(write_still=True)
def oeste():
 crear('Oeste',(3,-36,78.15),(1350,1140))
 for name,clr in [('Trigo4','c8af81'),('Fondo4','bbae91'),('Fondo5','a59985'),('Medianera45','bba98b')]:
  banco(name,col(clr))
 # Trigo 3. La meseta se ha localizado con nueve retornos de suelo. Cota de trabajo.
 L=ejes((-3.07,-26.89),(-1.77,-30.77))
 P([(0,78.956),(L,78.114),(L,85.729),(0,85.836)],-.024,.01,col('d6c9a8'))
 for k in range(3):
  B(3.84,4.087,-.044,-.016,78.39+k*2.39,80.758+k*2.39,variacion(tono))
 carpinteria(1.986,1.067,79.169,2.104,'reja',col('6a5844'),2,col('b8a785'),.171,3)
 reja(1.985,1.074,79.179,2.091,9)
 for z,h in [(81.662,1.741),(83.988,1.482)]:
  carpinteria(1.982,.926,z,h,'vidrio',col('60412e'),2,col('b8a67e'),.172,1)
  balcon(1.982,1.023,z+.047,.178,.864)
 canto(.028,L-.017,85.908,85.818,.261)
 bajante(.159,79.09,85.877)
 cuadro(3.05,81.726,.287,.411);cuadro(3.041,80.878,.42,.394)
 acometida([(0,83.639),(.43,83.559),(1.6,83.522),(3.35,83.51),(3.939,83.56),(L,83.47)])
 acometida([(3.004,82.01),(2.845,81.91),(2.805,82.075),(2.84,85.39),(2.718,85.492),(1.05,85.45),(.233,85.44)],.012)
 placa(3.604,82.284)
 # Rótulo suspendido en neutro, sin identidad, mobiliario interior ni caricaturas.
 B(.369,.418,-.762,-.203,82.364,83.186,col('576c67'),'Metal')
 for x in (.365,.422):B(x-.008,x+.008,-.718,-.247,82.411,83.14,col('c6c798'),'Piedra')
 for z in (82.264,83.266):C((.392,-.81,z),(.392,-.1,z),.018,hierro,'Metal',6)
 # Trigo 4. Frente común a dos partes. El alzado restante del 5 de 2015 se omite.
 ejes((-1.64,-31.12),(4.98,-38.86))
 ancho=8.52
 P([(0,78.016),(ancho,77.74),(ancho,86.889),(0,87.133)],-.021,.026,col('d9b677'))
 # Reparaciones de revoco en la base. El contorno de pérdida solo es indicativo.
 P([(0,77.986),(ancho,77.7),(ancho,79.201),(8.254,79.37),(7.33,79.312),(6.06,79.625),(5.642,79.213),(4.264,79.06),(3.536,79.158),(2.71,79.46),(1.314,79.378),(0,79.466)],-.032,-.017,col('b7ad95'))
 for x in (.007,ancho-.23):
  for k in range(13):
   z=78.249+k*.665
   B(x,x+.22,-.064,-.015,z,z+.656,variacion(col('bd8765')))
 carpinteria(1.409,1.31,78.36,2.417,'porton',col('65472e'),2,piedra,.126,2)
 carpinteria(4.09,1.19,79.082,1.933,'vidrio',col('704731'),2,piedra,.173,2)
 carpinteria(7.139,1.663,78.11,2.883,'vidrio',col('93683b'),2,piedra,.177,1)
 toldo(.371,8.398,81.115,81.316)
 P([(.125,82.084),(ancho,81.923),(ancho,81.972),(.125,82.134)],-.114,-.013,col('c8ab76'))
 carpinteria(3.805,1.228,82.281,1.845,'vidrio',col('664835'),2,col('d3b480'),.173,1)
 balcon(3.839,1.681,82.313,.577,.934,True)
 for t in (3.034,4.631):C((t,-.897,83.642),(t,-.101,83.632),.016,hierro,'Metal',7)
 carpinteria(7.076,1.133,82.206,1.884,'vidrio',col('584332'),2,col('b98967'),.139,1)
 balcon(7.062,1.162,82.248,.183,.787)
 # Abatimiento de la persiana observado desde la plaza.
 for j in range(7):B(6.513,7.625,-.127,-.11,83.753+j*.047,83.795+j*.047,col('a2946a'),'Metal')
 for u,z,h,w in [(1.801,85.231,1.301,1.099),(4.13,85.57,.96,.931),(6.965,85.054,1.484,1.124)]:
  carpinteria(u,w,z,h,'persiana',col('6b4c32'),1,col('b47e62'),.161)
  balcon(u,w+.033,z+.018,.2,min(.793,h*.575))
 canto(.005,ancho-.014,87.195,86.987,.252)
 bajante(ancho-.105,77.91,87.036)
 cuadro(.192,81.791,.18,.243)
 acometida([(0.,82.103),(.293,82.137),(3.01,82.016),(4.94,82.164),(6.42,82.113),(8.51,82.14)],.015)
 # El vuelo 2025 encuentra una masa baja y puntos aislados de hasta 2,8 m.
 # La forma de esta zona se limita al soporte medido. No asigna un uso al solar.
 soporte_solar()
 fondo_ensayo((6,-36),15)
 guardar(((-6.762,-40.10,79.541908),(1.74,-34.54,82.416),25),'Oeste',
  {'sustituye_visual':[543,545],'sobre_parte':[544,547],
    'ajuste':'ajuste.json','bajos':'Solar/estratos.json','frentes':['F0547-00-000','F0544-00-006','F0545-00-003'],
    'limites':'Trigo 3 y 4. Alzados de ensayo según observación de 2015. Cota local provisional 79,169 m en la meseta de Trigo 3. Barandilla, tramos de escalera y alturas de huecos por verificar. La foto de 2015 de Trigo 5 es incompatible con la falta de cubierta continua en 2025. En 0543 solo se ensayan cuerpos laterales y el soporte inferior de 89 ecos de 2025. Otros 16 ecos elevados y el aislado se documentan en Solar, fuera del suelo. Se conserva la colisión catastral completa y se protege el conjunto privado, sin crear un paso. Los materiales y la ocupación posteriores al vuelo se desconocen.'},
   [((-8.116,-31.774,80.946),(-2.425,-28.954,82.291),21),((.125,-50.412,82.191),(8.73,-37.624,81.62),35)])
 if os.getenv('LLEGADA') or os.getenv('RENDER'):llegada()
if __name__=='__main__':
 (taller.root/'Capturas').mkdir(exist_ok=True,parents=True)
 if os.getenv('LOTE','ambos') in ('ambos','sur'):sur()
 if os.getenv('LOTE','ambos') in ('ambos','oeste'):oeste()
