"""Ejes de cámara del tramo alto, con y sin los doselados de hojas de Blender.
No altera la escena guardada. Las mallas son rectángulos enmascarados en el sombreado.
"""
import bpy,json,hashlib
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
G=D.parents[1]
def leer(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
s=next(o for o in bpy.data.scenes if o.name.startswith('03 ·'))
bpy.context.window.scene=s
camaras=leer(G/'Opticas.json')
prueba=leer(D/'Control.json')['vistas']
salida={'sha256':{f:sha(G/f)for f in ['Opticas.json','control_glb.json','control_terreno.json','control_ramaje.json','control_ramaje_margen.json','Portales/Revision/Control.json']},
        'criterio':'Primer impacto de malla de Blender, sin evaluar salida alfa. Se ocultan temporalmente Follaje y Relleno de ambas copas y se conserva la madera. Se repite el rayo sobre la escena y se restauran los estados. Las distancias son geométricas.',
        'camaras':{}}
hojas=[o for o in s.objects if o.name.startswith(('Ramaje · ','Ramaje Margen · ')) and o.name.endswith(('Follaje','Relleno'))]
assert len(hojas)==4 and not any(o.hide_get()for o in hojas)
salida['omitidas']=[o.name for o in hojas]
def rayos(modo):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    for k in ('C105','C106','C107'):
        ojo=Vector(camaras[k]['xyz']);frente=Vector(camaras[k]['frente']).normalized()
        ok,p,n,i,o,m=s.ray_cast(deps,ojo,frente,distance=300)
        assert ok
        d={'objeto':o.name,'indice':i,'impacto_m':list(p),'distancia_m':(p-ojo).length}
        if modo=='completo':
            previo=prueba[k]['vigente']['centro']
            assert o.name==previo['objeto']and abs(d['distancia_m']-previo['distancia_m'])<.0002
        if o in hojas:
            pol=o.data.polygons[i]
            assert len(pol.vertices)==3
            uv=o.data.uv_layers.active.data
            d['vertices_xyz_m']=[list(m@o.data.vertices[j].co)for j in pol.vertices]
            d['uv_blender']=[list(uv[j].uv)for j in pol.loop_indices]
        salida['camaras'].setdefault(k,{})[modo]=d
        print(k,modo,d)
try:
    rayos('completo')
    for o in hojas:o.hide_set(True)
    rayos('sin_hojas')
finally:
    for o in hojas:o.hide_set(False)
    bpy.context.view_layer.update()
(D/'Frondas.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
