"""Verifica las seis referencias de la espadaña E y el reloj en las tres vistas peatonales.
Lee las cámaras y las mallas integradas en la escena 03 ya reabierta.
"""
from pathlib import Path
import bpy, hashlib, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent
G=D.parents[1]
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
par=leer(D/'Corona/Contraste.json')
pro=leer(D/'Proyeccion.json')
ojos=leer(D/'Ojos.json')
est=leer(G/'Opticas.json')
union=leer(G/'Castillo/Portal1/Contraste.json')
assert par['archivos']['Reloj_E.glb']==union['sha256_e']
acabado=leer(G/'Castillo/Materiales/Contraste.json')
assert union['sha256_glb']==acabado['portal']
carpinteria=leer(G/'Castillo/Carpinteria/Malla.json')
assert acabado['fabrica']==carpinteria['antecedente']
assert carpinteria['modelo']==sha(G/'Castillo_ensayo.glb')==leer(G/'control_glb.json')['Castillo']['sha256_glb']
assert par['archivos']['Proyeccion.json']==sha(D/'Proyeccion.json')
assert pro['archivos']['ojos']==sha(D/'Ojos.json')
vigente=leer(D/'Ojos_actuales.json')
for k,h in vigente['control'].items():assert h==sha(G/k),k
assert vigente['control']['control_terreno.json']==sha(G/'control_terreno.json')
assert ojos==leer(D/'Anterior/Ojos_G.json')
assert ojos['control']['control_terreno.json']==sha(D/'Anterior/Terreno_G.json')
assert all(abs(ojos['ojos'][a]['z_ojo_m']-vigente['ojos'][a]['z_ojo_m'])<.000015 for a in ojos['ojos'])
assert tuple(par['control_xyz_local'].keys())==('punta_cruz','centro_cruz','arco','perfil_izquierdo','campana_alta','campana_baja')
salida={'archivos':{f:sha(G/f)for f in ['control_glb.json','control_terreno.json','Opticas.json','Castillo_ensayo.glb','Castillo/Portal1/Contraste.json','Castillo/Materiales/Contraste.json','Castillo/Carpinteria/Malla.json','Castillo/Mirada/Corona/Contraste.json','Castillo/Mirada/Proyeccion.json','Castillo/Mirada/Ojos_actuales.json','Castillo/Mirada/Ojos.json']},
        'escena':s.name,'lectura':'Coordenadas proyectadas en la vista horizontal de 960 × 540. Centro óptico sin descentrar, ángulo vertical de 56°. El control de traslado se realiza contra el cálculo del GLB E. Los 25 rayos se separan medio píxel alrededor del centro. Una cobertura baja puede corresponder a hierro fino o a un punto en la silueta. No mide la posición real de los alzados.',
        'camaras':{}}
s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.render.pixel_aspect_x=1;s.render.pixel_aspect_y=1
for i,ano in enumerate(('2025','2016','2018'),100):
    k=f'C{i}'
    toma=pro['mediciones'][ano]['lecturas']['giro']
    cam=s.objects[est[k]['nombre']]
    assert cam['sha256_optica']==sha(D/'Proyeccion.json')
    assert cam['formato']=='1440 × 810'
    s.camera=cam
    bpy.context.view_layer.update()
    referencia=vigente['ojos'][ano]
    delta=math.dist(cam.location,[referencia[q]for q in ('x','y','z_ojo_m')])
    assert delta<.000015
    f=toma['pose'][6]
    assert abs(f/960-cam.data.lens/36)<.000001
    marcas={}
    error=0.
    for etiqueta,pt in {**par['control_xyz_local'],'reloj':pro['control_xyz_local']['reloj']}.items():
        obj=Vector(pt)
        x,y,depth=world_to_camera_view(s,cam,obj)
        px=960*x,540*(1-y)
        assert 0<px[0]<960 and 0<px[1]<540 and depth>0
        base=toma['marcas']['reloj']['xy_uv'] if etiqueta=='reloj' else par['comparaciones'][ano]['giro']['marcas'][etiqueta]['variante']
        e=math.dist(base,px);error=max(error,e)
        assert e<.002,(k,etiqueta,e)
        impactos={};centro=[]
        for a in range(-2,3):
            for b in range(-2,3):
                dir=cam.matrix_world.to_quaternion()@Vector(((px[0]-480+.5*a)/f,(270-px[1]-.5*b)/f,-1.))
                ok,p,n,j,ob,m=s.ray_cast(deps,cam.location,dir.normalized(),distance=200)
                nombre=ob.name if ok else 'cielo'
                impactos[nombre]=impactos.get(nombre,0)+1
                if a==0 and b==0:centro=[nombre,round((p-cam.location).length,5)if ok else None]
        assert sum(impactos.values())==25
        assert any('Castillo_ensayo · ' in f for f in impactos)
        marcas[etiqueta]={'uv_px':[round(q,4)for q in px],'error_transferencia_px':round(e,7),
             'primer_impacto_y_distancia_m':centro,'cobertura_25_rayos':impactos}
    salida['camaras'][k]={'anio':ano,'xy_y_z_local_m':list(cam.location),'distancia_centro_calculado_m':round(delta,9),
        'focal_mm':cam.data.lens,'error_maximo_px':round(error,7),'marcas':marcas}
    print(k,ano,'desviación',round(error,7),'px')
(D/'Corona/Escena.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
