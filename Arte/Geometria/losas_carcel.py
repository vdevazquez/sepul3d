"""Aplicación y comprobación de la isla UV única de las losas de T02."""
from pathlib import Path
import math,sys,hashlib,json
import numpy as np
import pavimento as p
datos=p.root.parent/'Referencias/Pavimentos'
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def losas_carcel(bpy):
    meta=p.read(datos/'Texturas.json')
    patron=p.read(datos/'Modulo.json')
    ancho,fondo=patron['ancho_m'],patron['fondo_m']
    assert (meta['w'],meta['h'],meta['ancho_m'],meta['fondo_m'])==(2048,1024,ancho,fondo)
    uv=np.asarray(meta['uv_blender_desde_abajo'])
    assert uv.shape==(2,3) and np.allclose(uv[:,:2]@uv[:,:2].T,np.diag([ancho**-2,fondo**-2]))
    def proyectar(x,y):return tuple(uv@[x,y,1.])
    mat=bpy.data.materials.new('T02 · Losas de la Cárcel')
    mat.diffuse_color=(.51,.424,.358,1.)
    mat.use_nodes=True
    mat['sha256_trazado']=sha(datos/'Modulo.json')
    mat['nota']=patron['estado']
    p.aplicar_mapas(bpy,mat,datos,'T02',meta,'EXTEND')
    return mat,proyectar
def comprobar_t02(escena):
    obj=next(o for o in escena.objects if o.name.startswith('Apariencia · T02 ·'))
    meta=p.read(datos/'Texturas.json')
    patron=p.read(datos/'Modulo.json')
    ficheros={k:sha(datos/k)for k in ['Modulo.json','Texturas.json','Color.png','Altura.png','Rugosidad.png']}
    m=obj.data;mat=m.materials[0]
    assert mat['sha256_trazado']==ficheros['Modulo.json']
    mapas={}
    for tex in (n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'):
        im=tex.image
        assert tex.extension=='EXTEND' and im.packed_file and list(im.size)==[2048,1024]
        key=im.name.split(' · ')[-1]
        assert hashlib.sha256(im.packed_file.data).hexdigest()==meta[key.lower()]==ficheros[key+'.png']
        mapas[key]=im.colorspace_settings.name
        assert mapas[key]==('sRGB'if key=='Color'else'Non-Color')
    assert set(mapas)=={'Color','Altura','Rugosidad'}
    bump=next(q for q in mat.node_tree.nodes if q.type=='BUMP')
    assert abs(bump.inputs['Distance'].default_value-meta['altura_m'])<1.e-7
    xy=np.array([(obj.matrix_world@v.co)[:2]for v in m.vertices])
    caras=np.array([p.vertices[:]for p in m.polygons])
    atlas=np.load(p.atlas,allow_pickle=False)
    assert np.array_equal(xy,atlas['verticesT02']) and np.array_equal(caras,atlas['carasT02'])
    a,t,n=(np.array(patron[k])for k in 'ATN')
    w,h=patron['ancho_m'],patron['fondo_m']
    assert np.allclose([t@t,n@n,t@n],[1.,1.,0.])
    # El signo de la segunda coordenada cambia al pasar de la plantilla a Blender.
    correcto=np.c_[((xy-a)@t-patron['u0'])/w,1.-((xy-a)@n-patron['v0'])/h]
    assert correcto.min()>0 and correcto.max()<1
    uv=np.array([u.uv[:]for u in m.uv_layers.active.data])
    ix=np.array([q.vertex_index for q in m.loops])
    assert len(uv)==len(ix)==len(caras)*3
    err=np.linalg.norm((uv-correcto[ix])*[meta['w'],meta['h']],axis=1)
    assert err.max()<.002
    # Invertibilidad del área de textura y conservación de la orientación.
    u=uv.reshape(-1,3,2)
    v=xy[caras]
    a_uv=np.linalg.det(u[:,1:,:]-u[:,:1,:])*.5*w*h
    a_xy=np.linalg.det(v[:,1:,:]-v[:,:1,:])*.5
    assert a_uv.min()>0 and a_xy.min()>0 and abs(a_uv.sum()-a_xy.sum())<.0001
    return dict(archivos=ficheros,anchura_m=w,fondo_m=h,altura_m=meta['altura_m'],vertices=len(xy),
        triangulos=len(caras),bucles_uv=len(ix),error_uv_max_px=round(float(err.max()),7),
        uv_min=uv.min(0).round(7).tolist(),uv_max=uv.max(0).round(7).tolist(),
        rgb=mapas,malla_xy_m2=round(float(a_xy.sum()),6),desarrollo_m2=round(float(a_uv.sum()),6))
