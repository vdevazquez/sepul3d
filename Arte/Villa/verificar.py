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
def validar_canales(co):
    import re
    sys.path.insert(0,str(base))
    sys.dont_write_bytecode=True
    import leer_canales
    tabla,previo=leer_canales.cargar()
    local=next(c for c in bpy.data.collections if c.library is None and c.get('fuente')==co)
    assert len(local.objects)==len(co.objects)
    assert len(local.children)==len(co.children)==0
    ren={o['lote_fuente']:o for o in local.objects if o.get('lote_fuente')}
    v=set();nt=tm=npan=nc=0
    for o in co.objects:
        assert o.type=='MESH'
        nombre=re.sub(r'\.\d{3}$','',o.data.materials[0].name)
        if nombre not in ren:
            assert o in s.objects[:] and o in local.objects[:]
            assert nombre not in tabla or not tabla[nombre][3]
            continue
        assert nombre not in v
        v.add(nombre);a=ren[nombre]
        assert a['original_vinculado']==o and a in s.objects[:] and o not in s.objects[:]
        assert a.library is None and not a.hide_render
        assert np.array_equal(np.array(a.matrix_world),np.array(o.matrix_world))
        assert len(a.data.materials)==3 and a.data.materials[0]==o.data.materials[0]
        assert a.data.materials[1].name.startswith('Canales · teja')
        assert a.data.materials[2].name.startswith('Canales · encuentro')
        p,f=leer_canales.malla(o)
        n=a.data;m=np.empty_like(p);t=np.empty_like(f)
        n.vertices.foreach_get('co',m.ravel());n.loops.foreach_get('vertex_index',t.ravel())
        assert np.array_equal(m,p)and np.array_equal(f,t)
        k,uv,tinte=leer_canales.proyectar(o,tabla[nombre],previo['modelos_origen'][nombre])
        assert n.color_attributes.active_color.name=='Color'
        col=n.color_attributes['Cubierta'];assert col.domain=='CORNER'
        c=np.empty_like(tinte);col.data.foreach_get('color',c.ravel())
        u=np.empty_like(uv);n.uv_layers[0].data.foreach_get('uv',u.ravel())
        i=np.empty(len(t),'<i4');n.polygons.foreach_get('material_index',i)
        assert np.isfinite(u).all() and np.array_equal(uv,u)
        assert np.isfinite(c).all() and np.allclose(c,tinte,atol=2.e-6)
        assert np.array_equal((k>0).astype(int)+(k>128).astype(int),i) and sum(i==1)==a['canales']
        assert sum(i==2)==a['solo_color']
        assert len(set(k[k>0]&127))==a['vertientes']
        nt+=int(sum(i==1));nc+=int(sum(i==2));tm+=len(k);npan+=a['vertientes']
    q=dict(con_trama=len(v),paños=npan,orientados=nt,solo_color=nc)
    assert set(ren)==v and all(v==control['canales'][k]==previo[k]for k,v in q.items())
    assert previo['sha256']==control['canales']['sha256']
    info['canales']=q
    print('Canales',q,flush=True)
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
        if 'canales' in control and co.name=='03 · Estudios fotográficos':
            validar_canales(co)
            continue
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
def validar_casco():
    if 'casco' not in control:return
    sys.path.insert(0,str(base))
    sys.dont_write_bytecode=True
    import leer_casco
    piezas={};n=tejas=planos=caras=medidos=0
    assert not any(c.library and c.name.startswith('04 · Cubiertas de ensayo 2025')for c in bpy.data.collections)
    for ob in s.objects:
        if ob.type=='MESH' and not ob.hide_render and ob.get('casco'):
            i=ob['parte'];assert i not in piezas
            piezas[i]=ob
    mx=0.
    for i,tri,(tipo,uv),rgb,npan in leer_casco.caras():
        ob=piezas[i];m=ob.data;nt=int(sum(tipo==2))
        assert ob.name=='Parte_%04d'%i and len(m.polygons)==len(tri) and len(m.materials)==3
        assert len(m.uv_layers)==1 and m.color_attributes.active_color.name=='Tinte'
        assert ('Cubierta'in m.color_attributes)==bool(nt)
        assert ob['planos']==npan and ob['teja']==nt
        assert np.allclose(np.asarray(ob.matrix_world)[:3,:3],np.eye(3))
        v=np.empty(3*len(m.vertices),'<f4');m.vertices.foreach_get('co',v)
        f=np.empty(len(m.loops),'<i4');m.loops.foreach_get('vertex_index',f)
        originales=np.array(ob.matrix_world.translation,dtype=float)+v.reshape(-1,3)[f.reshape(-1,3)]
        desviacion=float(np.max(abs(originales-tri)));mx=max(mx,desviacion)
        assert desviacion<.00001,(i,desviacion)
        u=np.empty(2*len(f),'<f4');m.uv_layers[0].data.foreach_get('uv',u)
        assert np.isfinite(u).all()and np.array_equal(u,uv.ravel())
        indices=np.empty(len(tri),'<i4');m.polygons.foreach_get('material_index',indices)
        assert np.array_equal(indices,tipo)
        # Todo el sólido conserva dos incidencias opuestas por cada arista.
        A=f.reshape(-1,3);B=np.roll(A,1,axis=1)
        edges=np.stack([A,B],axis=-1).reshape(-1,2)
        q,cuenta=np.unique(np.sort(edges,axis=1),return_counts=True,axis=0)
        assert np.all(cuenta==2),(i,len(q),sum(cuenta!=2))
        assert np.all(np.sort((edges[:,0].astype(np.int64)<<32)+edges[:,1])==
                      np.sort((edges[:,1].astype(np.int64)<<32)+edges[:,0]))
        assert abs(ob['cota_inferior']-900-tri[:,:,2].min())<.00001
        n+=1;tejas+=nt;planos+=npan;caras+=len(tri);medidos+=int(nt>0)
    contraste=dict(partes=n,planos=planos,triangulos=caras,caras_teja=tejas,indicacion_teja=medidos)
    assert all(control['casco'][k]==v for k,v in contraste.items())
    assert n==len(piezas)==len(leer_casco.leer('partes'))
    info['casco']=dict(contraste,desfase_maximo_m=mx)
    print('Casco',info['casco'],flush=True)
