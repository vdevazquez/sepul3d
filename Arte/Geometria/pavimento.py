"""Recorte gráfico de los paños. Suela y colisión siguen en la malla continua de 2025.
En CPython con Shapely se calcula el recorte exacto. En Blender se importa su malla.
"""
from pathlib import Path
import math,json,hashlib
import recortes
import numpy as np
root=Path(__file__).parent.resolve()
read=lambda p: json.loads(p.read_text(encoding="utf-8"))
file=root/'firmes.json'
atlas=root/'paños.npz'
sources=[file]+[p for p in (root.parent/'Subida'/'firme.json',root.parent/'Calles'/'firme.json') if p.exists()]
j01=root.parent/'Precision/Paso591/J01.json'
textura_j01=root/'Jardin/Texturas.json'
if j01.exists() and textura_j01.exists():sources.append(j01)
lf01=root.parent/'Precision/Fueros/LF01.json'
if lf01.exists():sources.append(lf01)
lf02=lf01.with_name('LF02.json')
mezcla=root.parents[1]/'PrototipoWeb/mezcla.js'
tonos={'LF02':lf02,**{i:root.parent/'Calzada'/(i+'.json')for i in ('BA01','BA02')}}
sources.extend(k for k in tonos.values() if k.exists())
adoquin=tonos['BA01'].parent/'Adoquin'
hiladas=adoquin/'Hiladas.json'
calzadas=root.parent/'Luz/Calzadas'
claves={'losa_clara':'Losa','adoquin_azogue':'Azogue','adoquin_plaza':'Plaza'}
def all_patches():
    records=[r for p in sources for r in ([read(p)]if isinstance(read(p),dict) else read(p))]
    assert len({r['id'] for r in records})==len(records)
    return records
def checksum():
    return hashlib.sha256(b''.join(p.read_bytes() for p in sources+recortes.sources+[root/'curva.mjs',lf01.with_name('banda.js'),root/'tono.mjs',mezcla,hiladas] if p.exists())).hexdigest()
def recortar(destino=None):
    import shapely as sh
    out={'sha256':np.asarray(checksum())}
    measurements=[];pieces=recortes.Retales()
    for r in all_patches():
        i=r['id']
        g=sh.Polygon(r['puntos'])
        x,y,a,b=g.bounds
        u,v=np.meshgrid(np.arange(math.floor(x*2),math.ceil(a*2))*.5,np.arange(math.floor(y*2),math.ceil(b*2))*.5)
        sw=np.c_[u.ravel(),v.ravel()]
        base=pieces.plan(sw)
        clips=sh.get_parts(sh.intersection(sh.polygons(base),g))
        clips=clips[sh.area(clips)>1e-8]
        clips=sh.get_parts(sh.constrained_delaunay_triangles(clips))
        assert np.all(sh.get_num_coordinates(clips)==4)
        tri=sh.get_coordinates(clips).reshape((-1,4,2))[:,:3]
        V,F=np.unique(np.round(tri.reshape((-1,2)),6),axis=0,return_inverse=True)
        F=F.reshape((-1,3))
        V=V.astype(np.float32)
        z=V[F].astype(float)
        A=z[:,1]-z[:,0];B=z[:,2]-z[:,0]
        area=.5*(A[:,0]*B[:,1]-A[:,1]*B[:,0])
        F[area<0]=F[area<0,::-1]
        F=F[abs(area)>1e-8].astype(np.int32)
        covered=abs(area[abs(area)>1e-8]).sum()
        assert abs(covered-g.area)<.001
        # La geometría de BA01 y la transición lateral se mantienen. Solo el
        # desarrollo de juntas usa el eje suavizado y el arranque comunes.
        banda=read(hiladas)if i=='BA01'else r
        if 'eje' in banda and 'origen_uv' in banda and 'periodo' in banda:
            import subprocess
            datos={**banda,'puntos':V.tolist()}
            temp=subprocess.run(['node',str(root/'curva.mjs')],input=json.dumps(datos),text=True,check=True,capture_output=True)
            uv=np.asarray(json.loads(temp.stdout))
            assert uv.shape==V.shape and np.isfinite(uv).all()
            out['banda'+i]=uv
        if i in tonos:
            import subprocess
            temp=subprocess.run(['node',str(root/'tono.mjs')],input=json.dumps({**r,'puntos':V.tolist()}),text=True,check=True,capture_output=True)
            tinte=np.asarray(json.loads(temp.stdout),dtype=np.float32)
            assert tinte.shape==(len(V),4)and tinte.min()>=0 and tinte.max()<=1
            out['tinte'+i]=tinte
        out['vertices'+i]=V
        out['caras'+i]=F
        measurements.append(dict(id=i,triangulos=len(F),area_horizontal_m2=round(float(covered),5),
            diferencia_absoluta_m2=round(abs(float(covered)-g.area),7)))
    if destino is None:destino=root
    np.savez_compressed(destino/atlas.name,**out)
    (destino/'control_pavimento.json').write_text(json.dumps(measurements,ensure_ascii=False,indent=2),encoding='utf-8')
    print(measurements)
