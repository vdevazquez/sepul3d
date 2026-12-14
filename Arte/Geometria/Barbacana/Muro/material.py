"""Material continuo de presentación. El recorte topográfico conserva las caras y cotas."""
import bpy,json,hashlib,math
from pathlib import Path
import numpy as np
d=Path(__file__).resolve().parent
g=d.parents[1]
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
def tono(s):
    c=[int(s[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((a+.055)/1.055)**2.4 if a>.04045 else a/12.92 for a in c)+(1,)
def asignar(o):
    juego=read(g.parent/'Nube/Borde.json')
    perfil=read(d/'Perfil.json')
    mapas=read(d/'Mapas.json')
    m=o.data
    assert 'Rasante de ensayo' in o.name and len(m.materials)==3
    V=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',V);V=V.reshape(-1,3)
    F=np.empty(len(m.loops),dtype='i');m.loops.foreach_get('vertex_index',F);F=F.reshape(-1,3)
    labels=np.empty(len(F),dtype='i');m.polygons.foreach_get('material_index',labels)
    puntos=np.asarray(juego['vertices'],dtype=np.float32);caras=np.int32(juego['triangulos'])
    ref=puntos[caras[caras[:,3]>0,:3]]
    # Los otros recortes usan los mismos índices de clasificación.
    claves=lambda t:{frozenset(tuple(r)for r in f)for f in t}
    validas=claves(ref)
    ids=np.array([k for k in np.flatnonzero(labels) if frozenset(tuple(r)for r in V[F[k]]) in validas])
    assert len(ids)==324==len(ref)==len(validas),(len(ids),len(validas))
    assert list(np.bincount(labels[ids]))==perfil['materiales']
    col=tono(mapas['coeficiente_color_sRGB']);name='Barbacana · muralla de poniente'
    mat=bpy.data.materials.new(name);mat.use_nodes=True;mat.diffuse_color=col
    arbol=mat.node_tree;nodes=arbol.nodes;links=arbol.links
    bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.94
    uv=m.uv_layers.new(name='Barbacana · cota y abscisa',do_init=False)
    origen,T=np.asarray(perfil['O']),np.asarray(perfil['T'])
    textcoord=nodes.new('ShaderNodeUVMap');textcoord.uv_map=uv.name;textcoord.location=(-930,370)
    px=mapas['tamano_px'];error=[]
    for cara in ids:
        poly=m.polygons[int(cara)]
        for j in poly.loop_indices:
            x,y,z=V[m.loops[j].vertex_index]
            u=((np.array([x,y])-origen)@T)/mapas['ancho_m'];v=(float(z)-mapas['cota_inferior_m'])/mapas['fondo_m']
            assert 0<=u<=1 and 0<=v<=1
            uv.data[j].uv=(u,v)
            error.append(max(abs(a-b)*c for a,b,c in zip(uv.data[j].uv,(u,v),px)))
    coleccion={}
    for i,k in enumerate(('Color','Altura')):
        ruta=d/(k+'.png');digest=hashlib.sha256(ruta.read_bytes()).hexdigest()
        assert digest==mapas['sha256'][ruta.name]
        im=bpy.data.images.load(str(ruta),check_existing=False);im.name=name+' · '+k;im.colorspace_settings.name='Non-Color';im.pack()
        im.filepath_raw='//Barbacana/Muro/'+ruta.name
        assert list(im.size)==px and hashlib.sha256(im.packed_file.data).hexdigest()==digest
        n=nodes.new('ShaderNodeTexImage');n.image=im;n.extension='EXTEND';n.location=(-635,545-i*427)
        links.new(textcoord.outputs[0],n.inputs['Vector']);coleccion[k]=n
    mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[1].default_value=col;mix.location=(-305,543)
    links.new(coleccion['Color'].outputs[0],mix.inputs[2]);links.new(mix.outputs[0],bs.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=mapas['relieve_m'];bump.location=(-305,120)
    links.new(coleccion['Altura'].outputs[0],bump.inputs['Height']);links.new(bump.outputs[0],bs.inputs['Normal'])
    idx=len(m.materials);m.materials.append(mat)
    labels[ids]=idx;m.polygons.foreach_set('material_index',labels);m.update()
    o['Borde']='Plano occidental de Barbacana, OSM 636250181 y PNOA 2025. Septiembre de 2026, mampostería y desnivel visto al norte. Textura provisional.'
    return dict(caras=len(ids),material=name,uv=uv.name,error_max_px=round(max(error),8),validacion='Mismas ternas XYZ que los 324 triángulos del Borde, sin mover cotas.',texturas=mapas['sha256'])
if __name__=='__main__':
    s=next(e for e in bpy.data.scenes if e.name.startswith('03 ·'))
    o=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
    print(asignar(o),flush=True)
