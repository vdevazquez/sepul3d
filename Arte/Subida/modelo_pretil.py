"""Pretil sur de El Salvador, con el giro de la Subida.
RENDER=1 MUESTRAS=9 PORCENTAJE=65 blender -b --factory-startup --python-exit-code 1 --python modelo_pretil.py
En el archivo de trabajo se conservan terreno y cámaras. La iglesia se añade solo al render de contexto.
"""
from pathlib import Path
import sys,hashlib
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=aqui
from taller import *
reg=read(aqui/'control_pretil.json');obs=read(aqui/'medicion_pretil.json');mesh=read(aqui/'PiePretil.json')
assert hashlib.sha256((aqui/'PiePretil.json').read_bytes()).hexdigest()==reg['sha256_malla']
assert hashlib.sha256((aqui/'medicion_pretil.json').read_bytes()).hexdigest()==reg['sha256_medicion']
ret=reg['retorno'];P=Vector(obs['P']);T=Vector(obs['T']);N=Vector(obs['N'])
hin=ret['coronacion']['coef'];top=obs['perfiles']['coronacion']['ajuste'];origin=ret['desde_s'];centre=ret['centro_e_m'];half=reg['anchura_ensayo']*.5;end=reg['longitud_ensayo']
s,c,l=setup('Subida El Salvador · pretil al pie de la galería meridional')
s.render.resolution_x=1440;s.render.resolution_y=904
s['créditos_LiDAR']=reg['credito']
def xy(at,e=0):
 return P+at*T+(centre+min(0.,at)*ret['coef_desvio']+e)*N
def crest(at):
 if at<0:return hin[0]+at*(hin[1]+at*hin[2])
 return top['z'][0]+at*(top['z'][1]-top['z'][0])/end
def vector(at,e,z):return Vector((*xy(at,e),z))
def transform(p):
 at,e,z=p
 return vector(at,e,crest(at)+z)
# Fundir las dos piezas de control con la misma diagonal de la malla regular. Solo se exporta el pretil.
def terreno():
 grid=read(aqui.parent/'Nube'/'suelo2025.json')
 patches=[mesh,read(aqui/'Desembarco.json')]
 taken={tuple(i) for t in patches for i in t['celdas']}
 assert len(taken)==sum(len(t['celdas']) for t in patches)
 pts=[];idx={};faces=[]
 def add(p):
  key=tuple(p[:2])
  if key in idx:
   assert abs(pts[idx[key]][2]-p[2])<.00005
  else:idx[key]=len(pts);pts.append(p)
  return idx[key]
 for t in patches:
  ids=[add(p) for p in t['vertices']]
  for a,b,c,_ in t['triangulos']:faces.append((ids[a],ids[b],ids[c]))
 def row(i,j):return add([j*.5-152.5,152.5-i*.5,grid[i][j]])
 for i in range(145,296):
  for j in range(46,233):
   if (i,j) in taken:continue
   a,b,c,d=row(i,j),row(i+1,j),row(i+1,j+1),row(i,j+1)
   faces.extend([(a,b,d),(b,c,d)])
 geom=bpy.data.meshes.new('Rasante de 2025 y dos piezas locales')
 geom.from_pydata(pts,[],faces);geom.update()
 o=bpy.data.objects.new(geom.name,geom);l.objects.link(o)
 material=bpy.data.materials.new('Soporte mate de inspección')
 material.use_nodes=True;material.diffuse_color=col('b3ac9b')
 bs=material.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=col('b3ac9b');bs.inputs['Roughness'].default_value=.95
 geom.materials.append(material)
 for f in geom.polygons:f.use_smooth=True
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromPolygons(pts,faces,all_triangles=True)
 def f(v):
  p=tree.ray_cast(Vector((*v,150)),Vector((0,0,-1)),80)[0]
  assert p is not None
  return p.z
 return f
suelo=terreno()
name='Pretil_ensayo'
M=Model(name,(-76.,39.,108.),'Retorno de 2,49 m y línea de 32,23 m. El Salvador, al sur de la parte 0396. PNOA 2025, Catastro CP 40227, control de hechos en vista exterior de 13/04/2015. Materiales, juntas y espesor de interpretación. Ver Arte/Subida/Pretil.md.')
M.map=transform;r=M.r
def tint(color,a=.91,b=1.09):return scale(col(color),r.uniform(a,b))
def soporte(at,e):return suelo(xy(at,e))-crest(at)
# Los volúmenes descienden por debajo de ambos niveles apoyados. Las juntas de la textura de piedra
# son de prueba. El grosor del remate, sus cortes y la modulación no se deducen del número de ecos.
joint=col('817568');under=col('8f826e')
def core(s0,s1):
 def section(at):
  foot=min(soporte(at,x) for x in (-.201,0,.201))-.18
  return [(at,-.200,foot),(at,.200,foot),(at,.200,-.099),(at,-.200,-.099)]
 M.prism(section(s0),section(s1),joint)
