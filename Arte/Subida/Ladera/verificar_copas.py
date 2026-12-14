"""Verificar el .blend autónomo, alfa de la textura propia y el GLB tras abrirlo en Blender."""
from pathlib import Path
import bpy,sys,struct,hashlib,base64,json,os
import numpy as np
S=Path(__file__).resolve().parent
R=Path(os.environ.get('SALIDA',S)).resolve()
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text('utf8'))
def guardar(p,v):(R/p).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=lambda t:t.tolist())+'\n')
def comprobar(datos):
    glb=R/'RamajeMargen_UE.glb';blend=R/'Ramaje.blend'
    salida=dict(blender=bpy.app.version_string,blend_sha256=sha(blend),ue_sha256=sha(glb),fuentes={'ramaje.js':sha(S/'ramaje.js'),'Ramaje.json':sha(S/'Ramaje.json')})
    d=leer(datos);q=d['niveles'][0]
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    co=bpy.data.collections['Ramaje Margen']
    assert len(co.objects)==3 and len(bpy.context.scene.objects)==3
    assert co['modulo']==salida['fuentes']['ramaje.js'] and co['datos']==salida['fuentes']['Ramaje.json']
    nombres=['Madera','Follaje','Relleno'];partes={}
    for i,nom in enumerate(nombres):
        o=co.objects['Ramaje Margen · '+nom];m=o.data
        referencia=np.asarray(d['ramas']['xyz']if i==0 else q['grupos'][i-1]).reshape(-1,3)
        v=np.asarray([tuple(o.matrix_world@v.co)for v in m.vertices])
        delta=np.max(np.abs(v-referencia))
        assert delta<.000012,delta
        assert m.color_attributes['Color']is not None and m.uv_layers['UVMap']is not None
        partes[nom]=dict(vertices=len(v),triangulos=len(m.polygons),delta_max_xyz_m=round(delta,8),sombra=o.visible_shadow)
    imagen=bpy.data.images['Ramaje Margen · Máscara y nervaduras procedimentales']
    assert imagen.packed_file and list(imagen.size)==[256,256]
    array=np.array(imagen.pixels[:]).reshape(-1,4)
    mascara=np.frombuffer(base64.b64decode(d['alpha']),dtype=np.uint8)>86
    diferencia=int(((array[:,3]>.34)!=mascara).sum())
    assert diferencia==0,diferencia
    salida['blend']=partes;salida['texeles_alfa_diferentes']=diferencia
    b=glb.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n])
    def acc(k):
        a=g['accessors'][k];bf=g['bufferViews'][a['bufferView']]
        ncol={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']]
        typ={5126:'<f4',5121:'<u1',5123:'<u2',5125:'<u4'}[a['componentType']]
        return np.frombuffer(b,dtype=typ,count=a['count']*ncol,offset=28+n+bf.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,ncol)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
    assert len(g['nodes'])==len(g['meshes'])==3
    salida['ue']={}
    for node in g['nodes']:
        assert not {'translation','rotation','scale','matrix'}.intersection(node)
        o=bpy.data.objects[node['name']]
        pp=g['meshes'][node['mesh']]['primitives']
        assert len(pp)==1
        p=pp[0];attrs=p['attributes']
        assert {'POSITION','NORMAL','TEXCOORD_0','COLOR_0'}<=set(attrs)
        v=acc(attrs['POSITION']);idx=acc(p['indices']).reshape(-1,3)
        assert np.isfinite(v).all() and np.isfinite(acc(attrs['NORMAL'])).all()
        assert np.isfinite(acc(attrs['COLOR_0'])).all()and np.isfinite(acc(attrs['TEXCOORD_0'])).all()
        area=np.linalg.norm(np.cross(v[idx[:,1]]-v[idx[:,0]],v[idx[:,2]]-v[idx[:,0]]),axis=1)*.5
        assert area.min()>0.
        original=v[:,[0,2,1]]*[1.,-1.,1.]
        xyz=np.asarray([tuple(o.matrix_world@vert.co)for vert in o.data.vertices])
        delta=np.max(np.abs(xyz-original))
        assert delta<.000012,delta
        salida['ue'][node['name']]=dict(vertices=len(v),triangulos=len(idx),area_min_m2=round(float(area.min()),9),delta_max_xyz_m=round(delta,8),doble_cara=g['materials'][p['material']].get('doubleSided',False))
    guardar('Intercambio.json',salida)
    print(salida)
if __name__=='__main__':comprobar(Path(os.environ['LADERA_TMP'])/'Follaje.tmp.json')