def crear_material(bpy,kind):
    # Se reconoce la familia de firme. Patrón sintético y tamaño de junta por medir.
    dims={'losa_clara':(.65,.406,(.61,.505,.391,1),(.395,.353,.296,1),(.23,.202,.171,1),.005),
          'adoquin_plaza':(.186,.109,(.22,.221,.208,1),(.123,.130,.128,1),(.067,.064,.061,1),.0032),
          'adoquin_azogue':(.143,.1033,(.245,.254,.257,1),(.153,.161,.156,1),(.09,.086,.073,1),.0037),
          'empedrado_irregular':(.222,.137,(.363,.348,.307,1),(.172,.168,.143,1),(.112,.111,.101,1),.0053)}
    w,h,a,b,c,s=dims[kind]
    mat=bpy.data.materials.new('Firme provisional · '+kind)
    mat.diffuse_color=a;mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    bs=nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.71
    def node(typ,x,y):
        n=nodes.new('ShaderNode'+typ);n.location=(x,y);return n
    uv=node('TexCoord',-1200,100)
    noise=node('TexNoise',-970,-240);links.new(uv.outputs['UV'],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value=24.0
    noise.inputs['Detail'].default_value=5
    noise.inputs['Roughness'].default_value=.68
    distort=node('VectorMath',-730,60);distort.operation='SCALE'
    links.new(noise.outputs['Color'],distort.inputs[0]);distort.inputs['Scale'].default_value={'empedrado_irregular':.115,'adoquin_azogue':.026}.get(kind,.012)
    if kind=='empedrado_irregular':
        noise.inputs['Scale'].default_value=4.8
        noise.inputs['Detail'].default_value=3
    add=node('VectorMath',-535,280);add.operation='ADD'
    links.new(uv.outputs['UV'],add.inputs[0]);links.new(distort.outputs[0],add.inputs[1])
    tile=node('TexBrick',-300,300);links.new(add.outputs[0],tile.inputs['Vector'])
    for k,j in [('Color1',a),('Color2',b),('Mortar',c),('Scale',1.0),('Brick Width',w),('Row Height',h),('Mortar Size',s),('Mortar Smooth',.72)]:
        tile.inputs[k].default_value=j
    color=node('MixRGB',-65,480);color.blend_type='MULTIPLY';color.inputs[0].default_value=.35
    links.new(tile.outputs['Color'],color.inputs[1]);links.new(noise.outputs['Fac'],color.inputs[2])
    links.new(color.outputs[0],bs.inputs['Base Color'])
    bump=node('Bump',-70,-140);bump.invert=True
    bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.008
    links.new(tile.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],bs.inputs['Normal'])
    bs.location=(200,230);nodes.get('Material Output').location=(490,240)
    return mat
