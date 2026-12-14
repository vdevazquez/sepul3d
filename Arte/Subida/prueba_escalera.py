"""Revisión de los dos fragmentos aislados de Trigo 3 en Blender 4.3.
Comprueba que los archivos de estudio reproducen sus hipótesis, sin certificar la calle real.
blender -b --factory-startup --python-exit-code 1 --python prueba_escalera.py
"""
from pathlib import Path
import bpy,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from prueba_mallas import meshdata,dist_to_set,hashf,read
d=read(p/'control_escalera.json');cat=read(p.parents[1]/'PrototipoWeb/geometria.json')
a=Vector(d['fachada']['origen']);u=Vector(d['fachada']['direccion_s']);v=Vector(d['fachada']['direccion_e']);eta=d['orientacion']['factor']
def xy(s,e):return a+(s-eta*e)*u+e*v
def revisar(ver):
 pre='Escalera_'+ver+'_estudio';cfg=read(p/(pre+'.json'));blend=p/(pre+'.blend');glb=p/(pre+'.glb')
 assert cfg['fuera_del_juego'] and cfg['excluir_de_navegacion'] and cfg['datos']==d['banda_inferior']['alternativa_'+ver.lower()]
 assert not any(q['archivo']==glb.name or q['sha256']==hashf(glb) for q in cat)
 bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False)
 details,src,_,_,_=meshdata(pre,True)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
 detail,fwd,vertices,tri,mats=meshdata(pre,False)
 assert sorted(src)==sorted(fwd)==['Metal','Piedra'] and len(tri)==cfg['malla']['triangulos']
 residual={k:max(dist_to_set(src[k],fwd[k]),dist_to_set(fwd[k],src[k])) for k in src}
 assert max(residual.values())<.0001
 trees={k:BVHTree.FromPolygons(vertices,[t for t,m in zip(tri,mats) if k==m],all_triangles=True) for k in src}
 data=cfg['datos'];edges=[.7,*data['bordes_intermedios_m'],2.7];heights=data['cotas_locales_m']
 def down(s,e):
  pos=xy(s,e)
  point,_,_,_=trees['Piedra'].ray_cast((pos.x,pos.y,82.),(0,0,-1),4.)
  assert point is not None
  return point.z
 # Los extremos de cada grupo se comprueban a 1 mm del borde. Las caras de corte quedan excluidas.
 delta=[abs(down(start+.001+(end-start-.002)*i/14,.075+2.235*j/14)-z)
        for start,end,z in zip(edges,edges[1:],heights) for i in range(15) for j in range(15)]
 assert len(delta)==900 and max(delta)<.0001
 contacts=[]
 for s in [.853,2.112]:
  pos=xy(s,1.41);z=down(s,1.41)
  pt,_,_,_=trees['Metal'].ray_cast((pos.x,pos.y,78.),(0,0,1),4.)
  assert pt and abs(pt.z-z)<.0001
  contacts.append(round(pt.z-z,7))
 return dict(sha_blend=hashf(blend),sha_glb=hashf(glb),excluido_del_catalogo=True,capas=details,triangulos_glb=len(tri),error_maximo_entre_vertices_m=residual,rayos_en_piedra=len(delta),error_maximo_piedra_hipotesis_m=round(max(delta),7),apoyos_metal_menos_piedra_m=contacts)
out=dict(blender=bpy.app.version_string,via_osm=292662910,metodo='Apertura de cada BLEND y reimportación de su GLB por separado. Distancia bidireccional de vértices por material. Rayos verticales en la piedra y en la base de las dos pletinas. Comprobación de exclusión del catálogo web por nombre y suma SHA-256.',limite='Estos controles relacionan los archivos de estudio entre sí. Las alturas y posición del tubo siguen sin medida de campo.',control_sha256=hashf(p/'control_escalera.json'),estudios={v:revisar(v) for v in ['A','B']})
(p/'prueba_escalera.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf8')
