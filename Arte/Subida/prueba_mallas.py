"""Reabre la obra en Blender, importa el GLB y compara ambas mallas en metros.
Ejecutar tras actualizar PrototipoWeb. Requiere Node 22 o superior en la ruta.
blender -b --factory-startup --python-exit-code 1 --python prueba_mallas.py
"""
from pathlib import Path
import bpy, bmesh, json, hashlib, subprocess, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
a=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text('utf8'))
def hashf(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
ground=read(a.parent/'Nube/suelo2025.json')
parts=read(a.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
def zsuelo(p):
 u=(152.5-p[1])*2;v=(152.5+p[0])*2;i=int(u);j=int(v);u-=i;v-=j
 if u+v<=1:return (1-u-v)*ground[i][j]+u*ground[i+1][j]+v*ground[i][j+1]
 return (u+v-1)*ground[i+1][j+1]+(1-u)*ground[i][j+1]+(1-v)*ground[i+1][j]
def suelo_juego(puntos):
 # Consultar el propio prototipo, incluidas las roturas trianguladas del terreno.
 js="import {height} from './geo.js';import fs from 'node:fs';process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf-8')).map(height)))"
 xy=[[float(p[0]),float(p[1])] for p in puntos]
 return json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=a.parents[1]/'PrototipoWeb',input=json.dumps(xy).encode('utf-8')))
def meshdata(pre,source):
 details={};elements={};tri=[];points=[];materials=[]
 for obj in bpy.context.scene.objects:
  if obj.type!='MESH' or not obj.name.startswith(pre):continue
  mesh=obj.data;mesh.calc_loop_triangles()
  m=mesh.materials[0].name.split(' · ')[0]
  assert m not in details and mesh.uv_layers and mesh.color_attributes
  M=obj.matrix_world
  world=[M@v.co for v in mesh.vertices]
  assert all(math.isfinite(x) for v in world for x in v)
  nb=len(points)
  F=[tuple(i+nb for i in t.vertices) for t in mesh.loop_triangles];tri.extend(F)
  points.extend(world);materials.extend([m]*len(F))
  details[m]=dict(vertices=len(world),triangulos=len(F),normales=all(math.isfinite(q) for t in mesh.loop_triangles for q in t.normal))
  assert details[m]['normales']
  if source:
   b=bmesh.new();b.from_mesh(mesh)
   details[m]['aristas_no_manifold']=sum(not e.is_manifold for e in b.edges)
   details[m]['caras_sin_area']=sum(f.calc_area()<1.e-10 for f in b.faces)
   b.free()
   assert not details[m]['aristas_no_manifold'] and not details[m]['caras_sin_area']
  elements[m]=world
 return details,elements,points,tri,materials
def dist_to_set(A,B):
 k=KDTree(len(B))
 for i,x in enumerate(B):k.insert(x,i)
 k.balance()
 return max(k.find(x)[2] for x in A)
