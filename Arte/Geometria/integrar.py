"""Añade al archivo de estudio una cuarta escena de ensayo íntegramente reversible.
Compara el recorrido .blend → GLB → Blender en metros y revisa la escala de cada nodo.
"""
import bpy,json,hashlib,math,csv,sys,os
from mathutils import Vector
from mathutils.kdtree import KDTree
from pathlib import Path
root=Path(__file__).parent.resolve()
sys.path.insert(0,str(root))
import terreno,pavimento
study=next(s for s in bpy.data.scenes if s.name.startswith('01 ·'))
ref=next(s for s in bpy.data.scenes if s.name.startswith('00 ·'))
assert len(ref.objects)==1322 or len([o for o in ref.objects if o.name.startswith('Parte_')])==1123
assert not any(s.name.startswith('03 ·') for s in bpy.data.scenes), 'Vuelva a generar el estudio limpio mediante maqueta.py'
s=bpy.data.scenes.new('03 · Ensayo arquitectónico · piloto')
bpy.context.window.scene=s
s.use_fake_user=True
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
s['créditos']=study['creditos']+' · referencias en Docs/Geometria.md y Arte/Referencias/LEEME.md'
s['aviso']='Escena técnica. Huellas DGC. Suelo de ensayo LiDAR y MDT. Modelos de investigación fotográfica. Fachadas por medir.'
s['créditos_LiDAR']=terreno.read(root/'Techos'/'singulares.json')['credito']
s['origen_E_N_Z']=study['origen_E_N_Z']
s.world=study.world;s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.use_denoising=False;s.cycles.max_bounces=3
s.render.resolution_x=1440;s.render.resolution_y=900;s.render.resolution_percentage=100
s.render.threads_mode='FIXED';s.render.threads=1
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
# Esta compilación de Blender carece de OpenImageDenoise. El compositor usa color
# base y normales para reducir ruido de muestreo entre superficies semejantes.
def acabado():
    s.view_layers[0].use_pass_diffuse_color=True
    s.view_layers[0].use_pass_normal=True
    s.use_nodes=True
    nodes=s.node_tree.nodes;links=s.node_tree.links
    rl=next(n for n in nodes if n.type=='R_LAYERS')
    co=next(n for n in nodes if n.type=='COMPOSITE')
    mix=nodes.new('CompositorNodeMixRGB');mix.blend_type='ADD';mix.inputs[0].default_value=.32
    blur=nodes.new('CompositorNodeBilateralblur');blur.iterations=1;blur.sigma_color=.067;blur.sigma_space=2.1
    links.new(rl.outputs['DiffCol'],mix.inputs[1]);links.new(rl.outputs['Normal'],mix.inputs[2])
    links.new(rl.outputs['Image'],blur.inputs[0]);links.new(mix.outputs[0],blur.inputs[1])
    links.new(blur.outputs[0],co.inputs[0])
    rl.location=(-600,200);mix.location=(-300,-80);blur.location=(0,200);co.location=(260,200)
    mix.label='Color base y normales';blur.label='Filtro de ruido de muestreo'
acabado()
def collection(n):
    c=bpy.data.collections.new(n);s.collection.children.link(c);return c
neutral=collection('01 · Partes sin revisar')
views=collection('02 · Cámaras de recorrido y de contraste')
pilot=collection('03 · Estudios fotográficos')
casco=collection('04 · Cubiertas de ensayo 2025')
raster=collection('05 · Rasante de ensayo 2025 y MDT05')
ground=terreno.build(bpy,raster)
bpy.context.view_layer.update()
pavimento.incorporar(bpy,collection('06 · Firmes provisionales · solo gráfico'),ground)
selected_ids=set(terreno.read(root/'Techos'/'partes.json'))
special={540,591,586,394,395,396,817,819}
details=[('Castillo',root),('Azogue',root),('Norte',root),('Carcel',root),('Museo',root.parent/'Referencias'),('Salvador',root.parent/'Referencias')]
destino={'Merlones':root.parent/'Precision/Paso591/Merlones','Fueros':root.parent/'Precision/Fueros','Cierre':root.parent/'Subida','Eulogio':root.parent/'Subida','Fernan5':root.parent/'Subida','Ala537':root,'Pretil':root.parent/'Subida','Alfonso':root,'Bajada':root,'Conde':root,'Barbacana':root,'Terraza':root,'Remate':root,'Santos':root,'Codo':root.parent/'Subida','Teatro':root.parent/'Subida','Fernan':root.parent/'Subida',
         'Oeste':root.parent/'Trigo','Sur':root.parent/'Trigo','Levante':root.parent/'Subida','Cubierta571':root,'Margen':root.parent/'Subida'}