def slab(s0,s1):
 def section(at):
  return [(at,-half+.014,-.124),(at,half-.013,-.124),(at,half,-.097),(at,half,-.021),(at,half-.023,-.003),(at,.005,.008),(at,-half+.040,-.010),(at,-half,-.043),(at,-half,-.107)]
 M.prism(section(s0),section(s1),tint('b7ad9c',.84,1.08))
def list_edges(lo,hi,low,high):
 span=lo
 while span<hi-.000001:
  stop=min(hi,span+r.uniform(low,high))
  if hi-stop<low*.64:stop=hi
  yield span,stop
  span=stop
def stone(a,b,base,up,e,f):
 texture=r.choice(['b7a283','a59376','b39f82','9a866d','baa588','988975','b4a48b','aa977c','c3b293'])
 X=.005;Y=.006;dx=min((b-a)*.15,.036);dz=min((up-base)*.12,.025)
 # Esquinas muy levemente desplazadas. Las piezas quedan cerradas bajo el mortero.
 M.plate([(a+dx,base+Y),(b-X,base+dz),(b-X,up-Y),(a+dx,up-Y),(a+X,up-dz),(a+X,base+dz)],min(e,f),max(e,f),tint(texture))
for lo,hi in [(origin,0.),(0.,end)]:
 for a,b in list_edges(lo,hi,.57,.97):
  core(a,b);slab(a+.002,b-.002)
 for side in (-1,1):
  z=-.119
  while z> -1.87:
   row=r.uniform(.175,.242)
   for a,b in list_edges(lo,hi,.268,.61):
    if min(soporte(u,side*.206) for u in (a,(a+b)*.5,b))>z+.008:continue
    stone(a,b,z-row,z,side*.186,side*r.uniform(.205,.221))
   z-=row
# Cámaras a 1,65 m con objetivo comprobable sobre el terreno de ensayo.
def vista(title,plano,target,lens):
 z=suelo(plano)
 cam=camera(s,l,(*plano,z+1.65),target,lens)
 cam.name=title+' · 1,65 m';return cam
cams=[
 ('Pretil_abside',vista('El ábside desde los últimos metros',(-57.40,36.49),(-70.70,48.38,112.68),15)),
 ('Pretil_llegada',vista('Remate de la subida y portal',(-56.50,36.09),(-70.34,46.6,111.26),21)),
 ('Pretil_cuesta',vista('Desde el último tramo de la Subida',(-55.63,36.69),vector(-.15,.06,108.98),19)),
 ('Pretil_bajo',vista('Camino bajo hacia el pórtico',xy(.32,1.92),vector(11.25,0,109.04),23)),
 ('Pretil_alto',vista('Paso entre el pórtico y el pretil',xy(28.9,-1.03),vector(20.,-.63,109.42),21)),
 ('Pretil_giro',vista('Encuentro de los dos pavimentos',xy(4.05,-2.14),vector(-.36,0,107.88),25))]
s.camera=cams[0][1]
info=dict(proyecto='Subida El Salvador · pretil del pórtico meridional',sustituye_visual=[],sobre_parte=[],mobiliario='mobiliario_pretil.json',control='control_pretil.json',suelo='PiePretil.json',descripcion='Geometría exenta junto a 0396. El terreno de 2025 y el desembarco se incluyen como contexto de inspección en Blender. El GLB contiene solo el pretil.',apoyos=dict(coronacion=100,retorno=8,longitud_recta_m=end,longitud_retorno_m=ret['longitud_m']),provisional='Sección, anchura, perfiles de las juntas y cortes de los extremos. Ausencia de levantamiento de los bordes. Los peldaños del acceso a la galería y de la Subida permanecen sin restituir.',escala_m=1,lectura_pie_camara_m=1.65,creditos=reg['credito'])
render=os.environ.pop('RENDER','')
if os.getenv('SOLO_RENDER'):M.finish(c)
else:write(s,M,info)
if render:
 # El templo de Arte/Referencias se importa temporalmente tras guardar el BLEND y el GLB.
 # No se incluye en el modelo ni en la colisión del pretil.
 bpy.ops.import_scene.gltf(filepath=str(aqui.parent/'Referencias'/'Salvador_ensayo.glb'))
 s.cycles.samples=int(os.getenv("MUESTRAS",7));s.render.resolution_percentage=int(os.getenv("PORCENTAJE",65))
 s.cycles.use_denoising=False
 for nm,cam in cams:
  if os.getenv('TOMAS') and nm not in os.getenv('TOMAS').split(','):continue
  s.camera=cam;s.render.filepath=str(aqui/'Capturas'/(nm+'.png'))
  bpy.ops.render.render(write_still=True)