# El recorte de T01 no cambia. Solo el sombreado y el desarrollo de UV se basan
# en la fotografía de Rastrojo del 11/10/2025 y el ensayo de Arte/Trigo/Firme.
ayuntamiento=root.parent/'Trigo'/'Firme'
def losas(bpy):
    meta=read(ayuntamiento/'Texturas.json')
    plantilla=read(ayuntamiento/'Losas.json')
    assert (meta['w'],meta['h'],meta['ancho_m'],meta['fondo_m'])==(2048,1024,16,8)
    A,T,N=[np.array(plantilla[k],float)for k in 'ATN']
    assert np.allclose([T@T,N@N,T@N],[1,1,0])
    def proyectar(x,y):
        q=np.array([x,y])-A
        return (float((q@T+1)/16),float(1-(q@N+.5)/8))
    mat=bpy.data.materials.new('T01 · Losas del Ayuntamiento')
    mat.diffuse_color=(.55,.45,.37,1)
    mat.use_nodes=True
    mat['sha256_losas']=hashlib.sha256((ayuntamiento/'Losas.json').read_bytes()).hexdigest()
    mat['nota']='Ensayo gráfico de juntas. Rastrojo, 11/10/2025, CC BY-SA 4.0. Ver Arte/Trigo/Firme/Juntas.json.'
    mat['piezas_con_dos_juntas_observadas']=sum(t[-1] for t in plantilla['piezas'])
    aplicar_mapas(bpy,mat,ayuntamiento,'T01',meta,'EXTEND')
    return mat,proyectar

plaza=root.parent/'Plaza'
def zona_plaza(bpy,key):
    meta=read(plaza/'Texturas.json')
    plan=read(plaza/'Modulos.json')
    assert (meta['w'],meta['h'])==(1024,1024)
    A,T,N=[np.array(plan[k],float)for k in 'ATN']
    assert np.allclose([T@T,N@N,T@N],[1,1,0])
    ancho,fondo=meta[key]['ancho_m'],meta[key]['fondo_m']
    assert np.allclose([ancho,fondo],[(plan[key]['ancho']*plan['filas']),(plan[key]['fondo']*plan['columnas'])])
    def proyectar(x,y):
        q=np.array([x,y])-A
        return float((q@T)/ancho),float(1-(q@N)/fondo)
    mat=bpy.data.materials.new(key+' · Adoquines de la plaza')
    mat.diffuse_color=(.22,.221,.208,1)
    mat.use_nodes=True
    mat['sha256_modulos']=hashlib.sha256((plaza/'Modulos.json').read_bytes()).hexdigest()
    mat['periodo_m']=[ancho,fondo]
    mat['nota']=plan['nota']
    aplicar_mapas(bpy,mat,plaza,'Plaza',meta,'REPEAT')
    return mat,proyectar

subida=root.parent/'Subida/Frentes/Bordes/Pavimento'
def firme_subida(bpy):
    meta=read(subida/'Texturas.json')
    assert meta['mascara_sha256']==hashlib.sha256((root.parent/'Subida/firme.json').read_bytes()).hexdigest()
    A=np.asarray(meta['uv_blender_desde_abajo'])
    assert A.shape==(2,3)
    def proyectar(x,y):return tuple(A@[x,y,1.])
    mat=bpy.data.materials.new('ES01 · Empedrado de El Salvador')
    mat.diffuse_color=(.28,.24,.21,1)
    mat.use_nodes=True
    mat['sha256_mascara']=meta['mascara_sha256']
    mat['nota']=meta['limites']
    mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.834
    plano=dict(w=meta['ancho_px'],h=meta['alto_px'],color=meta['rgb']['sha256'],altura=meta['altura']['sha256'],
               altura_m=meta['altura']['escala_mm']*.001,imagen_color=meta['rgb']['archivo'])
    assert plano['altura_m']==.018 or abs(plano['altura_m']-.018)<.00001
    aplicar_mapas(bpy,mat,subida,'ES01',plano,'EXTEND')
    return mat,proyectar

def aplicar_mapas(bpy,mat,carpeta,prefijo,meta,extension):
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    uv=nodes.new('ShaderNodeTexCoord')
    uv.location=(-1050,50)
    bs=nodes.get('Principled BSDF')
    bs.location=(100,220)
    nodes.get('Material Output').location=(490,240)
    for k,j in enumerate(['Color','Rugosidad','Altura']):
        if j=='Rugosidad' and 'rugosidad' not in meta:continue
        f=carpeta/meta.get('imagen_'+j.lower(),j+'.png')
        assert hashlib.sha256(f.read_bytes()).hexdigest()==meta[j.lower()]
        name=prefijo+' · '+j
        im=bpy.data.images.get(name)
        if not im:
            im=bpy.data.images.load(str(f),check_existing=False)
            im.name=name
        im.colorspace_settings.name='sRGB' if j=='Color' else 'Non-Color'
        assert list(im.size)==[meta['w'],meta['h']]
        if not im.packed_file:im.pack()
        im.filepath_raw='//../'+f.relative_to(root.parent).as_posix()
        tex=nodes.new('ShaderNodeTexImage')
        tex.extension=extension
        tex.location=(-730,490-365*k)
        tex.image=im
        tex.label=j+' · '+prefijo
        link(uv.outputs['UV'],tex.inputs['Vector'])
        if j=='Altura':
            bump=nodes.new('ShaderNodeBump')
            bump.location=(-275,-215)
            bump.inputs['Strength'].default_value=1.
            bump.inputs['Distance'].default_value=meta['altura_m']
            link(tex.outputs['Color'],bump.inputs['Height'])
            link(bump.outputs['Normal'],bs.inputs['Normal'])
        else:
            link(tex.outputs['Color'],bs.inputs['Base Color' if j=='Color' else 'Roughness'])

