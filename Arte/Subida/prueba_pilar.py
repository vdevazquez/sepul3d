"""Verificar en Blender el saliente de 0396 en el giro de la calle.
blender -b --factory-startup --python-exit-code 1 --python prueba_pilar.py
"""
from pathlib import Path
import sys,math,bpy,json,subprocess
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from prueba_mallas import a,read,hashf,suelo_juego,meshdata,probe,BVHTree,Vector
camino=R.parents[1]/'PrototipoWeb'
g=read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
A,B=[Vector(p) for p in [g[396][1][0][i] for i in [0,5]]]
u=(B-A).normalized();v=Vector((-u.y,u.x))
poly=[[round(float(k),6) for k in A+i*u+j*v] for i,j in [(-.02,-.205),(.451,-.205),(.451,.01),(-.02,.01)]]
prismas=read(R/'Pilar0396_estudio.json');saved=prismas[0]
assert max(math.dist(x,y) for x,y in zip(poly,saved['puntos']))<.00002
assert abs(suelo_juego([poly[0]])[0]+saved['alto']-saved['Zsuperior'])<.0001
bpy.ops.wm.read_factory_settings(use_empty=True)
glb=R.parent/'Referencias/Salvador_ensayo.glb'
bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
_,_,P,F,mats=meshdata('Salvador_ensayo',False)
# Ocho esquinas exteriores del cuerpo y de la moldura. La interpolación vertical
# entre las cotas 0,28 y 4,451 del modelo bruto asciende hasta los 4,96 m.
from mathutils.kdtree import KDTree
kd=KDTree(len(P))
for i,p in enumerate(P):kd.insert(p,i)
kd.balance()
residuales=[]
for item in prismas:
 for pl in item['puntos'][:2]:
  for z in [item['Zsuperior'],item['Zinferior']]:
   pos=Vector((*pl,z));hit=kd.find(pos)
   residuales.append(round(hit[2],8))
print('Ocho esquinas del GLB',residuales,flush=True)
assert max(residuales)<.0001
templo=BVHTree.FromPolygons(P,F,all_triangles=True);trees={'Salvador':(templo,mats)}
res=dict(error_de_ocho_esquinas_contra_glb_m=residuales,metodo='Comprobación de la pilastra de esquina de la galería. Dos cajas cubren el cuerpo y su moldura. Los cantos exteriores se verifican contra los vértices del GLB. Solo se computa la cercanía cuando Elvira está a menos de 7,5 m de la esquina. La prueba real consulta el catálogo del prototipo sin cambiarlo.',fuentes_sha256={str(k):hashf(R/k) for k in ['Pilar0396_estudio.json','../Referencias/Salvador_ensayo.glb','../../PrototipoWeb/geo.js','../../PrototipoWeb/motor.js','../../PrototipoWeb/contornos.json']})
for mode in ['antes','propuesta','real']:
 q=json.loads(subprocess.check_output(['node',str(R/'prueba_pilar.mjs'),mode]))
 for v in q['escenas']:probe(v,trees)
 q['contactos_camara']=sum(v['cercania_bajo_umbral_fotogramas']['camara'] for v in q['escenas'])
 q['muestras']=sum(v['muestras'] for v in q['escenas'])
 q['sin_terminar']=sum(not v['fin'] for v in q['escenas'])
 q['minimo_camara_m']=min(v['minimos_3d_mallas']['camara']['distancia_m'] for v in q['escenas'] if 'camara' in v['minimos_3d_mallas'])
 q['maximo_paso_camara_m']=max(v['cambio_max_m'] for v in q['escenas'])
 print(mode,q['contactos_camara'],q['muestras'],q['minimo_camara_m'],q['maximo_paso_camara_m'],flush=True)
 res[mode]=q
assert res['real']==res['propuesta' if res['real']['nativo'] else 'antes']
(R/'prueba_pilar.json').write_text(json.dumps(res,ensure_ascii=False,indent=1)+'\n','utf-8')
