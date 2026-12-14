"""Extraer vistas de una copia de la prueba sin tocar la utilizada para el juego."""
from pathlib import Path
import bpy,json,hashlib,os,sys
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=R/'Poniente_cierre.blend';datos=json.loads((R/'Prueba_poniente.json').read_bytes())
assert sha(p)==datos['blender']['sha256']
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
s=bpy.context.scene
camaras={str(o['id']):o for o in s.objects if o.type=='CAMERA' and 'id'in o}
grupos=[g for g in s.collection.children if g.name[:2]in ('06','07','08')]
assert len(grupos)==5 and len(camaras)==3
s.render.threads_mode='FIXED';s.render.threads=1;s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('MUESTRAS','5'))
s.cycles.use_denoising=False;s.render.resolution_percentage=100;s.render.resolution_x=960
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
lista=os.getenv('VISTAS','Frontal_O:A Frontal_O:anterior 17:A 19:A 17:B').split()
c=R/'Vistas_poniente.json'
registro=json.loads(c.read_bytes()) if c.is_file() else {}
if registro.get('blend')!=sha(p):registro=dict(blend=sha(p),vistas={})
for t in lista:
    n,k=t.split(':')
    for g in grupos:g.hide_viewport=g.hide_render=(k!='anterior'if g.name.startswith('06')else f' · {k} · 'not in g.name)
    s.camera=camaras[n];s.render.resolution_y=camaras[n]['alto_px']
    bpy.context.view_layer.update()
    f=R/f'Poniente_{n}_{k}.png'
    s.render.filepath=str(f)
    bpy.ops.render.render(write_still=True)
    registro['vistas'][f.name]=dict(sha256=sha(f),muestras=s.cycles.samples,camara=n,capas=[g.name for g in grupos if not g.hide_render])
    c.write_text(json.dumps(registro,indent=1,ensure_ascii=False)+'\n')
assert sha(p)==registro['blend']