def calzada(bpy,kind):
    clave=claves[kind];meta=read(calzadas/(clave+'.json'))
    assert meta['tipo']==kind and (meta['w'],meta['h'])==(512,512)
    mat=bpy.data.materials.new('Muestra gráfica · '+kind)
    mat.use_nodes=True
    mat['periodo_m']=meta['periodo'];mat['nota']=meta['alcance']
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.66;bs.inputs['Metallic'].default_value=.015
    aplicar_mapas(bpy,mat,calzadas,'Calzada '+clave,meta,'REPEAT')
    return mat

def material_jardin(bpy):
    meta=read(textura_j01)
    for k,v in meta['fuentes'].items():
        assert v==hashlib.sha256((j01.parent/k).read_bytes()).hexdigest()
    mat=bpy.data.materials.new('J01 · Bajo las copas')
    mat.diffuse_color=(.109,.091,.069,1)
    mat.use_nodes=True
    mat['nota']=meta['origen']
    aplicar_mapas(bpy,mat,textura_j01.parent,'J01',meta,'REPEAT')
    nd=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=nd.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=meta['rugosidad_uniforme']
    vm=nd.new('ShaderNodeVertexColor');vm.layer_name='Tinte'
    vm.location=(-653,33)
    mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.;mix.location=(-239,410)
    color=next(n for n in nd if n.type=='TEX_IMAGE'and n.image.name=='J01 · Color')
    link(color.outputs[0],mix.inputs[1]);link(vm.outputs[0],mix.inputs[2]);link(mix.outputs[0],bs.inputs['Base Color'])
    return mat
def colorear_jardin(m,ll):
    """Tinte de jardin.js y UV específicas de la orientación por triángulo."""
    attr=m.color_attributes.new(name='Tinte',type='FLOAT_COLOR',domain='POINT')
    for p,v in zip(m.vertices,attr.data):
        x,y,z=p.co
        f=.18*math.sin(x*1.173+y*.29)+.08*math.sin(y*2.67-x*.28)
        v.color=(.95+.9*f,.98+.54*f,.88+.52*f,1.)
    for cara in m.polygons:
        nx,ny,nz=map(abs,cara.normal)
        if nz>=max(nx,ny):continue
        for j in cara.loop_indices:
            x,y,z=m.vertices[m.loops[j].vertex_index].co
            ll.data[j].uv=((-y if nx>ny else x)/1.86,(z-.004)/1.86)

def tono_lateral(bpy,i):
    folder=adoquin if i=='BA01' else lf02.parent/'Tono'
    prefijo='BA01' if i=='BA01' else 'LF02'
    meta=read(folder/'Texturas.json')
    if i=='BA01':
        patron=read(hiladas)
        assert all(meta[k]==patron[k]for k in ('eje','periodo','origen_uv'))
        assert patron['secciones_sha256']==hashlib.sha256((folder.parent/'Secciones.csv').read_bytes()).hexdigest()
        assert meta['ancho_m']==meta['fondo_m']==patron['periodo']==2.16
    else:assert meta['ancho_m']==meta['fondo_m']==1.82
    mat=bpy.data.materials.new(i+' · '+{'LF02':'Tono intermedio de Los Fueros','BA02':'Banda oeste de la Barbacana','BA01':'Calzada de la Barbacana'}[i])
    mat.diffuse_color=(.289,.247,.201,1.)
    mat.use_nodes=True
    mat['periodo_m']=meta['ancho_m']
    mat['nota']=meta['lectura']if i=='BA01'else read(tonos[i])['estado']
    if i=='BA01':mat['sha256_hiladas']=hashlib.sha256(hiladas.read_bytes()).hexdigest()
    aplicar_mapas(bpy,mat,folder,prefijo,meta,'REPEAT')
    nd=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=nd.get('Principled BSDF')
    vm=nd.new('ShaderNodeVertexColor');vm.layer_name='Tinte';vm.location=(-640,-555)
    mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.;mix.location=(-247,481)
    color=next(n for n in nd if n.type=='TEX_IMAGE'and n.image.name==prefijo+' · Color')
    link(color.outputs[0],mix.inputs[1]);link(vm.outputs['Color'],mix.inputs[2]);link(mix.outputs[0],bs.inputs['Base Color'])
    link(vm.outputs['Alpha'],bs.inputs['Alpha'])
    if hasattr(mat,'surface_render_method'):mat.surface_render_method='DITHERED'
    return mat,lambda x,y:(x/meta['ancho_m'],y/meta['fondo_m'])

