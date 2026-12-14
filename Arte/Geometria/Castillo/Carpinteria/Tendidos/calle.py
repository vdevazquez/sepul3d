"""Revisión de la fachada íntegramente en memoria. Nunca guarda el archivo del montaje.

Una misma escena recibe primero la base con la fábrica y luego el ensayo aéreo.
Las imágenes A no se toman de la galería del juego tras adoptar la puerta.
"""
from pathlib import Path
import sys,os,json
import bpy
D=Path(__file__).resolve().parent
G=D.parents[2]
folder=D/'Calle'
folder.mkdir(exist_ok=True)
sys.dont_write_bytecode=True
sys.path.insert(0,str(G))
from Castillo.Materiales.paño import aplicar,leer,sha
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
fabrica=G/'Castillo/Materiales/Fabrica.glb'
tendido=D/'Tendido.glb'
ficha={'control_blend':sha(Path(bpy.data.filepath)),'ensayo':sha(tendido),
       'base_fabrica':sha(fabrica),'script':sha(Path(__file__)),'tomas':{}}
assert Path(bpy.data.filepath)==G/'Estudio_Sepulveda.blend'
old={u.name.split(' · ')[2]:u for u in s.objects if u.name.startswith('Ensayo · Castillo_ensayo · ')}
assert len(old)==10
def sustituir(glb):
    info=leer(glb.with_suffix('.json'))
    assert sha(glb)==info['sha256_glb']
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(glb))
    nuevo=list(bpy.context.selected_objects)
    assert len(nuevo)==len(old)==10
    for obj in nuevo:
        k=obj.name.split(' · ')[1].split('.')[0]
        if k in ('Madera','Metal','Sillería'):
            prev=old[k]
            assert all(abs(q-r)<.00001 for a,b in zip(prev.matrix_world,obj.matrix_world)for q,r in zip(a,b))
            prev.data=obj.data
            if k=='Sillería':aplicar(prev,G/'Castillo/Materiales/Regidor',G)
        bpy.data.objects.remove(obj,do_unlink=True)
    bpy.context.view_layer.update()
    assert sum(len(o.data.loop_triangles) for o in old.values())==info['malla']['triangulos']
labels=sys.argv[sys.argv.index('--')+1:]
assert set(labels)=={'C72','C100'}
s.render.threads=1
s.render.resolution_percentage=65
s.cycles.samples=8
s.render.use_compositing=True
for letra,modelo in [('A',fabrica),('B',tendido)]:
    sustituir(modelo)
    for label in labels:
        s.camera=next(c for c in s.objects if c.name.startswith(label+' ·'))
        s.render.resolution_x,s.render.resolution_y=tuple(map(int,s.camera.get('formato','1440 × 900').split(' × ')))
        fichero=folder/(label+'_'+letra+'.png')
        s.render.filepath=str(fichero)
        bpy.ops.render.render(write_still=True)
        if letra=='A':ficha['tomas'][label]=dict(base=sha(fichero),xyz=list(s.camera.location),focal=s.camera.data.lens)
        else:
            toma=ficha['tomas'][label]
            assert toma['xyz']==list(s.camera.location) and toma['focal']==s.camera.data.lens
            toma.update(archivo=fichero.name,sha256=sha(fichero))
(D/'Calle.json').write_text(json.dumps(ficha,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