def sectores():
    validar_casco()
    cuenta=[];arboles={};planos=tejas=muros=con_planos=con_teja=0
    for o in s.objects:
        if o.type!='MESH' or o.hide_render:continue
        info['triangulos_visibles']+=len(o.data.loop_triangles)
        if o.get('casco'):continue
        if 'lote_fuente' in o:
            assert 'canales' in info and o.get('original_vinculado') and 'canales'in o
            continue
        if 'parte'in o and not o.library:
            assert o.name=='Parte_%04d'%o['parte']
            cuenta.append(o['parte'])
            assert len(o.data.uv_layers)==1
            if 'planos'in o:
                assert len(o.data.materials)==3
                if o['planos']>0:con_planos+=1
                planos+=o['planos'];tejas+=o['teja'];muros+=o['medianeras']
                con_teja+=int(o['teja']>0)
                assert sum(f.material_index==2 for f in o.data.polygons)==o['teja']
                assert ('Cubierta' in o.data.color_attributes)==bool(o['teja'])
                if o['teja']:
                    assert o.data.materials[2].name.startswith('Cubierta · indicio')
                    assert o.data.color_attributes['Cubierta'].domain=='POINT'
                    assert o.data.color_attributes.active_color.name=='Tinte'
                    a=np.empty(2*len(o.data.loops),dtype=np.float32)
                    o.data.uv_layers[0].data.foreach_get('uv',a)
                    assert np.isfinite(a).all()
            else:assert len(o.data.materials)==2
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
    if con_planos:
        registro=dict(partes=con_planos,planos=planos,indicacion_teja=con_teja,caras_teja=tejas,medianeras=muros)
        informe=control.get('cubiertas',{})
        if informe:assert registro==informe
        info['cubiertas']=registro
        print('Faldones',registro,flush=True)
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
