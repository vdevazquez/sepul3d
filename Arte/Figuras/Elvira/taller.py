"""Mallas de trabajo en Blender. Una colección local por pose."""
from pathlib import Path
import bpy
import json
import sys
import math
from mathutils import Matrix

def ternas(lista):
    return [lista[i:i+3] for i in range(0,len(lista),3)]

def geometria(p,tinte):
    m=bpy.data.meshes.new(p['nombre'])
    vertices=[(x,-z,y) for x,y,z in ternas(p['vertices'])]
    m.from_pydata(vertices,[],ternas(p['indices']))
    m.update()
    assert len(m.polygons)*3==len(p['indices'])
    color=m.color_attributes.new(name='Tinte',type='FLOAT_COLOR',domain='POINT')
    tonos=[]
    for q in ternas(p['cromia']):
        tonos.extend((*q,1.0))
    color.data.foreach_set('color',tonos)
    cod=m.attributes.new('Tejido','INT','POINT')
    cod.data.foreach_set('value',[round(t) for t in p['hilo'][3::4]])
    m.materials.append(tinte)
    for cara in m.polygons:
        cara.use_smooth=True
    return m

def material():
    m=bpy.data.materials.new('Colores de trabajo')
    m.use_nodes=True
    nodos=m.node_tree.nodes
    hilo=nodos.new('ShaderNodeVertexColor')
    hilo.layer_name='Tinte'
    hilo.location=(-500,260)
    bsdf=nodos.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value=.84
    m.node_tree.links.new(hilo.outputs['Color'],bsdf.inputs['Base Color'])
    return m

def construir(origen,destino):
    datos=json.loads(origen.read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    escena=bpy.context.scene
    escena.name='Elvira · Estudio de viaje'
    escena['Vestuario SHA256']=datos['vestuario']
    escena['Figuras SHA256']=datos['figuras']
    escena.unit_settings.system='METRIC'
    escena.unit_settings.scale_length=1
    base=Matrix.Rotation(math.pi/2,4,'X')
    tinte=material()
    for i,pose in enumerate(datos['poses']):
        col=bpy.data.collections.new(pose['nombre'])
        escena.collection.children.link(col)
        objetos=[]
        for p in pose['piezas']:
            m=geometria(p,tinte) if 'vertices' in p else None
            obj=bpy.data.objects.new(p['nombre'] or 'Articulación',m)
            if not m:
                obj.empty_display_size=.027
                obj.empty_display_type='PLAIN_AXES'
            col.objects.link(obj)
            if p['padre']>=0:
                obj.parent=objetos[p['padre']]
            mat=p['matriz']
            a=Matrix([mat[k:k+4] for k in range(0,16,4)]).transposed()
            obj.matrix_local=base@a@base.transposed()
            objetos.append(obj)
        assert sum(o.type=='MESH' for o in objetos)==11
        assert all(len(o.data.color_attributes)>0 for o in objetos if o.type=='MESH')
        col.hide_render=bool(i)
        col.hide_viewport=bool(i)
    for pantalla in bpy.data.screens:
        for area in pantalla.areas:
            if area.type=='VIEW_3D':
                vista=area.spaces.active
                vista.overlay.show_overlays=False
                vista.shading.color_type='VERTEX'
                vista.region_3d.view_perspective='ORTHO'
                vista.region_3d.view_rotation=(Matrix.Rotation(math.radians(162),3,'Z')@
                       Matrix.Rotation(math.radians(79),3,'X')).to_quaternion()
                vista.region_3d.view_distance=2.35
                vista.region_3d.view_location=(0,0,.91)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(destino),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(destino))
    assert len(bpy.context.scene.collection.children)==len(datos['poses'])
    for col in bpy.context.scene.collection.children:
        print(col.name,len(col.objects),sum(len(o.data.polygons) for o in col.objects if o.type=='MESH'))

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    construir(Path(args[0]),Path(args[1]).resolve())