def contacto(idx,tree,materials):
 outline=[Vector(t) for t in parts[idx][1][0]]
 # Desplazar 5 mm hacia el interior. Sentido por el área firmada del polígono.
 ori=1 if sum(u.x*v.y-v.x*u.y for u,v in zip(outline,outline[1:]+outline[:1]))>0 else -1
 bad=[];n=0;zmin=999;zmax=-999;covered=0;steps=[]
 pts=[]
 for u,v in zip(outline,outline[1:]+outline[:1]):
  L=(v-u).length;m=math.ceil(L/.10)
  inward=ori*Vector((u.y-v.y,v.x-u.x)).normalized()
  for j in range(m):
   pt=(u+(v-u)*((j+.5)/m))+inward*.005
   pts.append(pt)
 for pt,z in zip(pts,suelo_juego(pts)):
   zmin=min(zmin,z);zmax=max(zmax,z)
   # Rayo ascendente desde muy por debajo del suelo, rayo descendente desde encima de los tejados.
   vbot,_,ib,db=tree.ray_cast((pt.x,pt.y,65),(0,0,1),90)
   vtop,_,it,dt=tree.ray_cast((pt.x,pt.y,125),(0,0,-1),90)
   n+=1
   if vbot is None or vtop is None:
    bad.append((round(pt.x,4),round(pt.y,4),'sin corte'));continue
   if vbot.z<=z+.001 and vtop.z>z:covered+=1
   else:bad.append([round(q,3) for q in (pt.x,pt.y,z,vbot.z,vtop.z)])
   steps.append(z-vbot.z)
 return dict(n=n,con_cortes_encima_y_debajo=covered,sin_corte_de_suelo=len(bad),z_local_suelo_m=[round(zmin,4),round(zmax,4)],penetracion_vertical_min_max_m=[round(min(steps),4),round(max(steps),4)],ejemplos_excepciones=bad[:4],tratamiento='Vano visual de estudio. Mantener colisión original.' if idx==534 else 'Contorno de cuerpo cerrado, medición 5 mm dentro de la huella.')
def verify(name):
 pre=name+'_ensayo'
 cfg=read(a/(pre+'.json'));blend=a/(pre+'.blend');glb=a/(pre+'.glb')
 bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False)
 org,orig,_,_,_=meshdata(pre,True)
 cameras=[]
 arr=[o for o in bpy.context.scene.objects if o.type=='CAMERA']
 for o,z in zip(arr,suelo_juego([o.location for o in arr])):
   h=o.location.z-z
   assert abs(h-1.65)<.0001
   cameras.append(dict(nombre=o.name,xy=[round(q,4) for q in o.location[:2]],altura_m=round(h,6),focal_mm=round(o.data.lens,2)))
 assert len(org)==cfg['malla']['primitivas']
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
 imp,new,P,F,materials=meshdata(pre,False)
 assert sorted(org)==sorted(imp),(org,imp)
 assert len(F)==cfg['malla']['triangulos']
 residual={}
 for k in org:
  assert org[k]['triangulos']==imp[k]['triangulos']
  residual[k]=max(dist_to_set(orig[k],new[k]),dist_to_set(new[k],orig[k]))
  assert residual[k]<.0001,(k,residual[k])
 tree=BVHTree.FromPolygons(P,F,all_triangles=True)
 outline={i:contacto(i,tree,materials) for i in cfg['sustituye_visual']}
 info=dict(sha256_blend=hashf(blend),sha256_glb=hashf(glb),capas=org,vertices_glb=sum(v['vertices'] for v in imp.values()),triangulos_glb=len(F),max_distancia_bidireccional_vertices_m=residual,camaras_blender=cameras,cortes=outline)
 print(pre,'cortes de suelo',[(i,x['sin_corte_de_suelo']) for i,x in outline.items()],flush=True)
 return info,(tree,materials)
