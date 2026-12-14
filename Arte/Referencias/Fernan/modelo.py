"""Generador del testero, pretil, recinto y nueve contornos en Fernán González 12."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from taller_plaza import *
b=Path(__file__).parent
taller.root=b
dat=read(b/'Ajuste.json')
conjunto=bool(os.getenv('CONJUNTO_FERNAN'))
salida=Path(os.getenv('SALIDA_FERNAN') or (b if conjunto else b.parent))
taller.root=salida
s,c,l=setup('Dos niveles de Fernán González · estudio')
bpy.context.preferences.filepaths.save_version=0

ref='Estudio. DGC 40227. Lectura exterior 13/04/2015, PECH 390, PNOA 13/09/2025. Contacto en campo por validar. Sin escalones inferidos.'
M=E=F=Model('Fernan12_ensayo',(-28,73,87),ref)
A=Vector(dat['origen']);T=Vector(dat['T']);T.normalize();N=Vector((-T.y,T.x))
def loc(p):
 u,v,z=p
 return Vector((*(A+u*T+v*N),z))
def xyz(u,v):return tuple(A+u*T+v*N)
def galibo(u,v,z):
 # Las inclinaciones de la coronación se aproximan con dos chaflanes. Sin talla simulada.
 return [(u,v+d,z+h)for d,h in [(-.25,-.14),(-.204,-.058),(-.13,-.013),(-.026,0),(.128,-.016),(.196,-.06),(.25,-.155)]]
for j,(a,d)in enumerate(zip(dat['uvw'],dat['uvw'][1:])):
 m=M
 x,y=galibo(*a),galibo(*d)
 m.prism([x[0],x[-1],(*x[-1][:2],85.13),(*x[0][:2],85.13)],[y[0],y[-1],(*y[-1][:2],85.13),(*y[0][:2],85.13)],col('d3be9b'),'Mampostería',loc)
 m.prism(x,y,col('a49379'),'Remate',loc)
# La dirección izquierda-derecha del testero es +N. El material ocupa el exterior de 0571.
B=contorno(571);G=Frente(F,B[7],B[5])
fabrica=col('bfb5a2');contorno_cal=col('d6cbb5');postigo=col('68896e')
G.box(0,G.W,-.057,.056,85.12,94.43,fabrica)
for x in [0,G.W-.312]:
 G.box(x,x+.312,-.081,.018,85.25,94.43,contorno_cal)
for z in [88.87,91.43]:G.box(.312,G.W-.312,-.081,.02,z,z+.125,contorno_cal)
huecos=[('portal',3.28,1.30,86.44,88.50),('respiradero',4.78,.24,87.40,87.74),
 ('ventana',1.49,.407,90.48,90.92),('ventana',1.49,.433,93.03,93.46),
 ('balcon',3.74,.955,89.07,91.12),('hueco alto',3.74,.955,91.91,93.72)]
# Solo un umbral apoyado y sin escalones interpolados.
G.box(2.53,4.03,-.315,-.11,85.12,86.432,col('a4947d'))
G.box(2.485,4.075,-.346,-.112,86.343,86.442,col('bcb099'))
for tipo,x,w,h,H in huecos:
 a,d=x-w/2,x+w/2
 G.box(a-.12,d+.12,-.12,-.051,h-.10,H+.15,contorno_cal)
 G.box(a,d,-.139,-.107,h,H,col('302d27'),'Madera')
 if tipo=='portal':
  for j in range(7):
   G.box(a+j*w/7+.009,a+(j+1)*w/7-.009,-.144,-.122,h+.028,H-.024,col('685f4b'),'Madera')
 elif tipo=='ventana':
  G.box(a+.035,d-.035,-.145,-.128,h+.032,H-.03,col('807e73'),'Vidrio')
 elif tipo in ('balcon','hueco alto'):
  G.box(a+.035,d-.035,-.16,-.131,h+.034,H-.06,postigo,'Madera')
  G.box(x-.015,x+.015,-.179,-.14,h+.056,H-.039,col('4a594d'),'Madera')
  D=.522 if tipo=='balcon' else .212
  if tipo=='balcon':
   G.box(a-.197,d+.197,-D-.032,-.046,h-.12,h,contorno_cal)
  for z in [h+.062,h+1.042]:
   G.pipe([(a-.133,-.121,z),(a-.133,-D,z),(d+.133,-D,z),(d+.133,-.121,z)],.019,forja)
  for j in range(11):
   t=a-.13+(w+.26)*j/10
   G.cyl((t,-D,h+.05),(t,-D,h+1.04),.011,forja,'Metal',6)
G.box(-.16,G.W+.16,-.422,.015,94.42,94.565,viga,'Madera')
for j in range(9):
 t=.08+(G.W-.16)*j/8;G.box(t-.057,t+.057,-.41,-.049,94.238,94.432,viga,'Madera')
# Teja a cargo de la prueba de cubierta separada. G.box(-.17,G.W+.17,-.425,.09,94.55,94.658,teja,'Teja')
# Cancela de lectura provisional. Su posición a lo largo del tramo no está medida.
p=read(b/'Puerta.json')[0]
R=[Vector(i)for i in p['puntos']]
K=[Frente(E,a,e)for a,e in zip(R[1:],R[2:])]
cerramiento=col('c9b69e')
for j,t in enumerate(K):
 H=87.53 if j==0 else 87.47
 def tramo(x0,x1):
  t.box(x0,x1,.0,.332,85.085,H,cerramiento,'Mampostería')
  t.box(x0,x1,-.013,.349,H-.017,H+.09,col('b29e80'),'Piedra')
 if j==0:
  tramo(-.014,1.056);tramo(2.116,t.W+.013)
 else:tramo(0,t.W-.054)
go=K[0];color=col('46694c')
q,r=1.056,2.116
go.box(q-.01,r+.01,.12,.172,85.931,86.568,color,'Metal')
def arc(x):return 87.39-.68*((x-(q+r)*.5)**2)
for j in range(9):
 x=q+.017+(r-q-.034)*j/8
 go.cyl((x,.143,86.548),(x,.143,arc(x)),.0135,color,'Metal',6)
go.pipe([(x,.143,arc(x))for x in [q+(r-q)*i/20 for i in range(21)]],.028,color,'Metal',8)
for z in [85.992,86.567]:go.box(q-.01,r+.01,.10,.185,z-.019,z+.019,color,'Metal')
info=dict(estado='Propuesta provisional con apoyo en la malla de Fernan/Pie0571.json',huecos=huecos,ancho=G.W,
    sobre_parte=[571],sustituye_visual=[],sector='Bifurcación de Fernán González',
    mobiliario='mobiliario_fernan12.json',
    tramos=[dict(tramo='F0571-00-006',ancho_m=4.512,alcance='Testero con portal bajo, dos ventanas pequeñas, balcón y cierre superior. Cota del umbral pendiente de comprobación.'),
        dict(tramo='F0571-00-005',ancho_m=1.054,alcance='Retorno en continuidad del testero, respiradero y remate de esquina.')],
    referencia=ref,
    colision='Ocho polígonos para el pretil y uno de cierre de parcela. Mantener la huella 0571. No habilitar la entrada del recinto.',
    límites='Vuelo, herrajes, material, espesor de paredes, posición y altura de cancela aproximados. Los ejes OSM se conservan. Ver Fernan/LEEME.md.')
from Castillo.mamposteria import aplicar
for m in [M]:
 m.finish(c)
 if not conjunto:info['malla']=m.export()
 for ob in m.objs:
  if 'Mampostería'in ob.name:aplicar(ob)
# Montaje de control. El tejado se importa como malla propia sin retopologizar.
def cargar(archivo,nombre):
 with bpy.data.libraries.load(str(archivo),link=False)as (src,dst):
  dst.objects=[n for n in src.objects if n.startswith(nombre)]
 for o in dst.objects:
  if o and o.type=='MESH':c.objects.link(o)
if conjunto:
 cargar(b.parents[1]/'Geometria'/'Cubierta571_ensayo.blend','Cubierta571_ensayo')
 cargar(b.parent/'Cruce_ensayo.blend','Cruce_ensayo')
 assert len([o for o in c.objects if o.name.startswith('Cubierta571_ensayo')])==2
piece=read(b/'Pie0571.json')
def suelo_local(mod):
 omit=set(map(tuple,piece['celdas']))if mod else set()
 tabla={};vertices=[];caras=[]
 def ind(q):
  k=tuple(round(t,6)for t in q[:2])
  if k not in tabla:
   tabla[k]=len(vertices);vertices.append(q)
  else:assert abs(vertices[tabla[k]][2]-q[2])<.0001
  return tabla[k]
 def ij(i,j):return ind((j*.5-152.5,152.5-i*.5,suelo[i][j]))
 for i in range(105,207):
  for j in range(202,310):
   if(i,j)in omit:continue
   aa,bb,cc,dd=ij(i,j),ij(i+1,j),ij(i,j+1),ij(i+1,j+1)
   caras.extend([(aa,bb,cc),(cc,bb,dd)])
 if mod:
  vv=[ind(q)for q in piece['vertices']]
  caras.extend([vv[a],vv[b],vv[d]]for a,b,d,t in piece['triangulos'])
 mesh=bpy.data.meshes.new('Pretil y ajuste de cotas'if mod else 'Rejilla inicial de 0,50 m')
 mesh.from_pydata(vertices,[],caras);mesh.update()
 ob=bpy.data.objects.new(mesh.name,mesh);l.objects.link(ob)
 mat=bpy.data.materials.new('Rasante de control');mat.diffuse_color=(.36,.345,.31,1.)
 mesh.materials.append(mat)
 for f in mesh.polygons:f.use_smooth=True
 return ob
antes=suelo_local(False);despues=suelo_local(True)
antes.hide_render=True;antes.hide_set(True)
from mathutils.bvhtree import BVHTree
from mathutils import Vector
tree=BVHTree.FromPolygons([v.co.copy()for v in despues.data.vertices],[p.vertices[:]for p in despues.data.polygons],all_triangles=True)
def hxy(p):return tree.ray_cast(Vector((*p,130)),Vector((0,0,-1)))[0].z
objetivos=[('Alta',9.15,-1.63,(.52,1.12,90.70),24.),('Baja',9.16,3.98,(.75,2.62,89.4),22.),('Giro',15.84,.52,(7.,.024,87.9),24.),('Reves',1.14,-1.44,(8.54,-.61,87.67),22.5),('Aerea',19.,10.,(5.12,1.,87.98),34.0)]
camaras={}
for tag,u,v,obj,f in objetivos:
 eye=xyz(u,v);z=hxy(eye)+(13 if tag=='Aerea'else 1.65)
 cam=camera(s,l,(*eye,z),loc(obj),f);cam.name=tag
 camaras[tag]=cam
info['camaras']={k:dict(o=list(v.location),euler=list(v.rotation_euler),focal=v.data.lens)for k,v in camaras.items()}
s.camera=camaras['Alta']
s.render.threads=2;s.cycles.samples=6;s.cycles.max_bounces=2
s.render.resolution_x=980;s.render.resolution_y=676
s.render.image_settings.file_format='PNG'
if conjunto:
 bpy.ops.wm.save_as_mainfile(filepath=str(b/'Comparacion.blend'),compress=True)
else:
 import hashlib
 info['sha256']=hashlib.sha256((salida/'Fernan12_ensayo.glb').read_bytes()).hexdigest()
 (salida/'mobiliario_fernan12.json').write_text(json.dumps(read(b/'Contorno.json')+read(b/'Puerta.json'),ensure_ascii=False,indent=1))
 (salida/'Fernan12_ensayo.json').write_text(json.dumps(info,ensure_ascii=False,indent=1))
 bpy.ops.wm.save_as_mainfile(filepath=str(salida/'Fernan12_ensayo.blend'),compress=True)
