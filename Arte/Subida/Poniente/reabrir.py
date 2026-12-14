"""Comprueba que la copia abre sola, conserva el uso de las capas y reproduce el GLB."""
from pathlib import Path
import bpy,json,hashlib,struct,os,sys
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parent
OP=Path(os.getenv('OP',Path(__file__).resolve().parent.parent/'Frentes/Bordes/Pavimento/OpticaPuertas')).resolve()
def h(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def json_in(f):return json.loads(f.read_bytes())
def resumen(o):
    m=o.data;m.calc_loop_triangles()
    return [len(m.vertices),len(m.loop_triangles),len(m.uv_layers),len(m.color_attributes)]
def pts(o):return [o.matrix_world@v.co for v in o.data.vertices]
def dist(a,b):
    st=KDTree(len(b))
    for i,p in enumerate(b):st.insert(p,i)
    st.balance()
    return max(st.find(q)[2]for q in a)
P=json_in(R/'Prueba_poniente.json')
assert h(OP/'Poniente_reja.blend')==P['original'] and h(R/'Poniente_cierre.blend')==P['blender']['sha256']
bpy.ops.wm.open_mainfile(filepath=str(R/'Poniente_cierre.blend'),load_ui=False)
S=bpy.context.scene
grupos=[g for g in S.collection.children if g.name[:2]in ('06','07','08','09')]
assert len(grupos)==6 and all((g.hide_render==g.hide_viewport==(' · A · 'not in g.name))for g in grupos)
assert sum(1 for o in S.objects if o.type=='CAMERA' and 'id'in o)==3
assert len([o for o in S.objects if o.type=='EMPTY'and 'sez'in o])==13
C=dict(copia=h(R/'Poniente_cierre.blend'),original=h(OP/'Poniente_reja.blend'),camara=S.camera['id'],capas={g.name:not g.hide_render for g in grupos},glb={})
for g in grupos:g.hide_viewport=False
bpy.context.view_layer.update()
G={k:{o.name:(resumen(o),pts(o)) for g in grupos if f' · {k} · 'in g.name for o in g.objects}for k in 'AB'}
for k in 'AB':
    gl=P['registros'][k]['glb'];f=R/gl['archivo']
    assert f.stat().st_size==gl['bytes'] and h(f)==gl['sha256']
    b=f.read_bytes()
    magic,version,length,n,code=struct.unpack('<4sIII4s',b[:20])
    assert magic==b'glTF'and version==2 and length==len(b)and code==b'JSON'
    model=json.loads(b[20:20+n]);prims=[p for g in model['meshes']for p in g['primitives']]
    assert len(prims)==len(G[k])==2
    for p in prims:
        assert set(['POSITION','COLOR_0','NORMAL','TEXCOORD_0']).issubset(p['attributes'])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(f),merge_vertices=False)
    bpy.context.view_layer.update()
    imp={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
    assert sorted(G[k])==sorted(imp),[sorted(G[k]),sorted(imp)]
    out={}
    for name,(cnt,v)in G[k].items():
        q=imp[name];p=pts(q);cntn=resumen(q)
        delta=max(dist(p,v),dist(v,p))
        assert delta<=.000021 and cnt[1:]==cntn[1:],(name,cnt,cntn,delta)
        out[name]=dict(original=cnt,reimportado=cntn,error_maximo_m=delta)
    C['glb'][k]=dict(sha256=h(f),mallas=out)
C['campos']=['vértices','triángulos','canales UV','canales de color']
(R/'Reapertura_poniente.json').write_text(json.dumps(C,indent=1,ensure_ascii=False)+'\n')
print('Reapertura y catálogo de vértices controlados',h(R/'Reapertura_poniente.json'))
