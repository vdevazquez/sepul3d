"""Render en cámara de referencia frontal F05, dos estados con iguales condiciones."""
from pathlib import Path
import bpy,sys,os
aqui=Path(__file__).parent.resolve()
s=bpy.context.scene
assert s.camera.name.startswith('F05')
s.render.threads_mode='FIXED'
s.render.threads=1
s.render.resolution_percentage=100
s.cycles.samples=int(os.getenv("MUESTRAS",12))
# Esta compilación de Blender carece de OpenImageDenoise. El compositor usa color
# base y normales para reducir ruido de muestreo entre superficies semejantes.
def acabado():
    s.view_layers[0].use_pass_diffuse_color=True
    s.view_layers[0].use_pass_normal=True
    s.use_nodes=True
    nodes=s.node_tree.nodes;links=s.node_tree.links
    rl=next(n for n in nodes if n.type=='R_LAYERS')
    co=next(n for n in nodes if n.type=='COMPOSITE')
    mix=nodes.new('CompositorNodeMixRGB');mix.blend_type='ADD';mix.inputs[0].default_value=.32
    blur=nodes.new('CompositorNodeBilateralblur');blur.iterations=1;blur.sigma_color=.067;blur.sigma_space=2.1
    links.new(rl.outputs['DiffCol'],mix.inputs[1]);links.new(rl.outputs['Normal'],mix.inputs[2])
    links.new(rl.outputs['Image'],blur.inputs[0]);links.new(mix.outputs[0],blur.inputs[1])
    links.new(blur.outputs[0],co.inputs[0])
    rl.location=(-600,200);mix.location=(-300,-80);blur.location=(0,200);co.location=(260,200)
    mix.label='Color base y normales';blur.label='Filtro de ruido de muestreo'
acabado()
dest=Path(os.getenv("SALIDA",str(aqui)))
with bpy.data.libraries.load(str(aqui/'Anterior.blend'),link=False)as(A,B):
    B.objects=[n for n in A.objects if n.startswith('Trigo_ensayo')]
assert len(B.objects)==7
for o in B.objects:s.collection.objects.link(o)
for nuevo,titulo in [(True,'Propuesta'),(False,'Anterior')]:
    for o in s.objects:
        if o.name.startswith('Casa_contraste'):o.hide_render=not nuevo
        if o.name.startswith('Trigo_ensayo'):o.hide_render=nuevo
    bpy.context.view_layer.update()
    s.render.filepath=str(dest/(titulo+'.png'))
    bpy.ops.render.render(write_still=True)