for name,i in [('Trigo',551),('Plaza821',821),('Plaza834',834),('Esquina25',750),('Sur19',758),('Sur24',751),
               ('Barbacana',532),('Codo',530),('Teatro',535),('Fernan',508),('Santos',590),('Oeste',543),('Sur',549),('Soportales',829),('Este9',797),('Este11',799),
               ('Sur13',706),('Sur15',807),('Sur16',806),('Sur17',803),('Sur18',762),('Cruce',566),('Terraza',815),('Remate',585),('Alfonso',556),('Bajada',491),('Conde',373),('Moviles',None),('Pretil',None),('Encuentro',None),('Ala537',537),('Eulogio',506),('Fernan5',527),('Cierre',None),('Merlones',None),('Fueros',None),('Fondo',280),('Ladera',488),('Levante',None),('Cubierta571',571),('Fernan12',None),('Curva',None),('Peana',None),('Margen',None)]:
    folder=destino.get(name,root.parent/'Referencias')
    if name in ('Merlones','Fueros'):
        activo=root.parent/'Precision'/(name+'_ensayo.glb')
        if not activo.exists():continue
        assert activo.read_bytes()==(folder/activo.name).read_bytes()
    if all((folder/(name+'_ensayo.'+ext)).exists() for ext in ['json','glb','blend']):
        details.append((name,folder))
        meta=terreno.read(folder/(name+'_ensayo.json'))
        detail_ids=meta.get('sustituye_visual',[] if i in selected_ids else [i])
        assert not special.intersection(detail_ids)
        special.update(detail_ids)
assert not selected_ids.intersection(special)
omit={f'Parte_{i:04d}' for i in selected_ids|special}
from recortes import apoyos_vigentes,apoyo0583
all_feet=apoyos_vigentes()
feet={k:v for k,v in all_feet.items() if int(k) not in special}
assert not selected_ids.intersection(map(int,feet))
def supported(o):
    code=str(int(o['clave'][6:]))
    if code not in feet:return o
    q=o.copy();q.data=o.data.copy()
    q.name='Apoyo · '+o['clave']
    w=o.matrix_world.copy();iw=w.inverted()
    z=min((w@v.co).z for v in q.data.vertices)
    q['z_anterior']=z;q['z_apoyo']=feet[code]
    q['alcance']='Solo la base, sin mover el contorno ni el techo.'
    for v in q.data.vertices:
        p=w@v.co
        if abs(p.z-z)<.001:
            p.z=feet[code]
            v.co=iw@p
    q.data.update()
    uv=q.data.uv_layers.active
    for f in q.data.polygons:
        if abs(f.normal.z)>.8:continue
        for j in f.loop_indices:uv.data[j].uv.y=q.data.vertices[q.data.loops[j].vertex_index].co.z
    assert min((w@v.co).z for v in q.data.vertices)<=feet[code]+.0001
    return q
for o in study.objects:
    if o.type=='LIGHT':views.objects.link(o)
    if o.type=='MESH' and o.get('clave') and o.get('clave') not in omit:neutral.objects.link(supported(o))
