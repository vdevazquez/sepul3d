"""Reapertura de los dos .blend, equivalencia de base y visibilidad física del ensayo."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_puertas import R,A,D,bvh,posicion,sha,np,Vector,json,bpy
from mathutils.kdtree import KDTree
from bpy_extras.object_utils import world_to_camera_view
def puntos(obs):
    c=[]
    for ob in obs:
        if ob.type!='MESH':continue
        c.extend([ob.matrix_world@v.co for v in ob.data.vertices])
    return c
def separacion(a,b):
    k=KDTree(len(a))
    for j,x in enumerate(a):k.insert(x,j)
    k.balance()
    u=np.array([k.find(x)[2]for x in b])
    return dict(vertices=len(u),maximo_m=float(u.max()),sobre_10_um=int((u>1e-5).sum()))
def imagen(c,s,p):
    q=world_to_camera_view(s,c,Vector(p))
    return np.array([q[0]*960,(1-q[1])*s.render.resolution_y]),q[2]
def proyeccion(lado,cam,dictado,volumenes):
    s=bpy.context.scene;s.render.resolution_y=cam['alto_px']
    origen=cam.matrix_world.translation.copy()
    clave=cam['id']
    grupos=[];repro={}
    if lado=='E':
        for v in D['levante']['frentes']:
            if clave in dictado['levante']:
                h=dictado['levante'][clave]['bordes'][v['id']-1]
                p=posicion('E',h['s_control'],v['e'],v['z_alto'])
                uv,w=imagen(cam,s,p)
                repro[str(v['id'])]=float(np.linalg.norm(uv-h['blender']))
            grupos.append([posicion('E',x,v['e'],v['z_bajo']*(1-r)+v['z_alto']*r)for x in np.linspace(v['sur_izq'],v['norte_der'],23)[1:-1]for r in [.15,.5,.85]])
    else:
        f=D['poniente'];x=f['s_centro'];r=f['radio'];z=f['z_apoyo'];h=f['z_arranque_arco']
        if clave in dictado['poniente']:
            for d in dictado['poniente'][clave]['prueba']['muestras']:
                p=posicion('O',x+(-r if d['id'][0]=='N'else r),0,z if 'umbral'in d['id']else h)
                repro[d['id']]=float(np.linalg.norm(imagen(cam,s,p)[0]-d['blender']))
        # Las catas apuntan al centro de barras reales. Accesibilidad óptica sin retirar la jamba.
        grupos=[[posicion('O',x+r*i/6.4,-.32,z+(h-z)*q)for i in range(-6,7)for q in [.08,.5,.89]],
                [posicion('O',x+t,0,z-q*f['h_canto_aparente'])for t in np.linspace(-.94*r,.94*r,21)for q in [.15,.50,.85]]]
    resultado=[]
    for k,fila in enumerate(grupos):
        sumas={}
        for p in fila:
            uv,w=imagen(cam,s,p)
            if min(uv)<0 or uv[0]>960 or uv[1]>s.render.resolution_y or w<=0:cod='fuera'
            else:
                vec=Vector(p)-origen
                tiempo=vec.length-.0015;cod='libre'
                for nombre,arb in volumenes.items():
                    if lado=='O' and k==0 and 'Metal'in nombre and 'posición de estudio'in nombre:continue
                    r=arb.ray_cast(origen,vec.normalized(),tiempo)
                    if r[0]is not None:
                        cod=nombre;tiempo=r[3]
            sumas[cod]=sumas.get(cod,0)+1
        resultado.append(sumas)
    return dict(error_blender_px=repro,oclusiones=resultado)
def revisar(lado):
    f=R/('Levante_seis.blend'if lado=='E'else 'Poniente_reja.blend')
    d=json.loads(f.with_suffix('.json').read_text())
    assert sha(f)==d['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
    sc=bpy.context.scene
    co={c.name[:2]:c for c in sc.collection.children if c.name[0].isdigit()}
    conjunto=list(co['01'].objects)+list(co['02'].objects)
    assert not co['04'].hide_render and co['02'].hide_render==(lado=='O')
    obs=list(co['01'].objects)+list(co['03'].objects)+list(co['04'].objects)+(list(co['02'].objects)if lado=='E'else [])
    volumenes={o.name:bvh(o)for o in obs if o.type=='MESH'}
    C=json.loads((R/'Cotejo.json').read_text())
    datos={cam['id']:proyeccion(lado,cam,C,volumenes)for cam in co['05'].objects}
    res=max([v for a in datos.values()for v in a['error_blender_px'].values()])
    assert res<.01,res
    # Al reabrir, Blender aplaza la transformación de los objetos ocultos. Activar solo en memoria para la verificación de la copia original.
    co['02'].hide_viewport=False
    bpy.context.view_layer.update()
    actuales=[o.name for o in sc.objects]
    bpy.ops.import_scene.gltf(filepath=str(A/'Referencias'/'Salvador_ensayo.glb'))
    exterior=[o for o in sc.objects if o.name not in actuales and o.type=='MESH']
    a=puntos(conjunto);b=puntos(exterior)
    e0=separacion(a,b);e1=separacion(b,a)
    print(f.name,'error px',res,'GLB a Blender',e0,'Blender a GLB',e1,flush=True)
    return dict(archivo=f.name,sha256=sha(f),error_camara_px=res,original_GLb_a_referencia=e0,referencia_a_GLb=e1,camaras=datos)
if __name__=='__main__':
    control={l:revisar(l)for l in ['E','O']}
    control['uso']='Reapertura de los estudios. Cotejo bidireccional de vértices contra la geometría inicial y rayos contra las piezas propias. En poniente se apuntan los ejes de las barras, sin contar el propio metal como obstáculo. En levante se cuentan las oclusiones de todos los objetos visibles.'
    (R/'Reapertura.json').write_text(json.dumps(control,ensure_ascii=False,indent=1)+'\n')
