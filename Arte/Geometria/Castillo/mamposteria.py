"""Desarrollo continuo a escala métrica. La costura de cada tambor queda en el dorso.
El sombreado procedural es exclusivo de Blender y se aplica tras exportar glTF.
"""
import bpy
import hashlib,json,sys
from pathlib import Path
root=Path(__file__).parent.resolve().parent
sys.path.insert(0,str(root))
from taller import Model,Vector
class Castillo(Model):
    def __init__(self,*args):
        super().__init__(*args)
        self.desarrollos=[]
    def finish(self,c):
        super().finish(c)
        obj=next(o for o in self.objs if o.name.endswith(' · Mampostería'))
        mesh=obj.data
        uv=mesh.uv_layers.active
        for start,end,distancia,zmin,perimetro,capsets in self.desarrollos:
            for face in mesh.polygons:
                if not start<=face.vertices[0]<end:continue
                idx=face.loop_indices
                keys=[mesh.loops[j].vertex_index for j in idx]
                if not all(k in distancia for k in keys) or any(set(keys)<=cs for cs in capsets):
                    for j,k in zip(idx,keys):
                        uv.data[j].uv=mesh.vertices[k].co.xy
                    continue
                u=[distancia[k]for k in keys]
                # Triángulos a ambos lados de la única arista de cierre.
                wrap=max(u)-min(u)>.5*perimetro
                for j,k,d in zip(idx,keys,u):
                    if wrap and d<.5*perimetro:d+=perimetro
                    uv.data[j].uv=(d,mesh.vertices[k].co.z)
        obj['coordenadas_mamposteria']='U longitudinal y Z local − 79 m para V. Una costura posterior por tambor. XY en tapas. El glTF utiliza 1 − V.'

def aplicar(o,clara=False,control=None):
    if ' · Mampostería' not in o.name:return
    clara=clara or ' · Mampostería clara' in o.name
    prefijo='Enrasada' if clara else 'Caliza'
    m=o.data.materials[0]
    m.use_nodes=True
    nd=m.node_tree.nodes
    nd.clear()
    def node(t,u,v):
        q=nd.new(t)
        q.location=(u,v)
        return q
    def link(a,b):m.node_tree.links.new(a,b)
    # Convención de textura en Blender respecto al glTF de Three.js y UE.
    # U = U_Blender / 3. V = 1 − (1 − V_Blender) / 3.
    directory=Path(control) if clara and control else root.parent/'Luz'/'Caliza'
    record=json.loads((directory/(prefijo+'.json')).read_text(encoding="utf-8"))
    tex=node('ShaderNodeTexCoord',-1250,60)
    length=record['periodo_m']
    factor=node('ShaderNodeVectorMath',-1010,67);factor.operation='SCALE'
    factor.inputs['Scale'].default_value=1./length
    link(tex.outputs['UV'],factor.inputs[0])
    offset=node('ShaderNodeVectorMath',-817,70);offset.operation='ADD'
    offset.inputs[1].default_value=(0.,1.-1./length,0.)
    link(factor.outputs[0],offset.inputs[0])
    def tile(key,v):
        path=directory/(prefijo+'_'+key+'.png')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==record[key.lower()]
        im=bpy.data.images.load(str(path),check_existing=True)
        im.colorspace_settings.name='Non-Color'
        if not im.packed_file:im.pack()
        im.filepath=('//Control/' if clara and control else '//../Luz/Caliza/')+path.name
        q=node('ShaderNodeTexImage',-548,v)
        q.image=im
        q.interpolation='Linear';q.extension='REPEAT'
        link(offset.outputs[0],q.inputs['Vector'])
        return q.outputs[0]
    base=tile('Color',261)
    height=tile('Altura',-15)
    col=node('ShaderNodeVertexColor',-517,514)
    col.layer_name=o.data.color_attributes[0].name
    tint=node('ShaderNodeMixRGB',-145,327);tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1.
    if clara:
        assert abs(length-3)<1.e-6 and abs(record['relieve_m']-.008)<1.e-6 and abs(record['multiplicador']-1.12)<1.e-6
        ampli=node('ShaderNodeVectorMath',-362,63);ampli.operation='SCALE'
        ampli.inputs['Scale'].default_value=record['multiplicador']
        link(base,ampli.inputs[0]);base=ampli.outputs[0]
    link(col.outputs[0],tint.inputs[1]);link(base,tint.inputs[2])
    bs=node('ShaderNodeBsdfPrincipled',128,382)
    bs.inputs['Roughness'].default_value=.9
    link(tint.outputs[0],bs.inputs['Base Color'])
    bump=node('ShaderNodeBump',-145,11)
    bump.inputs['Strength'].default_value=1.
    bump.inputs['Distance'].default_value=record['relieve_m']
    link(height,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
    output=node('ShaderNodeOutputMaterial',447,381)
    link(bs.outputs[0],output.inputs['Surface'])
    m['estado']='Caliza de ensayo con textura de 3 m común a los motores. Mezcla de color lineal, relieve de iluminación, sin deformar la superficie geométrica.'
    m['color_lineal']=record.get('multiplicador',1.)
    m['relieve_m']=record['relieve_m']
    m['textura']=record['color']
    m['altura']=record['altura']
if __name__=='__main__':
    assert Path(bpy.data.filepath).name=='Castillo_ensayo.blend'
    count=0
    for o in bpy.context.scene.objects:
        if ' · Mampostería' in o.name:
            aplicar(o);count+=1
    assert count in (1,2)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