def probe(r,trees):
 mins={};counts={};cover={}
 def put(k,gap,s,p,m,n):
  if k not in mins or mins[k]['distancia_m']>gap:mins[k]=dict(distancia_m=gap,pk_m=s,superficie=n,material=m,posicion_m=[round(v,5) for v in p])
 def check(name,p,s,threshold):
  best=mins[name]['distancia_m'] if name in mins else 8
  hit=False
  for n,(tree,materials) in trees.items():
   pos,nor,j,d=tree.find_nearest(p,max(best+.001,threshold+.001))
   if j is None:continue
   put(name,d,s,p,materials[j],n);best=min(best,d)
   if d<threshold:hit=True
  return hit
 def ray(u,v):
  diff=v-u
  if diff.length<.0001:return None
  for n,(tree,materials) in trees.items():
   h,_,j,dist=tree.ray_cast(u,diff.normalized(),diff.length)
   if h:return n,materials[j]
  return None
 for s,x,y,z,X,Y,Z,yaw,pitch in r.pop('rows'):
  q=Vector((X,Y,Z));eyes=Vector((x,y,z+1.65));torso=Vector((x,y,z+1.38))
  tests={'camara':check('camara',q,s,.12),'ojos':check('ojos',eyes,s,.12)}
  tests['cuerpo']=any(check('cuerpo',Vector((x,y,z+h)),s,.275) for h in (.28,.55,.80,1.05,1.30,1.47))
  for k,hit in tests.items():counts[k]=counts.get(k,0)+int(hit)
  for tag,src,dest in [('camara_a_torso',q,torso),('camara_a_ojos',q,eyes)]:
   hit=ray(src,dest)
   if hit:
    key='/'.join(hit);cover.setdefault(tag,{}).setdefault(key,[]).append(s)
 r['minimos_3d_mallas']=mins
 r['cercania_bajo_umbral_fotogramas']=counts
 r['oclusion_por_mallas']={t:{u:dict(n=len(v),pk_min_m=min(v),pk_max_m=max(v)) for u,v in c.items()} for t,c in cover.items()}
 print('cámara / cuerpo / ojos',counts,r['oclusion_por_mallas'],flush=True)
if __name__=='__main__':
 result=dict(blender=bpy.app.version_string,metodo='Apertura de cada BLEND y GLB. Comparación de conjuntos de vértices por material en ambas direcciones tras transformar a coordenadas de mundo. Corte vertical cada 10 cm a 5 mm dentro del borde. El corte solo comprueba envolvente. Cámara del recorrido a cada paso de simulación. Distancias mínimas en 3D a los tres GLB mediante BVH. Umbral de cámara y ojos 12 cm. Eje del avatar muestreado a 28, 55, 80, 105, 130 y 147 cm, radio 27,5 cm. La prueba cubre la ruta guiada y estos tres conjuntos. El muestreo no equivale a una cápsula barrida en todos los trayectos.',aviso='Las alturas son locales. Sumar 900 m para obtener la cota. Una superposición XY puede quedar por debajo de la cámara. El tiempo Node mide el bucle y el registro en CPU. No mide la GPU ni es una tasa de render.',mallas={})
 trees={}
 for name in ['Codo','Teatro','Fernan']:result['mallas'][name],trees[name]=verify(name)
 game=json.loads(subprocess.check_output(['node',str(a/'recorrido.mjs')]))
 result['juego']=game
 for name,r in game['rutas'].items():
  print('Prueba',name,flush=True);probe(r,trees)
 enlace=json.loads(subprocess.check_output(['node',str(a/'recorrido.mjs'),'--enlace']))
 result['enlace']=enlace
 for name,r in enlace['rutas'].items():
  print('Prueba de enlace',name,flush=True);probe(r,trees)
 # Grabar incluso si surge un problema, de manera que la causa se pueda estudiar.
 controles={
  'misma_version_en_los_dos_ejes':game['sha']==enlace['sha'],
  'ocho_trayectos':len(game['rutas'])==len(enlace['rutas'])==4,
 }
 catalogo={o['archivo']:o['sha256'] for o in read(a.parents[1]/'PrototipoWeb/geometria.json')}
 for nombre,contenido in result['mallas'].items():
  controles['catalogo_'+nombre]=catalogo.get(nombre+'_ensayo.glb')==contenido['sha256_glb']
 for grupo in ('juego','enlace'):
  for clave,r in result[grupo]['rutas'].items():
   controles[grupo+'_'+clave]=bool(r['resultado'].startswith('Fin') and r['frames']>0 and not (
    r['toques_avatar'] or r['toques_camara_con_cota'] or
    any(r['cercania_bajo_umbral_fotogramas'].values()) or r['oclusion_por_mallas']))
 result['comprobaciones']=controles
 (a/'prueba_mallas.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
 assert all(controles.values()),[clave for clave,ok in controles.items() if not ok]
