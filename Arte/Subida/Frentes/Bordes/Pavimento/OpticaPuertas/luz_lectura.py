"""Pase técnico reproducible en Blender a partir de las escenas guardadas.
Se conservan las posiciones de todas las mallas y las cámaras. El cielo es neutro.
"""
from pathlib import Path
import bpy,math,os,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parent
def col(s):return tuple((int(s[i:i+2],16)/255.)**2.2 for i in (0,2,4))+(1.,)
def luz(s,lado):
    s.cycles.samples=5;s.cycles.max_bounces=0;s.cycles.use_denoising=False
    s.render.threads_mode='FIXED';s.render.threads=1;s.world.use_nodes=True
    s.cycles.use_adaptive_sampling=False
    w=s.world.node_tree;w.nodes.clear()
    a=w.nodes.new('ShaderNodeLightPath')
    g=w.nodes.new('ShaderNodeBackground')
    g.inputs['Color'].default_value=col('cedce3')
    w.links.new(a.outputs['Is Camera Ray'],g.inputs['Strength'])
    dest=w.nodes.new('ShaderNodeOutputWorld')
    w.links.new(g.outputs[0],dest.inputs[0])
    for z in s.objects:
        if z.type=='LIGHT':
            z.data.energy=2.85;z.data.angle=.007
            z.rotation_euler=Vector((.67 if lado=='O'else -.86,.365,-.93)).to_track_quat('-Z','Y').to_euler()
    for ob in s.objects:
        if not ob.name.startswith('Seis frentes'): continue
        m=ob.data
        alt=m.materials[0].copy();alt.name='Frentes alternos · lectura';m.materials.append(alt)
        for j,f in enumerate([v for v in m.polygons if v.material_index==0]):
            if j%2:f.material_index=3
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        color=tuple(m.diffuse_color)
        valor=None
        for k,a in [('Caras visibles','ce8640'),('Frentes alternos','e6ac62'),('Profundidad','508c98'),('Terreno','979a99'),('Borde aparente','e59f4e')]:
            if m.name.startswith(k):valor=col(a)
        t=m.node_tree;t.nodes.clear()
        if m.name.startswith(('Piedra · ','Teja · ','Madera · ','Metal · ')):
            c=t.nodes.new('ShaderNodeVertexColor');c.layer_name='Cal';salida=c.outputs['Color']
        else:
            c=t.nodes.new('ShaderNodeRGB');c.outputs[0].default_value=valor or color;salida=c.outputs[0]
        d=t.nodes.new('ShaderNodeBsdfDiffuse');e=t.nodes.new('ShaderNodeEmission')
        e.inputs['Strength'].default_value=.30
        t.links.new(salida,d.inputs['Color']);t.links.new(salida,e.inputs['Color'])
        j=t.nodes.new('ShaderNodeAddShader');o=t.nodes.new('ShaderNodeOutputMaterial')
        t.links.new(d.outputs[0],j.inputs[0]);t.links.new(e.outputs[0],j.inputs[1]);t.links.new(j.outputs[0],o.inputs[0])
def visualizar(lado,ids):
    dato=('Levante_seis' if lado=='E'else 'Poniente_reja')
    B=R/(dato+'.blend')
    assert hashlib.sha256(B.read_bytes()).hexdigest()==json.loads((R/(dato+'.json')).read_text())['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(B),load_ui=False)
    s=bpy.context.scene;luz(s,lado)
    c=next(k for k in s.collection.children if k.name.startswith('04 ·'))
    old=next(k for k in s.collection.children if k.name.startswith('02 ·'))
    out=R/'Lecturas';out.mkdir(exist_ok=True)
    for cam in [ob for ob in s.objects if ob.type=='CAMERA']:
        ident=cam['id']
        if ids and ident not in ids:continue
        s.camera=cam;s.render.resolution_y=cam['alto_px']
        for original in [False,True]:
            archivo=out/(ident+('_base'if original else '_estudio')+'.png')
            if os.getenv('CONSERVAR')and archivo.exists():continue
            c.hide_render=original
            if lado=='O':old.hide_render=not original
            s.render.filepath=str(archivo)
            bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    for lado in os.getenv('PUERTAS','EO'):visualizar(lado,os.getenv('VISTAS','').split(',')if os.getenv('VISTAS')else None)
