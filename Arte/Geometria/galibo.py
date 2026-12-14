"""Verificar la envolvente rectangular de laboratorio contra el GLB importado en Blender."""
from pathlib import Path
import bpy,json,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'Azogue_ensayo.glb'))
pts=[];faces=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    ix=len(pts)
    pts.extend(o.matrix_world@v.co for v in o.data.vertices)
    faces.extend([ix+k for k in f.vertices] for f in o.data.polygons)
tree=BVHTree.FromPolygons(pts,faces)
A=Vector((5.81,73.61,0));B=Vector((-3.83,76.62,0))
d=(B-A).normalized();normal=Vector((-d.y,d.x,0));up=Vector((0,0,1))
hits=[]
for i in range(-105,106):
    p=A+normal*(1.13+i/100)+up*78.5
    R=tree.ray_cast(p,d,(B-A).length)
    if R[0]:hits.append([i,'eje',list(R[0])])
    R=tree.ray_cast(p+up*1.98,d,(B-A).length)
    if R[0]:hits.append([i,'dintel',list(R[0])])
heights=[]
for i in range(-21,22):
    for k in range(1,202):
        p=A+normal*(1.13+i/20)+d*(k/20)+up*77
        R=tree.ray_cast(p,up,12)
        if R[0]:heights.append(R[0].z)
print('obstáculos',len(hits),hits[:5],'Z mín',min(heights),'muestreadas',len(heights))
report={'rayos_horizontales':422,'rayos_verticales':43*201,'rayos_verticales_con_choque':len(heights),'z_min_m':round(min(heights),6),'z_objetivo_m':80.48,'obstaculos_horizontales':len(hits),'holgura_minima_m':round(min(heights)-80.48,6),'aviso':'Solo respecto de la envolvente de ensayo de 2,10 m. Sin mediciones reales del gálibo.'}
(root/'galibo_ensayo.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
assert not hits and min(heights)>=80.480
