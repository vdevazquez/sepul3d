"""Variantes sobre el mismo modelo. No guarda la escena de producción."""
from pathlib import Path
import bpy,hashlib,json,os,sys
from mathutils import Vector
D=Path(__file__).parent.resolve()
G=D.parents[2]
def huella(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def asignar(o,modo='B',directorio=None):
    """Conserva la malla y el tinte. En B se usan (U,Z) métricos ya presentes."""
    carpeta=Path(directorio) if directorio else D.parent
    meta=json.loads((carpeta/'Mapas.json').read_text(encoding='utf8'))
    assert modo in ['A','B','C']
    if modo=='A':return
    m=o.data.materials[0]
    nd=m.node_tree.nodes
    link=m.node_tree.links.new
    if modo=='C':
        n=next(n for n in nd if n.type=='MIX_RGB')
        src=n.inputs[2].links[0].from_socket
        fade=nd.new('ShaderNodeMixRGB')
        fade.inputs[0].default_value=.425
        fade.inputs[2].default_value=(.74,.733,.701,1)
        link(src,fade.inputs[1]);link(fade.outputs[0],n.inputs[2])
        next(n for n in nd if n.type=='BUMP').inputs['Distance'].default_value=.033
        return
    nd.clear()
    def crear(tipo,x,y):
        n=nd.new(tipo);n.location=(x,y);return n
    uv=crear('ShaderNodeTexCoord',-1290,300)
    cota=crear('ShaderNodeVectorMath',-1075,300);cota.operation='SUBTRACT'
    link(uv.outputs['UV'],cota.inputs[0]);cota.inputs[1].default_value=(0,meta['cota_inferior_m'],0)
    factor=crear('ShaderNodeVectorMath',-852,300);factor.operation='MULTIPLY'
    link(cota.outputs[0],factor.inputs[0]);factor.inputs[1].default_value=(1/meta['ancho_m'],1/meta['fondo_m'],1)
    def mapa(nombre,y):
        p=carpeta/(nombre+'.png')
        assert huella(p)==meta['sha256'][p.name]
        etiqueta='Barbacana · muralla de poniente · '+nombre
        im=bpy.data.images.get(etiqueta)
        if im is None:
            im=bpy.data.images.load(str(p),check_existing=False);im.name=etiqueta
        im.colorspace_settings.name='Non-Color'
        if not im.packed_file:im.pack()
        assert hashlib.sha256(im.packed_file.data).hexdigest()==meta['sha256'][p.name]
        im.filepath_raw='//'+p.relative_to(G).as_posix()
        n=crear('ShaderNodeTexImage',-561,y);n.image=im;n.extension='REPEAT';link(factor.outputs[0],n.inputs[0])
        return n.outputs[0]
    col=crear('ShaderNodeVertexColor',-561,685);col.layer_name=o.data.color_attributes[0].name
    mix=crear('ShaderNodeMixRGB',-177,496);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    link(col.outputs[0],mix.inputs[1]);link(mapa('Color',409),mix.inputs[2])
    bump=crear('ShaderNodeBump',-177,-53);bump.inputs['Distance'].default_value=meta['relieve_m']
    link(mapa('Altura',-73),bump.inputs['Height'])
    bs=crear('ShaderNodeBsdfPrincipled',115,468);bs.inputs['Roughness'].default_value=.94
    link(mix.outputs[0],bs.inputs['Base Color']);link(bump.outputs[0],bs.inputs['Normal'])
    out=crear('ShaderNodeOutputMaterial',470,468);link(bs.outputs[0],out.inputs[0])
    m['estado']='Continuidad del paramento de Barbacana. UV métricas U/Z en caras verticales y desplazamiento limitado a normales.'
    m['color_lineal']=1.;m['relieve_m']=meta['relieve_m']
    m['textura']=meta['sha256']['Color.png'];m['altura']=meta['sha256']['Altura.png']
def main():
    s=next(e for e in bpy.data.scenes if e.name.startswith('03 ·'));bpy.context.window.scene=s
    afectados=[o for o in s.objects if any(n+'_ensayo · Mampostería' in o.name for n in ('Merlones','Remate'))]
    assert len(afectados)==2
    mats=[o.data.materials[0]for o in afectados]
    # El control parte del material de caliza en los dos paños incluso si posteriormente se promueve la variante.
    sys.path.insert(0,str(G))
    vistas=sys.argv[sys.argv.index('--')+1:];del sys.argv[sys.argv.index('--'):]
    from Castillo.mamposteria import aplicar
    junta=bpy.data.objects.new('Enlace de 0585',bpy.data.cameras.new('Detalle de junta'))
    s.collection.objects.link(junta)
    junta.location=(19.3,48.4,87.7)
    junta.rotation_euler=(Vector((12.36,45.8,85.1))-junta.location).to_track_quat('-Z','Y').to_euler()
    junta.data.lens=27;junta.data.sensor_fit='HORIZONTAL';junta.data.sensor_width=36
    s.render.resolution_x=896;s.render.resolution_y=560;s.render.resolution_percentage=100
    s.render.use_persistent_data=True;s.render.threads=2;s.cycles.samples=int(os.getenv('MUESTRAS','4'))
    for label in vistas:
        s.camera=junta if label=='Junta'else next(c for c in s.objects if c.name.startswith(label+' ·'))
        for modo in ['B','C','A']:
            for o,mat in zip(afectados,mats):
                o.data.materials[0]=mat.copy()
                aplicar(o)
                asignar(o,modo)
            s.render.filepath=str(D/(label+'_'+modo+'.png'))
            bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
