"""Blender en segundo plano. Verificar el montaje YA guardado y, si se piden,
calcular imágenes desde las mismas cámaras que la visita libre.
blender -b Arte/Villa/Estudio_Villa.blend --python-exit-code 1 --python Arte/Villa/verificar.py -- CARPETA [V00 P18 ...]
"""
from pathlib import Path
import numpy as np
from mathutils import Vector
import bpy,sys,hashlib,time,json,os
s=bpy.context.scene
base=Path(__file__).resolve().parent
f=Path(bpy.data.filepath)
dest=Path(sys.argv[sys.argv.index('--')+1]);dest.mkdir(exist_ok=True,parents=True)
renders=sys.argv[sys.argv.index('--')+2:]
def sha(p):
    with open(p,'rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
control=json.loads(f.with_suffix('.json').read_bytes())
entrada=Path(os.environ.get('LIENZO',base/'Exterior/Lienzo.json'))
datos=json.loads(entrada.read_bytes())
firma=sha(f)
assert control['sha256']==firma
info={'escena':s.name,'sha256':firma,'version':bpy.app.version_string,'bibliotecas':[],'referencias':[],'estaciones':[],'suelo':{},'plantacion':{},'triangulos_visibles':0}
def incluir():
    assert s.unit_settings.scale_length==1 and s.unit_settings.system=='METRIC'
    for b in bpy.data.libraries:
        r=Path(bpy.path.abspath(b.filepath))
        assert b.filepath.startswith('//')and r.is_file()and sha(r)==control['fuentes'][r.name],(r,b.filepath)
        info['bibliotecas'].append(r.name)
    assert sorted(info['bibliotecas'])==sorted(control['fuentes'])
    for n in bpy.data.images:
        if n.source!='FILE' or not n.filepath:continue
        nombre=Path(n.filepath).name
        if n.packed_file:
            h=hashlib.sha256(n.packed_file.data).hexdigest()
        else:
            p=Path(bpy.path.abspath(n.filepath,library=n.library))
            if not (p.is_file()and n.filepath.startswith('//')):print('Falta',n.name,p,n.filepath,flush=True)
            assert p.is_file()and n.filepath.startswith('//')
            h=sha(p)
            if n.library is None:assert h==control['texturas'][nombre]
        assert min(n.size)>0 and not n.is_missing,n.name
        info['referencias'].append([nombre,n.library and Path(n.library.filepath).name,bool(n.packed_file),list(n.size),h])
    for q in control['lotes']:
        co=next(c for c in bpy.data.collections if c.library and Path(c.library.filepath).name==q['archivo'] and c.name==q['coleccion'])
        assert len(co.all_objects)==q['objetos'] and sum(len(o.data.loop_triangles)for o in co.all_objects if o.type=='MESH')==q['triangulos']
        for o in co.all_objects:
            assert o in s.objects[:],o.name
            if o.type=='MESH':assert len(o.data.vertices)>0 and all(m is not None for m in o.data.materials)
    print('Referencias',len(info['bibliotecas']),len(info['referencias']),flush=True)
def superficie():
    a=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
    b=next(o for o in s.objects if o.name.startswith('Control bajo'))
    assert b.hide_render and b.hide_viewport and not a.hide_render
    for o,etiqueta in [(a,''),(b,'Fisica')]:
        m=o.data
        for cantidad,formato,partes,clave,grupo,prop in [
            (len(m.vertices),'<f4',3,'XYZ',m.vertices,'co'),
            (len(m.loops),'<i4',1,'Tri'if etiqueta else 'Triangulos',m.loops,'vertex_index')]:
            x=np.empty(cantidad*partes,dtype=formato)
            grupo.foreach_get(prop,x)
            h=hashlib.sha256(memoryview(x)).hexdigest()
            assert h==datos['archivos']['Lienzo_'+etiqueta+clave+'.bin'],(h,etiqueta,clave)
            info['suelo'][etiqueta+clave]=h
        assert np.allclose(np.array(o.matrix_world),np.eye(4))
    assert len(a.data.polygons)==control['malla']['triangulos']
    print('Suelo',len(a.data.vertices),len(a.data.polygons),flush=True)
def sectores():
    cuenta=[];arboles={}
    for o in s.objects:
        if o.type!='MESH' or o.hide_render:continue
        info['triangulos_visibles']+=len(o.data.loop_triangles)
        if 'parte'in o and not o.library:
            assert o.name=='Parte_%04d'%o['parte']
            cuenta.append(o['parte'])
            assert len(o.data.uv_layers)==1 and len(o.data.materials)==2
            assert abs(o.location.z+900-o['cota_inferior'])<.00005
        if 'índices' in o:
            k=o.name.split(' · ')[0]
            assert len(o.data.uv_layers)==1
            arboles.setdefault(k,[]).extend(o['índices'])
    for k,j in arboles.items():
        assert len(j)==len(set(j))==control['plantacion'][k]['grupos']
        info['plantacion'][k]=len(j)
    assert len(cuenta)==len(set(cuenta))==control['volumenes']['objetos']
    assert set(datos['puente']['superposicion'])<=set(cuenta)
    info['cuerpos_propios']=len(cuenta)
    assert info['plantacion']['Copa']==datos['puente']['vegetacion']['copas']
    print('Volúmenes',len(cuenta),'Vegetación',info['plantacion'],'Triángulos',info['triangulos_visibles'],flush=True)
def camaras():
    lst={}
    for i,c in enumerate(control['camara'],1):
        m=s.timeline_markers[c['nombre']]
        o=m.camera
        assert m.frame==i and o.name==c['nombre']
        assert o.data.type==c['tipo']
        co=o.matrix_world.translation;rot=o.matrix_world.to_quaternion()@Vector((0,0,-1))
        dist=(co-Vector(c['xyz'])).length;desv=(rot-Vector(c['direccion'])).length
        assert dist<.00015 and desv<.00001
        info['estaciones'].append([o.name,[float(a)for a in co],dist,desv])
        lst[o.name[:3]]=i
    return lst
incluir();superficie();sectores();lista=camaras()
(dest/'Reapertura.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Verificado',len(info['estaciones']),flush=True)
if renders:
    t=time.monotonic()
    s.cycles.samples=int(os.environ.get('MUESTRAS',4))
    s.render.resolution_percentage=int(os.environ.get('ESCALA',58))
    s.render.image_settings.file_format='PNG'
    s.render.use_persistent_data=True
    if 'DENOISE'in os.environ:s.cycles.use_denoising=True
    if 'TRABAJO'in os.environ:s.render.threads=int(os.environ['TRABAJO'])
    for nombre in renders:
        s.frame_set(lista[nombre])
        assert s.camera.name.startswith(nombre)
        s.node_tree.nodes['Perspectiva atmosférica'].inputs[1].default_value=0 if nombre=='V01'else .424
        s.render.filepath=str(dest/(nombre+'.png'))
        bpy.ops.render.render(write_still=True)
        print('Vista',nombre,time.monotonic()-t,flush=True)