def incorporar(bpy,collection,ground):
    from mathutils import Vector
    from losas_carcel import losas_carcel
    patches=np.load(atlas,allow_pickle=False)
    assert patches['sha256'].item()==checksum()
    materials={}
    for r in all_patches():
        i=r['id'];kind=r['tipo'];theta=math.radians(r['azimut']);si=math.sin(theta);co=math.cos(theta)
        if i=='T01':material,proyectar=losas(bpy)
        elif i=='T02':material,proyectar=losas_carcel(bpy)
        elif i in tonos:material,proyectar=tono_lateral(bpy,i)
        elif i=='ES01':material,proyectar=firme_subida(bpy)
        elif i=='J01':
            material=material_jardin(bpy)
            proyectar=lambda x,y:((x*si+y*co)/1.86,(x*co-y*si)/1.86)
        elif i in ('P01','P05'):material,proyectar=zona_plaza(bpy,i)
        elif kind in claves:
            if kind not in materials:materials[kind]=calzada(bpy,kind)
            material=materials[kind];periodo=material['periodo_m']
            proyectar=lambda x,y:((x*si+y*co)/periodo,(x*co-y*si)/periodo)
        else:
            if kind not in materials:materials[kind]=crear_material(bpy,kind)
            material=materials[kind]
            proyectar=lambda x,y:(x*si+y*co,x*co-y*si)
        V=patches['vertices'+i];F=patches['caras'+i]
        coords=[];uv=[]
        for x,y in V.tolist():
            ok,p,_,_=ground.ray_cast(Vector((x,y,180)),Vector((0,0,-1)),distance=220)
            assert ok
            coords.append((x,y,p.z+.004))
            uv.append(proyectar(x,y))
        if 'banda'+i in patches:uv=patches['banda'+i].tolist()
        m=bpy.data.meshes.new('Apariencia · '+i+' · '+kind)
        m.from_pydata(coords,[],F.tolist())
        assert not m.validate() and all(q.normal.z>0 for q in m.polygons)
        m.update()
        ll=m.uv_layers.new(name={**{k:k+' · XY de 1,82 m'for k in tonos},'LF01':'LF01 · progresiva de 3,25 m','BA01':'BA01 · progresiva de 2,16 m','J01':'J01 · plano dominante 1,86 m','ES01':'ES01 · 94,208 × 16,384 m','T01':'T01 · 16 × 8 m','T02':'T02 · 24 × 12 m','P01':'P01 · 3,84 × 3,84 m','P05':'P05 · 3,60 × 3,52 m'}.get(i,'Paño gráfico · '+str(material.get('periodo_m','varios'))+' m'))
        for q in m.loops:ll.data[q.index].uv=uv[q.vertex_index]
        m.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
        if i=='J01':colorear_jardin(m,ll)
        if i in tonos:
            attr=m.color_attributes.new(name='Tinte',type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set('color',patches['tinte'+i].ravel())
        m.materials.append(material)
        o=bpy.data.objects.new(m.name,m);collection.objects.link(o)
        o['fuente']=r['fuente'];o['estado']=r['estado']
        if i in ('BA01','T02'):o['estado']=material['nota']
        o['uso']='Solo gráfico. 4 mm de separación técnica. No usar para colisión ni para medición de altura.'
        o.visible_shadow=False
if __name__=='__main__':recortar()
