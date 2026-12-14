"""Compara B con las cámaras fijas del montaje sin modificar el .blend."""
import os,sys
from pathlib import Path
import bpy,json,hashlib,runpy
here=Path(__file__).parent.resolve()
clave=os.environ.get('REVISION_RELOJ','E')
assert clave in ('B','C','D','E')
study=here/{'B':'Variante','C':'Perfil','D':'Trenza','E':'Corona'}[clave]
model=study/('Reloj_'+clave+'.blend')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
bpy.context.view_layer.update()
tags=('Metal','Piedra','Madera')
pares={k:next(o for o in s.objects if o.name=='Ensayo · Castillo_ensayo · '+k)for k in tags}
with bpy.data.libraries.load(str(model),link=False)as (lista,anadir):
    anadir.objects=['Castillo_ensayo · '+k for k in tags]
for t,o in zip(tags,anadir.objects):
    antiguo=pares[t]
    assert (o.location-antiguo.location).length<1.e-5
    assert o.scale==antiguo.scale
    antiguo.data=o.data
bpy.context.view_layer.update()
os.environ['VISTAS_RELOJ']=str(study/'Vistas')
os.environ['MALLA_RELOJ']=clave
runpy.run_path(str(here/'ver.py'))
