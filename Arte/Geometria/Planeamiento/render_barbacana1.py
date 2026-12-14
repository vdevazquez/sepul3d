"""Revisión C54 dentro del montaje de ensayo. El archivo abierto no se guarda."""
from pathlib import Path
import bpy, hashlib, json
from mathutils import Vector

out=Path(__file__).parent.resolve()
geom=out.parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
info=json.loads((out/'Barbacana1.json').read_text(encoding='utf-8'))
r=info['detalle_F0538']
a,b=map(Vector,r['origen_abscisas_desde_hacia_m'])
n=Vector(r['normal_exterior'])
t=(b-a).normalized()
z0=r['cota_base_m']
s=next(w for w in bpy.data.scenes if w.name.startswith('03 ·'))
bpy.context.window.scene=s
s.camera=next(c for c in s.objects if c.name.startswith('C54 ·'))
s.render.resolution_x,s.render.resolution_y=1440,900
s.render.resolution_percentage=65
s.render.threads_mode='FIXED'
s.render.threads=2
s.cycles.samples=9
s.cycles.seed=538
eye=s.camera.location
old=[q for q in s.objects if q.name.startswith('Ensayo · Barbacana_ensayo')]
assert len(old)==6
assert sha(out/'Barbacana1.glb')==info['sha256_variante']
report={'camera':'C54','ojo_m':list(eye),'lente_mm':s.camera.data.lens,'resolucion_px':[936,585],
        'aviso':'Solo se sustituye el lote de Barbacana. No se introducen nuevos accesos, cambios de rasante ni de colisión.'}
for key in ['A','B']:
    for q in old:bpy.data.objects.remove(q,do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    src=geom/'Barbacana'/'Control.glb' if key=='A' else out/'Barbacana1.glb'
    bpy.ops.import_scene.gltf(filepath=str(src))
    old=list(bpy.context.selected_objects)
    assert len(old)==6
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    hits=[]
    for u,h in [(.29,.98),(.932,.718),(.927,1.036),(.981,.438),(2.064,.5),(.3,2.4),(2.77,2.4)]:
        target=Vector((*(a+t*u),z0+h))
        o=target+Vector((*n,0))
        ok,hit,normal,idx,obj,_=s.ray_cast(deps,o,(target-o).normalized(),distance=1.5)
        assert ok
        hits.append([u,h,obj.name.split(' · ')[-1].split('.')[0],round((hit.xy-a).dot(n),5)])
    rel='Capturas/B1_'+key+'.png'
    s.render.filepath=str(out/rel)
    bpy.ops.render.render(write_still=True)
    report[key]={'control_ortogonal_u_h_m_material_relieve_m':hits,'sha256_png':sha(out/rel)}
A,B=[report[k]['control_ortogonal_u_h_m_material_relieve_m']for k in 'AB']
assert A[0]==B[0] and A[-1]==B[-1]
assert B[1][3]>.13 and .073<B[2][3]<.075 and abs(B[3][3]-.068)<.0001 and abs(B[4][3]-.145)<.0001
(out/'Control_camara_B1.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