assert len(neutral.objects)==1123-len(omit)
import variantes
report={}
for name,folder in details:
    path=variantes.fuente(name,folder)
    info=json.loads(path.with_suffix('.json').read_text(encoding="utf-8"))
    src=path.with_suffix('.blend')
    prefijos=variantes.prefijos(name)
    with bpy.data.libraries.load(str(src),link=False) as (A,B):
        B.objects=[n for n in A.objects if n.startswith(prefijos)]
    control=B.objects
    for q in control:pilot.objects.link(q)
    bpy.context.view_layer.update()
    assert len(control)==info['malla']['primitivas'],[o.name for o in control]
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(path.with_suffix('.glb')))
    objects=list(bpy.context.selected_objects)
    assert len(objects)==len(control)
    deviations=[]
    for o in objects:
        original=next(q for q in control if o.name.startswith(q.name))
        tree=KDTree(len(original.data.vertices))
        for i,v in enumerate(original.data.vertices):tree.insert(original.matrix_world@v.co,i)
        tree.balance()
        deviations.extend(tree.find(o.matrix_world@v.co)[2] for v in o.data.vertices)
        assert len(o.data.uv_layers)>0 and len(o.data.color_attributes)>0
        for c in list(o.users_collection):c.objects.unlink(o)
        pilot.objects.link(o)
        o.name='Ensayo · '+variantes.normalizar(name,o.name)
        if name=='Castillo' and o.name.endswith((' · Mampostería',' · Sillería')) and info.get('acabado_regidor'):
            from Castillo.Materiales.paño import aplicar
            aplicar(o,root/'Castillo'/'Materiales'/('Torreones' if o.name.endswith(' · Mampostería') else 'Regidor'),root)
        elif name in ('Castillo','Carcel','Encuentro','Ala537','Merlones','Remate','Barbacana','Fueros','Ladera','Fernan12','Alfonso','Curva') and ' · Mampostería' in o.name:
            if name in ('Remate','Merlones'):
                from Barbacana.Muro.Continuidad.presentacion import asignar
                asignar(o)
            else:
                from Castillo.mamposteria import aplicar
                aplicar(o)
    print(name,max(deviations),list(original.location),list(o.location),list(original.matrix_world.translation),list(o.matrix_world.translation))
    assert max(deviations)<.001
    tri=sum(len(o.data.loop_triangles) for o in objects)
    assert tri==info['malla']['triangulos']
    report[name]={'sha256_glb':hashlib.sha256(path.with_suffix('.glb').read_bytes()).hexdigest(),'primitivas':len(objects),'vertices_reimportados':len(deviations),'desviacion_maxima_vertice_m':max(deviations),'triangulos':tri}
    if isinstance(info.get('sustituye_visual'),list):
        report[name]['partes_sustituidas']=info['sustituye_visual']
    for control_obj in control:bpy.data.objects.remove(control_obj,do_unlink=True)
