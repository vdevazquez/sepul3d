"""Sustituye el lote de Alfonso VI en memoria por cada GLB de control, sin tocar el estudio.
En Blender 4.3 abrir Arte/Geometria/Estudio_Sepulveda.blend y ejecutar este programa.
"""
from pathlib import Path
import sys,os,bpy,json,hashlib
from mathutils import Matrix
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
P=Path(os.getenv('PROYECTO_ALFONSO',str(D.parents[2])))
G=P/'Arte/Geometria'
sys.path.insert(0,str(G))
from Castillo.mamposteria import aplicar
sal=Path(os.getenv('SALIDA_VISTAS',str(D/'Vistas')))
sal.mkdir(exist_ok=True,parents=True)
s=next(x for x in bpy.data.scenes if x.name.startswith('03 ·'))
bpy.context.window.scene=s
def leer(q):return json.loads(q.read_text(encoding='utf-8'))
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
instrumentos=leer(D/'Opticas.json')
prueba=leer(D/'Integracion.json')
anteriores=[k for k in s.objects if ' · Alfonso_ensayo · ' in k.name]
assert len(anteriores) in (5,6),[k.name for k in anteriores]
for k in anteriores:k.hide_render=True
# El encuadre se fijó antes de incorporar el pretil y la peana al estudio.
for k in s.objects:
    if any(' · '+lote+'_ensayo · ' in k.name for lote in ('Curva','Peana')):k.hide_render=True
def lote(src,ctrl):
    assert sha(src)==prueba[ctrl]
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(src))
    nueva=list(bpy.context.selected_objects)
    assert len(nueva)==leer(src.with_suffix('.json'))['malla']['primitivas']
    for o in nueva:
        assert o.name.startswith('Alfonso_ensayo · ')
        aplicar(o)
    return nueva
modelos={'Antes':lote(G/'Portales/Corral/Control/Alfonso_H06.glb','sha256_anterior'),
    'Propuesta':lote(G/'Alfonso_ensayo.glb','sha256_actual')}
s.cycles.samples=int(os.getenv('MUESTRAS','5'));s.cycles.max_bounces=2
s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('HILOS','1'))
s.render.resolution_percentage=100;s.render.use_compositing=True
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
def escena(k):
    a=instrumentos[k];x=a['ancho'];y=a['alto']
    c=bpy.data.cameras.new(k)
    c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.lens=a['focal']*36/x
    c.clip_start=.025;c.clip_end=3500
    o=bpy.data.objects.new(c.name,c);s.collection.objects.link(o)
    o.location=a['posicion'];o.rotation_euler=Matrix(a['base']).to_euler()
    s.camera=o
    f=2 if k=='Hastial' else 1
    s.render.resolution_x=x*f;s.render.resolution_y=y*f
    for i in modelos:
        for clave,grupo in modelos.items():
            for ob in grupo:ob.hide_render=clave!=i
        bpy.context.view_layer.update()
        assert sum(not ob.hide_render for grupo in modelos.values() for ob in grupo)==len(modelos[i])
        s.render.filepath=str(sal/(k+'_'+i+'.png'))
        bpy.ops.render.render(write_still=True)
for k in sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else ['Ruta','Hastial']:escena(k)
