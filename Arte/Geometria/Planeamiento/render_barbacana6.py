"""Par de vistas de validación a 1,65 m con la misma luz y la misma lente."""
from pathlib import Path
import bpy,json,sys
from mathutils import Vector

sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
g=out.parent
m=json.loads((out/'Barbacana6.json').read_text(encoding='utf-8'))
r=m['detalle_F0813']
ua,ub=map(Vector,r['origen_abscisas_desde_hacia_m'])
n=Vector(r['normal_exterior'])
t=(ub-ua).normalized()
p=ua+t*3.92+n*5.17
soil=json.loads((g.parent/'Nube'/'suelo2025.json').read_text(encoding='utf-8'))
i,j=(152.5-p.y)*2,(152.5+p.x)*2
a,b=int(i),int(j)
u,v=i-a,j-b
z=(1-u-v)*soil[a][b]+u*soil[a+1][b]+v*soil[a][b+1] if u+v<=1 else (u+v-1)*soil[a+1][b+1]+(1-u)*soil[a][b+1]+(1-v)*soil[a+1][b]
eye=Vector((*p,z+1.65))
look=Vector((*(ua+t*3.92),eye.z))
def rounded(x):
    return [round(float(v),6) for v in x]
for tag,path in [('A',g/'Barbacana'/'Control.blend'),('B',out/'Barbacana6.blend')]:
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    s=bpy.context.scene
    s.camera.location=eye
    s.camera.rotation_euler=(look-eye).to_track_quat('-Z','Y').to_euler()
    s.camera.data.lens=19.8
    s.camera.data.shift_y=.102
    s.render.resolution_x=1120
    s.render.resolution_y=700
    s.render.resolution_percentage=100
    s.render.engine='CYCLES'
    s.render.threads_mode='FIXED'
    s.render.threads=2
    s.cycles.seed=813
    s.cycles.max_bounces=2
    s.cycles.use_denoising=False
    s.cycles.samples=14
    s.render.filepath=str(out/'Capturas'/('B6_'+tag+'.png'))
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    hits=[]
    for uu in (1.65,3.96,6.04):
        target=Vector((*(ua+t*uu),77.69))
        ok,hit,normal,idx,o,_=s.ray_cast(deps,eye,(target-eye).normalized(),distance=7)
        assert ok
        hits.append({'abscisa_punteria_m':uu,'objeto':o.name,'punto_m':rounded(hit),'relieve_m':round((hit.xy-ua).dot(n),5)})
    record={'ojo_m':rounded(eye),'objetivo_m':rounded(look),'altura_sobre_rasante_m':1.65,'focal_mm':19.8,'desplazamiento_y':.102,'resolucion':[1120,700],'muestras':14,'rayos':hits}
    if tag=='A':prev=record
    else:
        assert prev['rayos'][:2]==hits[:2]
        assert prev['rayos'][2]['objeto'].endswith('Piedra') and hits[2]['objeto'].endswith('Madera')
        (out/'Control_camara_B6.json').write_text(json.dumps({'A':prev,'B':record},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    bpy.ops.render.render(write_still=True)
