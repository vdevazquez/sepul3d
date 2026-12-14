"""Control independiente en la escena 03. Recupera suelo en las tres XY y coteja el GLB vigente."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
import bpy
from mathutils import Vector
aqui=Path(__file__).resolve().parent
G=aqui.parents[1]
def leer(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
archivo=aqui.parent/'control_camaras.json'
ref=leer(archivo)['camaras']
s=next(s for s in bpy.data.scenes if s.name.startswith('03 ·'))
bpy.context.window.scene=s;bpy.context.view_layer.update()
suelo=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
p={k:sha(G/k)for k in ('Castillo/control_camaras.json','control_terreno.json')}
p.update({k:sha(G/k)for k in ('Castillo_ensayo.glb','control_glb.json')})
assert p['Castillo_ensayo.glb']==leer(G/'control_glb.json')['Castillo']['sha256_glb']
anterior=leer(aqui/'Anterior/Ojos_G.json')
assert sha(aqui/'Ojos.json')==sha(aqui/'Anterior/Ojos_G.json')
assert anterior['control']['control_terreno.json']==sha(aqui/'Anterior/Terreno_G.json')
p.update({'Castillo/Mirada/Anterior/Ojos_G.json':sha(aqui/'Anterior/Ojos_G.json'),'Castillo/Mirada/Anterior/Terreno_G.json':sha(aqui/'Anterior/Terreno_G.json')})
r={'escena':s.name,'control':p,'origen_etrs89_utm30_y_cota_m':[437250,4572050,900],'ojos':{}}
deps=bpy.context.evaluated_depsgraph_get()
for fecha,q in zip(['2016','2018','2025'],ref):
    x,y,z=q['pose_foco_descentrado'][:3]
    ok,g,_,_=suelo.ray_cast(Vector((x,y,160)),Vector((0,0,-1)),distance=230)
    assert ok
    ini=Vector((x,y,g.z+1.65))
    ok,l,_,_,o,_=s.ray_cast(deps,ini,Vector((0,0,-1)),distance=2)
    assert ok
    b={'x':x,'y':y,'z_suelo_m':g.z,'z_ojo_m':g.z+1.65,'delta_altura_m':g.z+1.65-z,'altura_ajuste_foto_m':z-g.z,'apoyo_visible':o.name,'delta_dibujo_m':l.z-g.z}
    origen=anterior['ojos'][fecha]
    for k in ('x','y','z_suelo_m','z_ojo_m','altura_ajuste_foto_m','delta_dibujo_m'):
        assert abs(b[k]-origen[k])<.000015,(fecha,k,b[k],origen[k])
    assert b['apoyo_visible']==origen['apoyo_visible']
    r['ojos'][fecha]=b
    print(fecha,b)
r['nota']='La altura del ojo usa suelo físico de 03, independiente de la lámina gráfica del firme. El valor Z se expresa en metros sobre 900.'
(aqui/'Ojos_actuales.json').write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n')