# La malla de cubiertas ya está en ejes glTF. No hay un segundo giro o cambio de escala.
stats=terreno.read(root/'Techos'/'revision.json')
path=root/'Techos'/'Casco_2025.glb'
assert stats['casco_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.import_scene.gltf(filepath=str(path))
pieces=list(bpy.context.selected_objects)
assert len(pieces)==stats['sectores']
assert sum(len(o.data.loop_triangles) for o in pieces)==stats['triangulos']
mapped=[]
for o in pieces:
    assert o.type=='MESH' and len(o.data.color_attributes)>0
    mapped.extend(list(o['candidatas']))
    for c in list(o.users_collection):c.objects.unlink(o)
    casco.objects.link(o)
assert sorted(mapped)==sorted(selected_ids)
report['Casco']={'sha256_glb':stats['casco_sha256'],'sectores':len(pieces),'triangulos':stats['triangulos'],'partes_reemplazadas':len(selected_ids),'piezas_neutras_restantes':len(neutral.objects),'apoyos_corregidos':len(feet)}
report['Casco']['apoyo_0583_sha256']=hashlib.sha256(apoyo0583.read_bytes()).hexdigest()
report['Casco']['apoyos_omitidos_por_detalle']=sorted(map(int,set(all_feet)-set(feet)))
report['Casco']['ids_con_sustitucion_singular']=sorted(special)
print('TRANSFERENCIA',report)
(root/'control_glb.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
def camera(n,eye,target,lens):
    d=bpy.data.cameras.new(n)
    d.lens=lens;d.sensor_width=36;d.clip_start=.042;d.clip_end=3500
    o=bpy.data.objects.new(n,d);views.objects.link(o);o.location=eye
    o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return o
def stops(name):
    with (root/'Perfiles.csv').open(encoding='utf-8-sig',newline='') as f:
        return [r for r in csv.DictReader(f,delimiter=';') if r['trayecto']==name]
def ontrack(t,p):
    r=min(t,key=lambda r:abs(float(r['s_m'])-p))
    return Vector((float(r['ETRS_E_m'])-437250,float(r['ETRS_N_m'])-4572050,float(r['LiDAR_2025_m'])-900+1.65))
out=[]
for route,sites in [('Inicio',[('Trigo',12),('España',44),('Barbacana',98),('Azogue',154),('Museo',183)]),('Subida',[('Subida · pie',4),('Subida · quiebro',46),('Subida · alto',89)])]:
    t=stops(route)
    for n,p in sites:
        for i,desc in [(1,'ida'),(-1,'vuelta')]:
            e=ontrack(t,p);target=ontrack(t,p+7.5*i)
            target.z+=.52
            c=camera('C%02d · %s · %s'%(len(out)+1,n,desc),e,target,26)
            out.append([c.name,route,p,desc,*[round(x,4) for x in e],*[round(x,4) for x in target],26,36])
with (root/'Camaras.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['camara','recorrido','s_m','sentido','X','Y','Z','objetivo_X','objetivo_Y','objetivo_Z','focal_mm','sensor_mm']);w.writerows(out)
s.camera=camera('C17 · Conjunto de pruebas',(185,-271,350),(6,25,82),39)
s.camera.data.type='ORTHO';s.camera.data.ortho_scale=243
def inspect(label,x,y,tx,ty,tz,lens=21):
    ok,p,_,_=ground.ray_cast(Vector((x,y,180)),Vector((0,0,-1)),distance=220)
    assert ok
    return camera(label,(x,y,p.z+1.65),(tx,ty,tz),lens)
inspect('C18 · Plaza desde el borde',73.9,-27.2,48.8,-14.22,87.6,26)
inspect('C19 · Azogue de camino a la iglesia',14.03,71.815,-1.22,75.2,80.87,30)
inspect('C20 · Paso al volver a la plaza',-12.29,83.96,0.276,75.93,81.89,28)
inspect('C21 · Antigua cárcel y plaza',17.49,-51.71,24.4,-28.64,85.04,26)
inspect('C22 · Casa consistorial',25.5,-35.13,34.71,-45.42,80.93,24)
inspect('C23 · Frente de Barbacana',21.53,39.6,11.95,47.87,78.39,27)
inspect('C24 · Norte de Plaza de España',62.87,-28.97,64.61,-9.61,85.64,24)
inspect('C25 · Frente de la iglesia',-20.02,100.21,-18.38,108.21,83.5,19)
inspect('C26 · Barbacana hacia Azogue',40.24,13.43,30.61,29.13,79.70,22)
inspect('C27 · Barbacana hacia la plaza',24.95,33.3,36.58,18.55,79.65,22)
inspect('C28 · Encuentro del muro con 0585',19.12,43.58,12.92,55.06,78.91,22)
inspect('C29 · Esquina de España y Trigo',39.23,-30.90,47.02,-35.92,81.62,21)
inspect('C30 · Frente del soportal',83.16,-30.12,77.19,-43.05,82.77,25)
inspect('C31 · Fachada de poniente',39.62,17.26,32.14,19.65,79.25,18)
inspect('C32 · Vista hacia el codo',8.09,5.39,2.15,12.67,93.77,22)
inspect('C33 · Sobre el pie de la Subida',18.404,-2.729,21.291,2.68,89.79,18)
inspect('C34 · Encuentro de Santos Justo y Pastor',-16.6,94.08,-7.42,97.09,83.17,21)
inspect('C35 · Fuente y puerta',10.91,71.25,2.52,75.12,80.82,20)
inspect('C36 · Calle de los Santos Justo y Pastor',-11.98,87.97,-4.76,82.08,81.89,20)
inspect('C37 · Lado de los soportales',87.85,-23.26,87.39,-12.56,83.07,21)
inspect('C38 · Puertas al sur de Trigo',21.004,-41.43,24.124,-49.76,81.29,21)
inspect('C39 · Testero de la plaza',82.461,-24.051,95.193,-23.446,84.513,23)
inspect('C40 · Calle de la Picota',109.882,-42.129,114.817,-32.344,85.091,18.6)
inspect('C41 · España 13',132.941,-47.689,123.006,-59.703,80.403,24)
inspect('C42 · España 14 y 15',114.821,-34.031,112.612,-45.611,84.382,18.8)
inspect('C43 · Los dos miradores',91.842,-26.317,93.766,-38.854,85.627,22)
inspect('C44 · Esquina ante los soportales',75.264,-36.356,85.728,-40.363,84.567,20)
inspect('C45 · Galería de España 18',85.766,-34.367,83.516,-46.311,82.88,23)
inspect('C46 · Frente de Trigo 5',10.628,-47.573,9.34,-37.32,80.093,23)
inspect('C47 · Torre en el codo',-9.28,21.14,-19.33,33.45,99.16,22)
cx,cy,cz,f,angle,principal=terreno.read(root/'control_restitucion.json')['camara_local_xyz_fpx_azimutrad_centrov_px']
photo=camera('C48 · Ensayo óptico de Azogue 2025',(cx,cy,cz),(cx+math.cos(angle),cy+math.sin(angle),cz),f*36/1280)
photo.data.shift_y=(principal-640)/1280
photo['formato']='960 × 1280'
photo['alcance']='Hipótesis de lente y desplazamiento vertical de la referencia azogue2025.jpg. No equivale a una ubicación de cámara medida.'
inspect('C49 · Trigo y escalera de Los Fueros',-6.762,-40.10,1.74,-34.54,82.416,25)
inspect('C50 · Meseta junto a Trigo 3',-8.116,-31.774,-2.425,-28.954,82.291,21)
if 'Fernan' in report:
    inspect('C51 · Primer testero de Fernán González',15.823,-15.08,13.451,-12.743,87.112,15)
    inspect('C52 · Paño al pie de Teatro',19.514,-7.504,16.31,-4.713,88.97,17)
inspect('C53 · Pórtico del Salvador',-86.526,37.815,-90.391,42.984,112.174,17)
inspect('C54 · Quiebro y reja de Barbacana',45.99,9.43,42.125,7.263,79.918,17)
inspect('C55 · Remate de Barbacana hacia España',47.74,5.87,50.575,7.243,80.919,15)
inspect('C56 · Giro por los números 25 y 24',54.09,-16.704,55.58,-26.44,82.58,21)
inspect('C57 · Banda sur del 23 al 20',71.125,-16.208,63.525,-33.108,83.792,27)
inspect('C58 · Retorno del 24',63.83,-23.759,58.693,-30.713,83.078,20)
inspect('C59 · Arquería de la plaza',75.412,-20.655,84.106,-14.971,82.64,24)
inspect('C60 · Encuentro de cubiertas del 13',113.4,-55.31,112.65,-57.46,78.702,15)
if 'Cruce' in report:
    inspect('C61 · Portada entre iglesia y cruce',-28.36,114.07,-31.25,114.59,84.19,15)
    inspect('C62 · Balcón sobre el paso',-21.02,102.91,-26.18,106.27,84.75,18)
    inspect('C63 · Retorno del sillar',-18.095,97.23,-24.29,100.63,84.89,20)
    inspect('C64 · Vuelta de Caballeros Pardos',-26.899,90.88,-29.85,88.39,88.18,15)
if 'Terraza' in report:
    inspect('C65 · Plataforma lateral y lona',45.99,9.43,50.21,4.52,78.93,24)
if 'Remate' in report:
    inspect('C66 · Frente bajo del número 9',14.52,52.07,11.38,50.88,79.18,16)
if 'Alfonso' in report:
    inspect('C67 · Cruce con Alfonso VI',8.21,71.69,13.3,79.21,79.64,19.6)
if 'Bajada' in report:
    inspect('C68 · Bajada y pretil',-9.629,-39.829,-14.612,-33.925,81.723,15.5)
    inspect('C69 · Frente junto al paso inferior',-22.84,-45.43,-24.86,-37.49,80.987,18)
    inspect('C70 · Acceso alto desde Los Fueros',-5.539,-34.175,-8.892,-30.284,81.415,16)
inspect('C71 · Giro de regreso a plaza',50.87,-7.97,45.9,-5.62,81.735,17)
inspect('C72 · Tambor norte y farol',60.14,-15.86,48.57,-9.41,84.547,20)
if 'Encuentro' in report:
    inspect('C73 · Paño de Trigo 7',41.902,-35.995,37.1,-30.145,81.723,21.483)
    inspect('C74 · Testero de Trigo 8',38.872,-38.766,45.03,-35.87,81.272,23.8)
    inspect('C75 · Rasante ante el Ayuntamiento',40.18,-36.688,31.521,-42.048,77.357,22)

# C76 reproduce la convención ZYX intrínseca de Trigo/Firme/optica.py.
# Derecha, avance y vertical de la fotografía son X, -Z, Y en cámara Blender.
from mathutils import Matrix
optical_file=root.parent/'Trigo'/'Firme'/'Optica.json'
fixed=terreno.read(optical_file)['nominal']
ex,ny,h,az,el,bank=fixed['pose']
town=camera('C76 · Óptica de la Casa Consistorial 2025',(ex,ny,h),(ex,ny+1,h),fixed['focal_px']*36/1280)
town.rotation_euler=(Matrix.Rotation(az,3,'Z')@Matrix.Rotation(bank,3,'Y')@Matrix.Rotation(el+math.pi*.5,3,'X')).to_euler()
town['formato']='1280 × 721'
town['alcance']='Hipótesis de óptica de casa.jpg del 11/10/2025. Rastrojo, CC BY-SA 4.0. No constituye parada del recorrido.'
town['sha256_optica']=hashlib.sha256(optical_file.read_bytes()).hexdigest()
if 'Ala537' in report:
    inspect('C77 · Banda alta del Teatro sobre Barbacana',41.90,16.05,39.78,11.86,85.8,20)
if 'Eulogio' in report:
    inspect('C78 · Plaza de Eulogio Horcajo',-10.534,13.376,-21.495,14.31,98.611,20.70)
    inspect('C79 · Entrada en el retranqueo',-13.955,15.151,-20.944,17.397,97.777,19.6)
if 'Fernan5' in report:
    inspect('C80 · Hastial al pie de la Subida',14.478,4.613,13.71,11.207,91.74,19.135)
inspect('C81 · Adoquín y bancos del lado norte',65.,-20.,68.16,-16.88,79.495,21.5)
inspect('C82 · Adoquín del lado sur',68.,-33.,71.412,-36.513,79.183,23.)
if 'Cierre' in report:
    # PI18, marcha ascendente del eje 292662915. Misma posición, dirección y
    # apertura vertical de 56° sobre el formato horizontal de 1440 × 900.
    inspect('C83 · Arco y lindero de la Subida',-9.4208534,20.0233514,-16.3946167,27.1904028,95.6497396,21.1581727)
if terreno.read(root/'Castillo_ensayo.json').get('frente_29'):
    inspect('C84 · Enlace con la Casa del Regidor',47.04856,-28.15434,43.44,-24.48,82.25,10.95)
    inspect('C85 · Bajante del chaflán de la Cárcel',30.42,-34.86,27.405,-28.582,81.29,32.5)
if terreno.read(root/'Remate_ensayo.json').get('version')=='B9':
    inspect('C86 · Fábrica y coronación de Barbacana',29.6,27.68,17.12,39.56,82.5,19.75)
    inspect('C87 · Retorno hacia Barbacana 9',17.9,45.4,10.1,52.9,80.53,25.)
    inspect('C88 · Puertas de Barbacana 12',15.26,50.82,17.51,54.03,79.678,12.1)
    inspect('C89 · Los tres ejes altos del 9',15.08,56.57,9.21,55.23,79.968,13.8)
if 'Ladera' in report and 'Levante' in report:
    from Portales.Revision.angulos import agregar
    agregar(inspect)
if 'Fernan12' in report and 'Cubierta571' in report:
    from Portales.Revision.angulos import agregar_h06
    agregar_h06(inspect)
if 'Alfonso' in report and terreno.read(root/'Alfonso_ensayo.json').get('lateral'):
    inspect('C99 · Hastial en Alfonso VI',26.53,71.29,19.86,79.48,80.14,19.45)
if terreno.read(root/'Castillo_ensayo.json').get('variante')=='Reloj_E':
    datos=terreno.read(root/'Castillo/Mirada/Proyeccion.json')['mediciones']
    for i,ano in enumerate(('2025','2016','2018'),100):
        toma=datos[ano]['lecturas']['giro']
        x,y,h,az,el,bank,f,dx,dy=toma['pose']
        assert bank==dx==dy==0
        # En las tres vistas el ojo se fija otra vez sobre la rasante vigente.
        # Conservar la lente, no el descentrado de las fotos originales.
        q=inspect(f'C{i} · Reloj desde la plaza · {ano}',x,y,
           x-30*math.sin(az)*math.cos(el),y+30*math.cos(az)*math.cos(el),h+30*math.sin(el),36*f/toma['ancho'])
        assert abs(q.location.z-h)<.0001
        q['formato']='1440 × 810'
        q['alcance']='Vista de 56° sobre el suelo de ensayo a 1,65 m. El año identifica la imagen de referencia, sin sustituir el terreno de 2025.'
        q['sha256_optica']=hashlib.sha256((root/'Castillo/Mirada/Proyeccion.json').read_bytes()).hexdigest()
if 'Curva' in report and 'Peana' in report:
    inspect('C103 · Camino bajo el hastial',18.7,71.45,25.,74.55,75.2,27.5)
    inspect('C104 · Peana junto a Alfonso VI',15.8,73.6,10.80,76.4,76.86,23.)
if 'Margen' in report:
    for m in terreno.read(root.parent/'Subida/Margen_ensayo.json')['vistas']:
        x,y,h=m['origen']
        q=inspect(m['id']+' · '+m['nombre'],x,y,*m['mira'],m['focal'])
        q['formato']='1440 × 810'
        q['alcance']='Vista de la Subida a 1,65 m sobre la rasante. Posición de '+m['clave']+'. Luz común del estudio.'
        assert abs(q.location.z-h)<.0002,(q.name,q.location.z,h)
if terreno.read(root/'Castillo_ensayo.json').get('detalle_portada'):
    P=Vector((47.35,-20.64));T=Vector((3.34,9.36)).normalized()
    N=Vector((T.y,-T.x));A=Vector((39.53,-28.32));t=(P-A).normalized();normal=Vector((t.y,-t.x))
    inspect('C108 · Puerta de la Casa del Regidor',*(P+T*5.31+N*5.78),*(P+T*5.518),80.936,25.)
    inspect('C109 · Nombre de la Plaza del Trigo',*(A+t*9.88+normal*3.12),*(A+t*10.629+normal*.148),82.0934,32.)
for leyenda,x,y,tx,ty,tz in terreno.read(root/'Miradas_calzada.json'):
    q=inspect(leyenda,x,y,tx,ty,tz,19.042355)
    q['formato']='1440 × 810'
    q['alcance']='Vista de la calzada a 1,65 m sobre la rasante. Control de juntas, tinte y pie de fachada.'
if 'Sur18' in report and '0762' in terreno.steps:
    # Eje de la fachada DGC en 0762. U sigue el frente y V sale a la plaza.
    def plaza18(u,v):return (87.34-.89996071*u+.435971*v,-50.84+.435971*u+.89996071*v)
    q=inspect('C114 · Bajo el soporte de España 18',*plaza18(5.09,1.87),*plaza18(7.595,.54),79.716,20.)
    q['formato']='1440 × 810'
    q['alcance']='Vista bajo la galería a 1,65 m de la rasante. Planta baja y encuentro de las dos fachadas.'
    q['firma_rasante']=hashlib.sha256(terreno.steps['0762'].read_bytes()).hexdigest()
import ramaje
ramaje.integrar(s)
if 'Margen' in report:ramaje.agregar_margen(s)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.region_3d.view_distance=131
            v.region_3d.view_location=(10,21,84);v.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
            v.overlay.show_floor=False;v.overlay.show_extras=False;v.shading.color_type='VERTEX'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/os.environ.get('SEPULVEDA_ESTUDIO','Estudio_Sepulveda.blend')),compress=True)
