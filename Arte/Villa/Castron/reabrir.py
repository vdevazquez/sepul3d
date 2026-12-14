"""Reabrir y revisar materiales, solidez, cámaras y los 36 huecos. Blender 4.3."""
from pathlib import Path
import bpy,bmesh,json,sys,hashlib,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
archivo=Path(bpy.data.filepath)
carpeta=archivo.parent/'Mediciones'
src=json.loads(((carpeta if carpeta.is_dir() else root/'Castron')/'Casas.json').read_text(encoding="utf-8"))
s=bpy.context.scene
d=Path(sys.argv[sys.argv.index('--')+1]);d.mkdir(exist_ok=True,parents=True)
ls=bpy.data.collections['01 · Modelo provisional'].objects
estudio=dict(archivo=Path(bpy.data.filepath).name,version=bpy.app.version_string,texturas=[],objetos=[],huecos=[],triangulos=0,estaciones=[])
for i in bpy.data.images:
    if not i.filepath:continue
    fichero=Path(bpy.path.abspath(i.filepath))
    assert i.filepath.startswith('//')and fichero.exists(),(i.filepath,fichero)
    n,m=i.size[:]
    assert n==768 and m==768 and i.colorspace_settings.name=='Non-Color'
    estudio['texturas'].append([i.filepath,hashlib.sha256(fichero.read_bytes()).hexdigest()])
for obj in ls:
    mesh=obj.data
    m=bmesh.new();m.from_mesh(mesh)
    assert all(v.is_manifold for v in m.verts)
    assert all(e.is_contiguous and e.is_manifold for e in m.edges)
    assert m.calc_volume(signed=True)>0
    assert mesh.uv_layers.active and mesh.color_attributes.active_color
    assert tuple(obj.location)==(-83,553,80)
    t=len(mesh.loop_triangles)
    estudio['triangulos']+=t
    estudio['objetos'].append([obj.name,len(mesh.vertices),t])
    m.free()
    if obj.name.endswith('Revoco'):
        arbol=BVHTree.FromPolygons([obj.matrix_world@v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
def cara(xy,x):
    for a,b in zip(xy,xy[1:]):
        p,q=Vector(a),Vector(b)
        w=(q-p).length
        if x<w:
            t=(q-p).normalized()
            a=p+t*x
            return a,Vector((t.y,-t.x,0))
        x-=w
    raise ValueError(x)
for k,bloque in src['cuerpos'].items():
    xy,vanos=bloque['frentes']['Plaza']
    for t,x,z,w,h,d0 in vanos:
        pos,n= cara(xy,x)
        v=Vector((*pos,z+h*.5))
        _,_,_,dist=arbol.ray_cast(v+n*.3,-n,1)
        # Las ventanas pareadas tienen un machón de revoco que sobresale 21 mm.
        centro=d0 if t=='portal'else -.021
        assert abs(dist-.3-centro)<.00015,(k,t,dist,centro)
        # Comprobar también ambos cantos y el paramento fuera de la jamba.
        for lado in [-1,1]:
            for delta,espera in [(-.25*w,d0),(-.037,d0),(.044,0.)]:
                eje,n1=cara(xy,x+lado*(w*.5+delta))
                v=Vector((*eje,z+h*.5))
                _,_,_,paso=arbol.ray_cast(v+n1*.3,-n1,1)
                assert abs(paso-.3-espera)<.00015,(k,t,delta,paso)
        estudio['huecos'].append([k,t,round(x,3),d0,centro,round(dist-.3,6)])
for k,c in src['camaras'].items():
    cam=bpy.data.objects['Lectura · '+k]
    error=(cam.matrix_world.to_quaternion()@Vector((0,0,-1))-Vector(c['frente'])).length
    assert error<1e-5
    estudio['estaciones'].append([k,round(error,9)])
assert estudio['triangulos']==json.loads(((carpeta if carpeta.is_dir()else archivo.parent)/'Castron_ensayo.json').read_text(encoding='utf-8'))['malla']['triangulos']
assert len(estudio['huecos'])==36 and len(estudio['texturas'])==12
assert len(estudio['estaciones'])==2
print('PRUEBA',estudio['triangulos'],len(estudio['huecos']),len(estudio['texturas']))
(d/'Reapertura.json').write_text(json.dumps(estudio,ensure_ascii=False,indent=2)+'\n')
if os.getenv('RENDER'):
    s.render.threads_mode='FIXED';s.render.threads=2
    s.cycles.samples=int(os.getenv('MUESTRAS',32))
    s.render.resolution_percentage=100
    for k in ['Conjunto','Impares','Pares']:
        if k!='Conjunto':
            s.camera=bpy.data.objects['Lectura · '+k]
            s.render.resolution_x=1280;s.render.resolution_y=720
        s.render.filepath=str(d/(k+'.png'))
        bpy.ops.render.render(write_still=True)

