"""Verifica T01 en la escena ya guardada. Llamado desde verificar_montaje.py."""
from pathlib import Path
import math,json,hashlib
import numpy as np
from mathutils import Vector

def comprobar_t01(bpy,scene):
    root=Path(__file__).parent.resolve()
    folder=root.parent/'Trigo'/'Firme'
    read=lambda p: json.loads(p.read_text(encoding='utf-8'))
    files={f:hashlib.sha256((folder/f).read_bytes()).hexdigest()
           for f in ('Losas.json','Juntas.json','Texturas.json','Optica.json','Color.png','Rugosidad.png','Altura.png')}
    lot=read(folder/'Losas.json')
    meta=read(folder/'Texturas.json')
    marks=read(folder/'Juntas.json')
    A,T,N=[np.asarray(lot[k])for k in 'ATN']
    com=next(o for o in scene.objects if o.name.startswith('C76 ·'))
    surface=next(o for o in scene.objects if o.name.startswith('Apariencia · T01 ·'))
    actor=surface.data
    material=actor.materials[0]
    assert material['sha256_losas']==files['Losas.json']
    assert material['piezas_con_dos_juntas_observadas']==marks['n_apoyadas']
    assert com['sha256_optica']==files['Optica.json']
    textures=[n.image for n in material.node_tree.nodes if n.type=='TEX_IMAGE']
    assert len(textures)==3
    assert abs(next(n for n in material.node_tree.nodes if n.type=='BUMP').inputs['Distance'].default_value-.006)<1e-7
    packed={}
    for im in textures:
        assert im.packed_file and list(im.size)==[2048,1024]
        k=im.name.split(' · ')[-1]
        assert hashlib.sha256(im.packed_file.data).hexdigest()==meta[k.lower()]==files[k+'.png']
        packed[k]=im.colorspace_settings.name
        assert packed[k]==('sRGB' if k=='Color' else 'Non-Color')
    xy=np.array([(surface.matrix_world@v.co)[:2]for v in actor.vertices],float)
    id0=int(np.argmin(np.linalg.norm(xy-A,axis=1)))
    assert np.linalg.norm(xy[id0]-A)<1e-5
    st=np.stack([((xy-A)@T+1)/16,1-((xy-A)@N+.5)/8],axis=1)
    assert st.min()>0 and st.max()<1
    uv=np.asarray([q.uv[:]for q in actor.uv_layers.active.data])
    ids=np.asarray([q.vertex_index for q in actor.loops])
    err=np.linalg.norm((st[ids]-uv)*np.array([2048,1024]),axis=1)
    assert err.max()<.002
    deps=bpy.context.evaluated_depsgraph_get()
    projection=com.calc_matrix_camera(deps,x=1280,y=721,scale_x=1,scale_y=1)@com.matrix_world.inverted()
    def project(p):
        x,y,z,d=projection@Vector((*p,1.))
        return np.array([640*(1+x/d),360.5*(1-y/d)])
    def point(s,d):
        p=A+s*T+d*N
        ok,hit,_,_=surface.ray_cast(Vector((*p,120.)),Vector((0,0,-1)),distance=80.)
        assert ok
        return hit
    focal=com.data.lens*1280/36
    image_origins=np.asarray(marks['origen_px'])
    controls=[]
    for i,mark in enumerate(marks['hileras']):
        d=mark['d_m']
        compare=[]
        for pt in mark['pixeles']:
            measured=(image_origins+np.asarray(pt))*np.array([1280/4000,721/2252])
            ray=com.matrix_world.to_quaternion()@Vector(((measured[0]-640)/focal,(360.5-measured[1])/focal,-1))
            ok,hit,_,_=surface.ray_cast(com.location,ray.normalized(),distance=80.)
            if not ok:continue
            s=float((np.array(hit.xy)-A)@T)
            proj=project(point(s,d))
            compare.append([s,*measured,*proj,np.linalg.norm(proj-measured)])
        if compare:
            err_p=np.asarray(compare)[:,-1]
            controls.append(dict(fila=i+1,d_m=d,v_UV=round(1-(d+.5)/8,7),
                n=len(compare),mediana_desfase_px=round(float(np.median(err_p)),4),
                maximo_desfase_px=round(float(np.max(err_p)),4),
                s_u_v_originales_u_v_proyectados_desfase_px=np.asarray(compare).round(4).tolist()))
    joint=next(q for q in controls if q['fila']==5)
    assert abs(joint['d_m']-2.125)<.01 and joint['n']>=5 and joint['mediana_desfase_px']<8
    summary=dict(archivos=files,empaquetados=packed,piezas_con_margen=len(lot['piezas']),
                 piezas_apoyadas=marks['n_apoyadas'],vertices=len(xy),triangulos=len(actor.polygons),
                 uv_min=uv.min(axis=0).round(7).tolist(),uv_max=uv.max(axis=0).round(7).tolist(),
                 ancla=dict(esperado_XY=A.tolist(),vertice=id0,uv=st[id0].round(8).tolist(),
                            error_m=round(float(np.linalg.norm(xy[id0]-A)),8)),
                 error_uv_max_px=round(float(err.max()),7),
                 filas=controls,procedencia=marks['imagen'],
                 alcance='Comprobación de empaquetado y correspondencia gráfica. El suelo visible se eleva 4 mm por razones técnicas y usa el recorte actual. La junta central se compara en la misma vista que permitió estimar su posición. Sin control independiente en calle.')
    (root/'control_T01.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('T01',len(xy),len(uv),float(err.max()),'fila 5',joint['mediana_desfase_px'])

def comprobar_plaza(bpy,scene):
    """Prueba las coordenadas del adoquín y las tres texturas compartidas tras abrir el estudio."""
    root=Path(__file__).parent.resolve()
    folder=root.parent/'Plaza'
    read=lambda p:json.loads(p.read_text(encoding='utf-8'))
    files={f:hashlib.sha256((folder/f).read_bytes()).hexdigest()for f in
           ['Color.png','Rugosidad.png','Altura.png','Texturas.json','Modulos.json']}
    M=read(folder/'Modulos.json');meta=read(folder/'Texturas.json')
    A,T,N=[np.array(M[k])for k in 'ATN']
    assert np.allclose([T@T,N@N,T@N],[1,1,0])
    report=dict(archivos=files,origen=A.tolist(),T=T.tolist(),N=N.tolist(),
                observacion='Control de UV y empaquetado. Despiece provisional de módulo medio, sin validez para situar una piedra real.')
    packed={}
    geom=np.load(root/'paños.npz',allow_pickle=False)
    for K in ['P01','P05']:
        obj=next(o for o in scene.objects if o.name.startswith('Apariencia · '+K+' ·'))
        mesh=obj.data
        mat=mesh.materials[0]
        assert mat['sha256_modulos']==files['Modulos.json']
        nodes=mat.node_tree.nodes
        imgs=[q for q in nodes if q.type=='TEX_IMAGE']
        assert len(imgs)==3
        bump=next(q for q in nodes if q.type=='BUMP')
        assert abs(bump.inputs['Distance'].default_value-.0075)<1e-8
        for tex in imgs:
            im=tex.image
            assert tex.extension=='REPEAT' and im.packed_file
            assert list(im.size)==[1024,1024]
            key=im.name.split(' · ')[-1]
            assert hashlib.sha256(im.packed_file.data).hexdigest()==meta[key.lower()]==files[key+'.png']
            assert im.colorspace_settings.name==('sRGB'if key=='Color'else'Non-Color')
            if key in packed:assert im.as_pointer()==packed[key].as_pointer()
            else:packed[key]=im
        xy=np.array([(obj.matrix_world@v.co)[:2]for v in mesh.vertices])
        assert np.array_equal(xy,geom['vertices'+K])
        assert len(mesh.polygons)==len(geom['caras'+K])
        wh=np.array([meta[K]['ancho_m'],meta[K]['fondo_m']])
        assert np.allclose(wh,[3.84,3.84]if K=='P01'else[3.60,3.52])
        st=np.column_stack(((xy-A)@T/wh[0],1-(xy-A)@N/wh[1]))
        uv=np.array([q.uv[:]for q in mesh.uv_layers.active.data])
        ids=np.array([v.vertex_index for v in mesh.loops])
        err=np.linalg.norm(st[ids]-uv,axis=1)*1024
        assert err.max()<.002
        assert np.ptp(uv,axis=0).min()>1.
        report[K]=dict(vertices=len(xy),triangulos=len(mesh.polygons),bucles_uv=len(ids),
                       repeticion_en_m=wh.round(6).tolist(),error_uv_max_px=round(float(err.max()),7),
                       uv_min=uv.min(axis=0).round(6).tolist(),uv_max=uv.max(axis=0).round(6).tolist())
    report['empaquetados']={k:t.colorspace_settings.name for k,t in packed.items()}
    report['relieve_m']=.0075
    (root/'control_P01_P05.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def comprobar_subida(bpy,scene):
    """Comprueba ambas imágenes y las UV, con eje U NO y eje V NE."""
    root=Path(__file__).parent.resolve()
    folder=root.parent/'Subida/Frentes/Bordes/Pavimento'
    files={f:hashlib.sha256((folder/f).read_bytes()).hexdigest()for f in ['Texturas.json','RGB.png','Altura.png']}
    meta=json.loads((folder/'Texturas.json').read_text(encoding='utf-8'))
    obj=next(o for o in scene.objects if o.name.startswith('Apariencia · ES01 ·'))
    mesh=obj.data;mat=mesh.materials[0]
    assert mat['sha256_mascara']==meta['mascara_sha256']
    nodes=mat.node_tree.nodes
    imgs=[q for q in nodes if q.type=='TEX_IMAGE']
    assert len(imgs)==2
    bump=next(q for q in nodes if q.type=='BUMP')
    assert abs(bump.inputs['Distance'].default_value-.018)<1.e-8
    for tex in imgs:
        im=tex.image
        assert tex.extension=='EXTEND' and im.packed_file
        assert list(im.size)==[4096,1024]
        key='RGB' if im.name.endswith(' · Color') else 'Altura'
        assert hashlib.sha256(im.packed_file.data).hexdigest()==meta[key.lower()]['sha256']==files[key+'.png']
        assert im.colorspace_settings.name==('sRGB'if key=='RGB'else'Non-Color')
    xy=np.array([(obj.matrix_world@v.co)[:2]for v in mesh.vertices])
    geom=np.load(root/'paños.npz',allow_pickle=False)
    assert np.array_equal(xy,geom['verticesES01'])
    assert len(mesh.polygons)==len(geom['carasES01'])
    st=np.column_stack([((xy@meta['eje_'+d])-meta['min_'+d+'_m'])/meta[w+'_m']for d,w in [('u','ancho'),('v','alto')]])
    uv=np.array([q.uv[:]for q in mesh.uv_layers.active.data])
    ids=np.array([v.vertex_index for v in mesh.loops])
    err=np.linalg.norm((st[ids]-uv)*[4096,1024],axis=1)
    assert err.max()<.002 and uv.min()>0 and uv.max()<1
    record=dict(archivos=files,mascara_sha256=meta['mascara_sha256'],vertices=len(xy),triangulos=len(mesh.polygons),
        bucles_uv=len(ids),relieve_m=.018,error_uv_max_px=round(float(err.max()),7),
        uv_min=uv.min(axis=0).round(6).tolist(),uv_max=uv.max(axis=0).round(6).tolist())
    (root/'control_ES01.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def comprobar_muro(land):
    root=Path(__file__).parent.resolve()
    meta=json.loads((root/'control_terreno.json').read_text(encoding='utf8'))['rotura_barbacana']['material']
    mesh=land.data
    mat=mesh.materials[meta['material']]
    idx=mesh.materials.find(mat.name)
    labels=np.empty(len(mesh.polygons),dtype='i')
    mesh.polygons.foreach_get('material_index',labels)
    ids=np.flatnonzero(labels==idx)
    assert len(ids)==324==meta['caras'] and mat.use_nodes
    imgs=[q for q in mat.node_tree.nodes if q.type=='TEX_IMAGE']
    assert len(imgs)==2
    for tex in imgs:
        im=tex.image
        assert tex.extension=='EXTEND' and im.packed_file
        assert im.colorspace_settings.name=='Non-Color'
        expected=meta['texturas'][im.name.split(' · ')[-1]+'.png']
        assert hashlib.sha256(im.packed_file.data).hexdigest()==expected
    bump=next(q for q in mat.node_tree.nodes if q.type=='BUMP')
    assert abs(bump.inputs['Distance'].default_value-.058)<1.e-8
    q=json.loads((root/'Barbacana/Muro/Perfil.json').read_text(encoding='utf8'))
    A,T=[np.array(q[k])for k in ('O','T')]
    est=mesh.uv_layers[meta['uv']].data
    errors=[]
    for i in ids:
        for j in mesh.polygons[int(i)].loop_indices:
            p=mesh.vertices[mesh.loops[j].vertex_index].co
            uv=[(p[:2]-A)@T/(88./3),(p.z-75.5)/(44./3)]
            errors.append(float(np.linalg.norm((np.array(est[j].uv)-uv)*[2048,1024])))
    assert max(errors)<.002
    return dict(caras=len(ids),relieve_m=.058,bucles_uv=len(errors),error_uv_max_px=round(max(errors),8),mapas=meta['texturas'])

def comprobar_jardin(scene):
    root=Path(__file__).parent.resolve()
    meta=json.loads((root/'Jardin/Texturas.json').read_text(encoding='utf8'))
    p=json.loads((root.parent/'Precision/Paso591/J01.json').read_text(encoding='utf8'))
    obj=next(o for o in scene.objects if o.name.startswith('Apariencia · J01 ·'))
    mesh=obj.data;mat=mesh.materials[0]
    textures=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE']
    assert len(textures)==2
    for n in textures:
        name=n.image.name.split(' · ')[-1].lower()
        assert n.image.packed_file and n.extension=='REPEAT' and name in ('color','altura')
        assert list(n.image.size)==[256,256]
        assert n.image.colorspace_settings.name==('sRGB'if name=='color'else'Non-Color')
        assert hashlib.sha256(n.image.packed_file.data).hexdigest()==meta[name]
    bump=next(n for n in mat.node_tree.nodes if n.type=='BUMP')
    assert abs(bump.inputs['Distance'].default_value-.017)<.000001
    colors=mesh.color_attributes['Tinte']
    assert len(colors.data)==len(mesh.vertices)
    uv=mesh.uv_layers.active
    s,c=math.sin(math.radians(p['azimut'])),math.cos(math.radians(p['azimut']))
    err=[];escarpe=0
    for face in mesh.polygons:
        nx,ny,nz=map(abs,face.normal)
        lateral=nz<max(nx,ny)
        escarpe+=int(lateral)
        for j in face.loop_indices:
            x,y,z=mesh.vertices[mesh.loops[j].vertex_index].co
            st=((-y if nx>ny else x),z-.004) if lateral else (x*s+y*c,x*c-y*s)
            err.append(float(np.linalg.norm(np.asarray(st)/1.86-np.asarray(uv.data[j].uv))*256))
    assert max(err)<.002 and escarpe>0
    return dict(caras=len(mesh.polygons),en_escarpe=escarpe,vertices=len(mesh.vertices),
        minimo_informacion='Apariencia estimada. Sin inventario botánico ni superficie de paso delimitada.',
        UV_max_px=round(max(err),7),sha256=meta['fuentes'])

def comprobar_calzadas(scene):
    import pavimento as p
    paños={r['id']:r for r in p.all_patches()}
    ar=np.load(p.atlas,allow_pickle=False)
    control={}
    for obj in scene.objects:
        if not obj.name.startswith('Apariencia · '):continue
        i=obj.name.split(' · ')[1];modelo=paños[i]
        if i in ('P01','P05','T01','T02','ES01','J01')or modelo['tipo']not in p.claves:continue
        m=obj.data;mat=m.materials[0];clave=p.claves[modelo['tipo']]
        meta=p.read(p.calzadas/(clave+'.json'))
        uv=m.uv_layers.active.data
        lbl=[];errors=[]
        if 'banda'+i in ar:ref=ar['banda'+i]
        else:
            theta=np.deg2rad(modelo['azimut']);si,co=np.sin(theta),np.cos(theta)
            ref=ar['vertices'+i]@np.array([[si,co],[co,-si]])/meta['periodo']
        for bucle,r in zip(m.loops,uv):
            errors.append(np.linalg.norm((np.array(r.uv)-ref[bucle.vertex_index])*[meta['w'],meta['h']]))
        assert len(errors)==len(m.loops)and max(errors)<.0025,(i,max(errors))
        for tex in (n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'):
            im=tex.image;key=im.name.split(' · ')[-1].lower()
            assert tex.extension=='REPEAT'and im.packed_file
            assert im.colorspace_settings.name==('sRGB'if key=='color'else'Non-Color')
            assert hashlib.sha256(im.packed_file.data).hexdigest()==meta[key]
            lbl.append(key)
        assert set(lbl)=={'color','altura'}
        control[i]=dict(tipo=modelo['tipo'],periodo_m=meta['periodo'],error_uv_max_px=round(float(max(errors)),7),
            bucles_uv=len(errors),mapas=[meta['color'],meta['altura']],banda='banda'+i in ar)
    assert control['LF01']['banda']
    return control

def comprobar_tono(scene,i):
    import pavimento as p
    obj=next(o for o in scene.objects if o.name.startswith('Apariencia · '+i+' ·'))
    m=obj.data
    fondo=p.read(p.tonos[i])
    folder=p.adoquin if i=='BA01' else p.lf02.parent/'Tono'
    info=p.read(folder/'Texturas.json')
    mat=m.materials[0]
    assert mat['periodo_m']==info['ancho_m']==info['fondo_m']==(2.16 if i=='BA01' else 1.82)
    mapas={}
    for tex in (n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'):
        im=tex.image;k=im.name.split(' · ')[-1].lower()
        assert tex.extension=='REPEAT'and im.packed_file
        assert list(im.size)==[info['w'],info['h']]
        assert im.colorspace_settings.name==('sRGB'if k=='color'else'Non-Color')
        mapas[k]=hashlib.sha256(im.packed_file.data).hexdigest()
        assert mapas[k]==info[k]
    assert set(mapas)=={'color','altura','rugosidad'}
    bump=next(n for n in mat.node_tree.nodes if n.type=='BUMP')
    assert abs(bump.inputs['Distance'].default_value-info['altura_m'])<1e-7
    bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    assert bsdf.inputs['Alpha'].is_linked
    uv=m.uv_layers.active.data
    colores=np.array([d.color[:] for d in m.color_attributes['Tinte'].data])
    xy=np.array([v.co[:2] for v in m.vertices])
    ab=np.array(fondo['borde_difuso'])
    v=ab[1:]-ab[:-1];rel=xy[:,None]-ab[:-1]
    u=((rel*v).sum(2)/(v*v).sum(1).clip(1.e-12)).clip(0,1)
    d=np.linalg.norm(rel-u[:,:,None]*v,axis=2).min(1)
    t=np.minimum(1,d/fondo['desvanecer'])
    alfa=t*t*(3-2*t)
    x,y=xy.T
    f=.91+.047*np.sin(x*1.72+np.cos(y*.68))+.026*np.cos(y*2.7+x)
    delta=np.abs(np.c_[f,f,f,alfa]-colores).max()
    control={}
    if i=='BA01':
        from banda_calzada import comprobar
        atlas=np.load(p.atlas,allow_pickle=False)
        caras=np.array([q.vertices[:] for q in m.polygons])
        vi=np.array([b.vertex_index for b in m.loops])
        assert np.array_equal(xy,atlas['verticesBA01'])
        assert np.array_equal(caras,atlas['carasBA01'])
        assert np.array_equal(colores,atlas['tinteBA01'])
        assert mat['sha256_hiladas']==hashlib.sha256(p.hiladas.read_bytes()).hexdigest()
        real=np.array([q.uv[:]for q in uv])
        esperado=atlas['bandaBA01'][vi]
        err=np.linalg.norm((real-esperado)*[info['w'],info['h']],axis=1).max()
        por_vertice=np.empty_like(xy)
        por_vertice[vi]=real
        assert np.array_equal(por_vertice[vi],real)
        curva=comprobar(xy,caras,por_vertice,p.read(p.hiladas))
        assert curva['caras_invertidas']==0 and curva['error_inverso_m'][-1]<.00001
        assert curva['error_centro_max_m']<.004
        control=dict(desarrollo=curva,sha256_hiladas=mat['sha256_hiladas'])
    else:err=max(np.linalg.norm(np.array(t.uv)-xy[b.vertex_index]/1.82)*info['w']for b,t in zip(m.loops,uv))
    assert err<.002 and delta<1e-6 and np.ptp(alfa)>.99
    sha=lambda r:hashlib.sha256(r.read_bytes()).hexdigest()
    return dict(vertices=len(m.vertices),triangulos=len(m.polygons),mapas=mapas,sha256={r.name:sha(r)for r in [p.tonos[i],folder/'Texturas.json',p.mezcla]},
        error_uv_max_px=round(float(err),7),error_rgba_max=round(float(delta),10),desvanecer_m=fondo['desvanecer'],
        vertices_mezcla=int(np.sum((alfa>.001)&(alfa<.999))),altura_m=info['altura_m'],**control)
