"""Reproduce en Blender una selección de rayos de las capturas web a 1344 × 756."""
import bpy,sys,math,csv,json,hashlib
from pathlib import Path
from mathutils import Vector
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
land=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
sites={k['id']:k for k in read(root.parents[1]/'PrototipoWeb/vistas.json')}
Q={'C08':[(1286,249),(1286,286),(1287,406),(1287,533),(1289,591),(914,386),(750,430),(571,352),(425,380),(441,441),(378,458),(356,425)],
   'C23':[(572,228),(644,544),(614,461),(382,450),(703,436),(907,423),(930,451),(951,452)],
   'C06':[(771,394),(746,453),(710,460),(690,486),(862,464)]}
def approx(v):return [round(float(x),5)for x in v]
def probe(eye,ray):
    ok,pt,n,index,o,_=s.ray_cast(deps,eye,ray,distance=280)
    if not ok:return None
    d={'objeto':o.name,'punto':approx(pt),'normal':approx(n),'distancia_m':round((pt-eye).length,5)}
    if o==land:
        face=o.data.polygons[index]
        d['material']=o.material_slots[face.material_index].name
        d['vertices']=[approx(o.data.vertices[i].co) for i in face.vertices]
    return d
report={}
for key,test in Q.items():
    view=sites[key]
    x,y=view['p']
    ok,p,_,_=land.ray_cast(Vector((x,y,180)),Vector((0,0,-1)),distance=220)
    assert ok
    center=Vector((x,y,p.z+1.65))
    direction=(Vector(view['objetivo'])-center).normalized()
    right=direction.cross(Vector((0,0,1))).normalized()
    up=right.cross(direction)
    focal=view['focal']*1344./36.
    rows=[]
    for u,v in test:
        ray=(direction+right*((u+.5-672)/focal)-up*((v+.5-378)/focal)).normalized()
        r=probe(center,ray)
        rows.append(dict(pixel=[u,v],impacto=r))
        print(key,u,v,r)
    report[key]={'ojo_local':approx(center),'direccion_unitaria':approx(direction),'resultados':rows}
report['aviso']='Ensayo de reproyección de 1344 × 756 píxeles desde el ojo de juego a 1,65 m con sensor horizontal de 36 mm. El registro corresponde al montaje de Blender, sin personajes ni efectos.'
report['suelo_sha256']=hashlib.sha256((root.parent/'Nube'/'suelo2025.json').read_bytes()).hexdigest()
report['borde_sha256']=hashlib.sha256((root.parent/'Nube'/'Borde.json').read_bytes()).hexdigest()
name=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'rayos_barbacana'
(root/(name+'.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
