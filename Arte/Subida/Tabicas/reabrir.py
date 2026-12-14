"""Reapertura desde la copia nativa. Comprobación de posiciones por máxima distancia de ida y vuelta."""
from mathutils.kdtree import KDTree
from pathlib import Path
import bpy,json,struct,os,hashlib,sys
sys.dont_write_bytecode=True
def h(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def cargar(f):return json.loads(f.read_bytes())
def control(f):return dict(sha256=h(f),bytes=f.stat().st_size)
def distancia(x,y):
    k=KDTree(len(y))
    for j,u in enumerate(y):k.insert(u,j)
    k.balance()
    return max(k.find(v)[2]for v in x)
def detalle(o):
    m=o.data;m.calc_loop_triangles()
    return dict(nombre=o.name,vertices=len(m.vertices),triangulos=len(m.loop_triangles),uv=len(m.uv_layers),
        color=len(m.color_attributes),normal_mala=sum(t.area<=0. for t in m.loop_triangles))
def repaso(R,nombre,g,esperados,exige_color):
    src=R/(nombre+'.blend');p=R/(g+'.glb')
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
    bpy.context.view_layer.update()
    s=bpy.context.scene
    obj=[o for o in s.objects if o.name in esperados]
    assert sorted(o.name for o in obj)==sorted(esperados)
    assert all(not o.hide_render and all(not u.hide_render for u in o.users_collection)for o in obj)
    ini={o.name:([o.matrix_world@x.co for x in o.data.vertices],detalle(o))for o in obj}
    resumen=dict(blend=control(src),glb=control(p),version=bpy.app.version_string,seleccion=esperados,comprobaciones={})
    b=p.read_bytes()
    magic,v,length,n,tag=struct.unpack('<4sIII4s',b[:20]);assert magic==b'glTF'and v==2 and length==len(b)and tag==b'JSON'
    datos=json.loads(b[20:20+n]);primitivas=[p for m in datos['meshes']for p in m['primitives']]
    for f in primitivas:
        assert {'POSITION','NORMAL','TEXCOORD_0'}<=set(f['attributes'])
        assert not exige_color or 'COLOR_0'in f['attributes']
    resumen.update(primitivas=len(primitivas),texturas=len(datos.get('images',[])))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(p),merge_vertices=False)
    bpy.context.view_layer.update()
    imp={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
    assert sorted(imp)==sorted(esperados),list(imp)
    for k,(pts,c)in ini.items():
        o=imp[k];new=detalle(o)
        v=[o.matrix_world@x.co for x in o.data.vertices]
        hmax=max(distancia(pts,v),distancia(v,pts))
        assert hmax<=.000024 and c['triangulos']==new['triangulos']and new['uv']==c['uv'],(k,hmax,c,new)
        assert c['normal_mala']==new['normal_mala']==0
        resumen['comprobaciones'][k]=dict(antes=c,reimportado=new,maximo_m=hmax)
    (R/('Reapertura_'+g+'.json')).write_text(json.dumps(resumen,ensure_ascii=False,indent=1)+'\n')
    print(g,'verificado',[(k,x['maximo_m'])for k,x in resumen['comprobaciones'].items()])
R=Path(__file__).resolve().parent
repaso(R,'Tabicas','Tabicas',['Tabicas · prueba'],False)
P=Path(os.getenv('PONIENTE',str(R.parent/'Poniente')))
if (P/'Poniente_conjunto.blend').is_file():
    repaso(P,'Poniente_conjunto','Poniente_C',['C · Fábrica junto al vano de poniente','A Poniente · lectura del hierro · Metal','A Poniente · bandas inferiores · Metal'],True)
