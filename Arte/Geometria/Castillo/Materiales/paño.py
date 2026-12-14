"""Aplicación de mapas lineales por nombre de material sobre UV ya normalizadas."""
from pathlib import Path
import bpy,hashlib,json,os
D=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def coeficiente(codigo):
    def lineal(u):return u/12.92 if u<=.04045 else ((u+.055)/1.055)**2.4
    return tuple(lineal(v/255.)for v in bytes.fromhex(codigo))+(1.,)

def aplicar(o,directorio,base_blend):
    d=Path(directorio)
    info=leer(d/'Mapas.json')
    m=o.data.materials[0]
    assert m.name.partition('.')[0]==info['nombre']
    m.use_nodes=True
    nd=m.node_tree.nodes
    nd.clear()
    link=m.node_tree.links.new
    def node(t,u,v):
        q=nd.new('ShaderNode'+t)
        q.location=(u,v)
        return q
    def cargar(k,y):
        path=d/(k+'.png')
        assert sha(path)==info['sha256'][path.name]
        im=bpy.data.images.load(str(path),check_existing=False)
        im.name=info['directorio']+' · '+k
        assert list(im.size)==info['tamano_px']
        im.colorspace_settings.name='Non-Color'
        im.pack()
        im.filepath_raw='//'+Path(os.path.relpath(path,base_blend)).as_posix()
        assert hashlib.sha256(im.packed_file.data).hexdigest()==sha(path)
        q=node('TexImage',-728,y)
        q.image=im
        q.interpolation='Linear'
        q.extension='REPEAT'if info['repetir']else 'EXTEND'
        link(tex.outputs['UV'],q.inputs['Vector'])
        return q.outputs[0]
    tex=node('TexCoord',-944,60)
    base=cargar('Color',261)
    height=cargar('Altura',-15)
    col=node('VertexColor',-708,502)
    col.layer_name=o.data.color_attributes[0].name
    tint=node('MixRGB',-336,327);tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1.
    link(col.outputs[0],tint.inputs[1]);link(base,tint.inputs[2])
    bs=node('BsdfPrincipled',-44,382)
    bs.inputs['Roughness'].default_value=.9
    link(tint.outputs[0],bs.inputs['Base Color'])
    bump=node('Bump',-336,11)
    bump.inputs['Strength'].default_value=1.
    bump.inputs['Distance'].default_value=info['relieve_m']
    link(height,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
    output=node('OutputMaterial',263,381)
    link(bs.outputs[0],output.inputs['Surface'])
    m['estado']=info['fuente']
    m['color_lineal']=1.
    m['relieve_m']=info['relieve_m']
    m['textura']=info['sha256']['Color.png']
    m['altura']=info['sha256']['Altura.png']
