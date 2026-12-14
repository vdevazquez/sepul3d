"""Examinar las hipótesis en memoria junto al piloto. Nunca se guarda el archivo de entrada."""
from pathlib import Path
import bpy,sys,os
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from marco import *
taller=leer(fuente('Taller.json'))
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
s.render.resolution_percentage=int(os.getenv("PORCENTAJE",65))
s.cycles.samples=int(os.getenv("MUESTRAS",4))
s.render.threads_mode='FIXED'
s.render.threads=1
s.render.use_compositing=os.getenv("SUAVIZAR","1")!="0"
carpeta=SAL/'Capturas'
carpeta.mkdir(exist_ok=True,parents=True)
orden=sys.argv[sys.argv.index('--')+1:]
s.render.use_persistent_data=len(orden)>1
claves=[*taller['alternativas']]
colecciones=[v['coleccion']for v in taller['alternativas'].values()]
with bpy.data.libraries.load(str(fuente('Recta.blend')),link=False)as (origin,target):
    target.collections=colecciones[:]
    target.objects=[v for v in origin.objects if v[:3]in ('R01','R02','R03','R04','K04','K30')and ' · 'in v]
grupos=dict(zip(claves,target.collections))
for c in grupos.values():s.collection.children.link(c)
for c in target.objects:s.collection.objects.link(c)
mallas=[x for x in s.objects if x.name.startswith(('Rasante de ensayo · 2025','Apariencia · ES01 ·'))]
assert len(mallas)==2
alternativas={'BASE':set(),'N09':{'n09','lateral','terraza','remate'},'N10':{'n10','lateral','terraza','remate'},'N11':{'n11','lateral','terraza','remate'},'PANO':{'terraza'},'PICO':{'terraza','remate'}}
inicial=[x.data for x in mallas]
def recortar_malla(gradas):
    for ob,mesh in zip(mallas,inicial):
        ob.data=mesh.copy()
        print('Ajuste de visor',recorte(ob,gradas,True),flush=True)
    return [x.data for x in mallas]
exterior=recortar_malla(False)if any('_P' in k for k in orden)else None
editada=recortar_malla(True)if any('_N' in k for k in orden)else None
for label in orden:
    puesto,alternativa=label.split('_')
    activos=alternativas[alternativa]
    for k0,grupo in grupos.items():
        flag=k0 not in activos
        if grupo.hide_render!=flag or grupo.hide_viewport!=flag:
            grupo.hide_render=grupo.hide_viewport=flag
    conjunto=editada if alternativa.startswith('N')else inicial if alternativa=='BASE' else exterior
    for ob,mesh in zip(mallas,conjunto):
        if ob.data!=mesh:ob.data=mesh
    s.camera=next(c for c in s.objects if c.name.startswith(puesto+' ·'))
    s.render.resolution_x,s.render.resolution_y=tuple(map(int,s.camera.get('formato','1440 × 900').split(' × ')))
    s.render.filepath=str(carpeta/('Recta_'+label+'.png'))
    print(label,s.camera.name,s.render.filepath,flush=True)
    bpy.ops.render.render(write_still=True)

