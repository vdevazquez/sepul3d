"""Blender 4.3. Reabrir sin regenerar las mallas. Comprobar la profundidad de
los arcos, las huellas, la integridad de superficies, las cámaras y las UV."""
from pathlib import Path
import bpy,bmesh,json,sys,hashlib,os,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
archivo=Path(bpy.data.filepath)
carpeta=archivo.parent/'Mediciones'
datos=carpeta if carpeta.is_dir()else Path(__file__).resolve().parent
def leer(n):return json.loads((datos/(n+'.json')).read_text(encoding="utf-8"))
camaras=leer('Camaras')
f=leer('Cubiertas')
q=leer('Muros')
s=bpy.context.scene
d=Path(sys.argv[sys.argv.index('--')+1]);d.mkdir(exist_ok=True,parents=True)
ls=bpy.data.collections['01 · Modelo provisional'].objects
estudio=dict(archivo=archivo.name,version=bpy.app.version_string,texturas=[],objetos=[],huecos=[],triangulos=0,estaciones=[],pisadas=[])
arbol={}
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
    assert tuple(obj.location)==(-84,515,78)
    t=len(mesh.loop_triangles)
    estudio['triangulos']+=t
    estudio['objetos'].append([obj.name,len(mesh.vertices),t])
    m.free()
    arbol[obj.name.split(' · ')[-1]]=BVHTree.FromPolygons([obj.matrix_world@v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
def en(t):
    x,y,z=t
    o,n=f['origen_interno_m']
    (a,b),(c,d)=f['ejes']
    return Vector((o+x*a+y*c,n+x*b+y*d,z))
def ray(p,v,alcance,tags):
    q=en(p);r=(en([x+y for x,y in zip(p,v)])-q).normalized()
    values=[(t.ray_cast(q,r,alcance)[3],k)for k,t in arbol.items() if not tags or k in tags]
    return min(((d,k)for d,k in values if d!=None),default=(alcance,None))
def hueco(nombre,x,y,z,n,profundo,r):
    # Dos rayos de contraste por vano. Uno a través, otro sobre el machón.
    a,b=n
    ciego=nombre in ('nave','capilla')
    limite=(profundo+.134) if ciego else profundo+.079
    def prueba(t):
        p=x+a*.034+b*t,y+b*.034-a*t,z
        return ray(p,[-a,-b,0],limite,['Sillería','Sillería fina'])[0]
    centro=prueba(0)
    lados=[prueba(j*(r+.087))for j in (-1,1)]
    assert (abs(centro-.034-profundo)<.00015 if ciego else centro>=limite) and max(lados)<.14,(nombre,x,y,z,centro,lados)
    estudio['huecos'].append([nombre,round(x,3),round(y,3),round(z,3),round(centro,3),[round(a,4)for a in lados]])
for k,(a,b,w) in q['campanario'].items():
    u,v=[(j-i)/w for i,j in zip(a,b)]
    for x,r,p,z,h,n in q['muros']['torre'+k]['huecos'][:6]:
        hueco('torre'+k,a[0]+x*u,a[1]+x*v,(z+p)/2,(v,-u),1.079,r)
for k,y,l in [('galeria',0,.651),('gemelos',0,.655),('portal',.497,.649),('capilla',0,.647),('nave',4.959,.833)]:
    for x,r,p,z,h,n in q['muros'][k]['huecos']:
        hueco(k,x,y,(p+z)*.5,(0,-1),l,r)
P=leer('Piezas')
estudio['pie_de_capilla']=[]
for k in range(2):
    if k==0:
        centros=[tuple(((a[j]+b[j])*(1-q)+(c[j]+d[j])*q)/2 for j in range(3)) for a,b,c,d in P['lateral']for q in [i/64 for i in range(1,64)]]
    else:centros=[((u+v)/2,t+.147,z)for u,v,t,w,z in P['portal']]
    for p in centros:
        # El zócalo llega a 24,9 cm desde la cara de la capilla.
        # Se comprueba también la arista que queda cubierta por la moldura.
        if k==0 and p[0]<25.836 and p[1]>=-.249:
            r,tag=ray([*p[:2],77.408],(0,0,-1),1.604,None)
            assert abs(77.408-r-76.902)<.00014,(r,p,tag)
            estudio['pie_de_capilla'].append([list(p),round(77.408-r,6)])
            continue
        r,tag=ray([*p[:2],p[2]+.79],(0,0,-1),1.304,None)
        assert (abs(r-.79)<.00014 or (not k and abs(r-.796)<.00014)),(r,p,tag)
        estudio['pisadas'].append(['lateral'if not k else 'entrada',list(p),tag,round(r-.79,7)])
assert len(estudio['pisadas'])+len(estudio['pie_de_capilla'])==381
for k,c in camaras.items():
    if k=='Frontal':continue
    cam=bpy.data.objects['Lectura · '+k]
    error=(cam.matrix_world.to_quaternion()@Vector((0,0,-1))-Vector(c['frente'])).length
    assert error<1e-5
    estudio['estaciones'].append([k,round(error,9)])
meta=json.loads(((carpeta if carpeta.is_dir()else archivo.parent)/'Pena_ensayo.json').read_text(encoding='utf-8'))
assert estudio['triangulos']==meta['malla']['triangulos']
assert len(estudio['huecos'])==34 and len(estudio['texturas'])==10
print('PRUEBA',estudio['triangulos'],len(estudio['huecos']),len(estudio['texturas']))
(d/'Reapertura.json').write_text(json.dumps(estudio,ensure_ascii=False,indent=2)+'\n')
if os.getenv('RENDER'):
    s.render.threads_mode='FIXED';s.render.threads=2
    s.cycles.samples=int(os.getenv('MUESTRAS',32))
    s.render.resolution_percentage=100
    for k in os.getenv('ORDEN','Conjunto,Plaza,Abside,Portada,Galeria,Campanas,Torre').split(','):
        if k!='Conjunto':
            s.camera=bpy.data.objects['Lectura · '+k]
            s.render.resolution_x,s.render.resolution_y=camaras[k]['lienzo_px']
        s.render.filepath=str(d/(k+'.png'))
        bpy.ops.render.render(write_still=True)
