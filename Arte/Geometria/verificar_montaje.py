"""Prueba de ejes continuos y apoyo de partes. Ejecutar dentro de Blender con el estudio ya montado."""
import bpy,sys,math,csv,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
base=root.parents[1]/'BaseOriginal'/'Base_Sepulveda'
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
bpy.context.view_layer.update()
sections=read(root/'secciones.json')
parts=read(base/'Volumenes_Catastro.json')
neutral=[o for o in s.objects if o.type=='MESH' and o.get('clave')]
studies=[o for o in s.objects if o.name.startswith('Ensayo · ')]
surfaces=[o for o in s.objects if o.name.startswith('Sector_')]
land=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
reserve=next((o for o in s.objects if o.name.startswith('Rasante de control · bajo ')),None)
if reserve is not None:assert reserve.hide_render and reserve.hide_get()
down=Vector((0,0,-1));up=-down
def tree(obs):
    pts=[];faces=[];names=[]
    for o in obs:
        ix=len(pts)
        pts.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend([ix+k for k in f.vertices] for f in o.data.polygons)
        names.extend([o.name]*len(o.data.polygons))
    return BVHTree.FromPolygons(pts,faces),names
def ground(x,y):
    ok,pt,_,_=land.ray_cast(Vector((x,y,210)),down,distance=300)
    if not ok and reserve is not None:
        ok,pt,_,_=reserve.ray_cast(Vector((x,y,210)),down,distance=300)
    assert ok
    return pt.z
def samples(rings,step=.115,inset=.005):
    for k,ring in enumerate(rings):
        pairs=list(zip(ring,ring[1:]+ring[:1]))
        direction=1 if sum(x*b-y*a for (x,y),(a,b) in pairs)>0 else -1
        if k>0:direction=-direction
        for A,B in pairs:
            count=max(1,math.ceil(math.dist(A,B)/step))
            t=(Vector(B)-Vector(A)).normalized()
            delta=Vector((-t.y,t.x))*direction*inset
            for i in range(count):
                yield Vector(A).lerp(Vector(B),(i+.5)/count)+delta
def support(t,ids):
    result=[]
    for i in ids:
        rings=parts[i][1]
        if i==591:rings=read(root/'azogue_pies_visuales.json')
        points=[];empty=0;air=[];tall=[]
        for x,y in (list(samples([rings[0]]))+list(samples([rings[1]])) if i==591 else samples(rings)):
            pt=t.ray_cast((x,y,20),up,150)[0]
            if pt is None:empty+=1;continue
            z=ground(x,y)
            points.append(pt.z-z)
            if pt.z>z+.03:air.append([x,y,z,pt.z])
            if pt.z>z+1:tall.append([x,y,z,pt.z])
        result.append({'parte':i,'muestras':len(points)+empty,'sin_impacto':empty,'encuentros_sobre_3cm':len(air),'sobre_1m':len(tall),
              'separacion_max_m':round(max([0]+points),4),'primer_caso_local':[round(a,4) for a in air[0]] if air else None})
    return result
report={'apoyo_detalle':{},'rasante_camaras':[]}
models={'Norte':[817,819],'Castillo':[540],'Azogue':[591],'Museo':[586],'Salvador':[394,395,396]}
transfer=read(root/'control_glb.json')
for name,metadata in transfer.items():
    if name not in models and metadata.get('partes_sustituidas'):models[name]=metadata['partes_sustituidas']
for name,ids in models.items():
    q=[o for o in studies if name+'_ensayo' in o.name]
    g,_=tree(q)
    report['apoyo_detalle'][name]=support(g,ids)
# Comprobar el contacto de los sólidos LiDAR sin tener que fiarse de la exportación.
g,_=tree(surfaces)
v=support(g,read(root/'Techos/partes.json'))
report['apoyo_casco']={'partes':len(v),'muestras':sum(t['muestras'] for t in v),'incidencias':[q for q in v if q['sin_impacto'] or q['encuentros_sobre_3cm']]}
sys.path.insert(0,str(root))
from recortes import apoyos_vigentes
sc=apoyos_vigentes()
sc={i:v for i,v in sc.items() if int(i) not in transfer['Casco']['apoyos_omitidos_por_detalle']}
g,_=tree([o for o in neutral if str(int(o['clave'][6:])) in sc])
v=support(g,list(map(int,sc)))
report['apoyo_neutro_corregido']={'partes':len(v),'muestras':sum(t['muestras'] for t in v),'incidencias':[q for q in v if q['sin_impacto'] or q['encuentros_sobre_3cm']]}
for o in sorted(s.objects,key=lambda o:o.name):
    if o.type=='CAMERA' and o.name[0]=='C' and o.name.partition(' · ')[0][1:].isdigit() and int(o.name.partition(' · ')[0][1:])<=16:
        x,y,z=o.location
        report['rasante_camaras'].append([o.name,round(z-ground(x,y),6)])
assert len(report['rasante_camaras'])==16 and max(abs(r[1]-1.65) for r in report['rasante_camaras'])<.001
g,names=tree(neutral+surfaces+studies)
report['composiciones']=[]
deps=bpy.context.evaluated_depsgraph_get()
for o in sorted(s.objects,key=lambda o:o.name):
    if o.type!='CAMERA' or o.name[0]!='C' or not o.name.partition(' · ')[0][1:].isdigit() or int(o.name.partition(' · ')[0][1:])<=17:continue
    x,y,z=o.location
    front=o.rotation_euler.to_quaternion()@Vector((0,0,-1))
    # La vista horizontal en subida llega al empedrado antes que a la pared.
    # Registrar el primer impacto visible además del control solo de volúmenes.
    pa,_,fa,da=g.ray_cast(o.location,front,300)
    ok,pt,_,_,obj,_=s.ray_cast(deps,o.location,front,distance=300)
    d=(pt-o.location).length
    assert ok and d>.25 and z>ground(x,y),(o.name,d,obj.name if ok else 'sin impacto')
    assert pa is None or d<=da+.005,(o.name,da,d)
    if o.name.startswith('C83'):
        assert 'ES01' in obj.name and abs(d-7.2643)<.01
    if o.name.startswith('C84'):assert 'Castillo_ensayo' in obj.name
    if o.name.startswith('C85'):assert 'Carcel_ensayo' in obj.name
    if o.name.startswith('C114 · '):
        assert 'Sur18_ensayo' in obj.name,(o.name,obj.name)
        assert abs(z-ground(x,y)-1.65)<.0002
        assert abs(o.data.lens-20.)<.00001
    if o.name.startswith('C99 · '):assert 'Alfonso_ensayo' in obj.name,(o.name,obj.name)
    if o.name.partition(' · ')[0] in ('C100','C101','C102'):
        assert 'Castillo_ensayo' in obj.name,(o.name,obj.name)
        assert abs(math.degrees(2*math.atan(36*9/32/o.data.lens))-56)<.0001
    if o.name.partition(' · ')[0] in ('C110','C111','C112','C113'):
        zona='T02' if o.name.startswith('C110') else 'BA01'
        assert obj.name.startswith('Apariencia · '+zona+' · '),(o.name,obj.name)
        assert abs(math.degrees(2*math.atan(36*9/32/o.data.lens))-56)<.0001
        assert abs(z-ground(x,y)-1.65)<.0002
    report['composiciones'].append({'camara':o.name,'x':round(x,3),'y':round(y,3),'z':round(z,3),'focal_mm':o.data.lens,
        'sobre_suelo_m':round(z-ground(x,y),3),'primer_impacto':obj.name,'distancia_optica_m':round(d,3),
        'primer_impacto_sin_terreno':names[fa] if pa is not None else None,
        'distancia_sin_terreno_m':round(da,3) if pa is not None else None})
# Material de las torres y continuidad de las caras del 0542 en la escena reabierta.
import hashlib
acabados={}
for o in studies:
    if ' · Mampostería' not in o.name and ' · Sillería' not in o.name:continue
    if not any(n+'_ensayo · ' in o.name for n in ('Castillo','Carcel','Encuentro','Ala537','Merlones','Remate','Barbacana','Fueros','Ladera','Fernan12','Alfonso','Curva')):continue
    material=o.data.materials[0]
    claro=' · Mampostería clara' in o.name
    clave='Enrasada' if claro else 'Caliza'
    if material.name.partition('.')[0] in ('Mampostería · Castillo','Sillería · Regidor'):
        clave='Regidor' if ' · Sillería' in o.name else 'Torreones'
        d=read(root/'Castillo/Materiales'/clave/'Mapas.json')
        assert d['nombre']==material.name.partition('.')[0]
        fuente=dict(color=d['sha256']['Color.png'],altura=d['sha256']['Altura.png'],relieve_m=d['relieve_m'],periodo_m=[d['ancho_m'],d['fondo_m']])
        for n in material.node_tree.nodes:
            if n.type=='TEX_IMAGE':
                assert n.extension==('REPEAT' if d['repetir']else 'EXTEND')
                assert list(n.image.size)==d['tamano_px']
        assert all(n.layer_name==o.data.color_attributes[0].name for n in material.node_tree.nodes if n.type=='VERTEX_COLOR')
    elif any(n+'_ensayo · ' in o.name for n in ('Merlones','Remate')):
        clave='Muro'
        d=read(root/'Barbacana/Muro/Mapas.json')
        fuente=dict(color=d['sha256']['Color.png'],altura=d['sha256']['Altura.png'],relieve_m=d['relieve_m'],periodo_m=[d['ancho_m'],d['fondo_m']])
        assert all(n.extension=='REPEAT' for n in material.node_tree.nodes if n.type=='TEX_IMAGE')
    else:fuente=read(root.parent/'Luz/Caliza'/(clave+'.json'))
    imgs=[node.image for node in material.node_tree.nodes if node.type=='TEX_IMAGE']
    assert len(imgs)==2,(o.name,len(imgs))
    pares=[]
    for im in imgs:
        assert im.packed_file and im.colorspace_settings.name=='Non-Color'
        huella=hashlib.sha256(im.packed_file.data).hexdigest()
        assert huella in (fuente['color'],fuente['altura']),(o.name,huella)
        pares.append(huella)
    assert len(set(pares))==2
    bump=next(q for q in material.node_tree.nodes if q.type=='BUMP')
    r=bump.inputs['Distance'].default_value
    assert abs(r-fuente['relieve_m'])<1.e-6
    factor=material['color_lineal']
    assert abs(factor-fuente.get('multiplicador',1.))<1.e-6
    acabados[o.name]=dict(mapa=clave,sha256=pares,multiplicador=factor,relieve_m=round(r,4),periodo_m=fuente['periodo_m'])
assert sum(d['mapa']=='Enrasada'for d in acabados.values())==3+sum(('Fueros_ensayo · ' in k or 'Ladera_ensayo · ' in k or 'Alfonso_ensayo · ' in k or 'Curva_ensayo · ' in k) for k in acabados)
assert sum(d['mapa']=='Muro'for d in acabados.values())==2
report['acabado_mamposteria']=acabados
report['firmes']=[]
for o in s.objects:
    if not o.name.startswith('Apariencia · '):continue
    delta=[co.z-ground(co.x,co.y) for co in (o.matrix_world@v.co for v in o.data.vertices)]
    assert min(delta)>.0038 and max(delta)<.0042
    report['firmes'].append({'objeto':o.name,'vertices':len(delta),'min_m':round(min(delta),6),'max_m':round(max(delta),6)})
assert len(report['firmes'])==len(read(root/'control_pavimento.json'))
sys.path.insert(0,str(root))
from verificar_losas import comprobar_t01,comprobar_plaza,comprobar_subida,comprobar_muro,comprobar_jardin
comprobar_t01(bpy,s)
from losas_carcel import comprobar_t02
report['T02']=comprobar_t02(s)
comprobar_plaza(bpy,s)
comprobar_subida(bpy,s)
from verificar_losas import comprobar_calzadas
report['calzadas']=comprobar_calzadas(s)
from verificar_losas import comprobar_tono
for i in ('LF02','BA01','BA02'):
    if any(o.name.startswith('Apariencia · '+i) for o in s.objects): report[i]=comprobar_tono(s,i)
report["barbacana"]=comprobar_muro(land)
if any(o.name.startswith("Apariencia · J01")for o in s.objects):report["jardin"]=comprobar_jardin(s)
with (root/'Perfiles.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f,delimiter=';'))
report['ejes']={}
for key in list(sections):
    samples0=[p for p in rows if p['trayecto']==key]
    deviations=[];hits=[];close=[];near=[]
    for j,row in enumerate(samples0):
        x,y=float(row['ETRS_E_m'])-437250,float(row['ETRS_N_m'])-4572050
        z=ground(x,y)
        deviations.append(abs(z+900-float(row['LiDAR_2025_m'])))
        pt,_,f,_=g.ray_cast((x,y,z+.03),up,1.96)
        if pt:hits.append([row['s_m'],names[f],round(pt.z-z,3)])
        at=[]
        for h in [.26,.73,1.19,1.65]:
            p,_,f,d=g.find_nearest((x,y,z+h),2.5)
            if p is not None:at.append([d,names[f]])
        if at:
            d,name=min(at)
            near.append([d,name,row['s_m']])
            if d<.32:close.append([row['s_m'],name,round(d,4)])
    report['ejes'][key]={'muestras':len(deviations),'desviacion_perfil_m':round(max(deviations),6),'impactos_verticales_a_1_99_m':len(hits),'primero':hits[:2],
        'margen_inferior_a_32cm':len(close),'casos':close[:2],'distancia_superficie_minima_m':round(min(near)[0],4) if near else None}
# La línea de marcha de laboratorio modifica solo un tramo del recorrido. Los rayos
# se lanzan en la escena reabierta, con todas las fachadas adicionales cargadas.
report['tramo_azogue']={}
with (root/'Paso.csv').open(encoding='utf-8-sig',newline='') as f:
    control=list(csv.DictReader(f,delimiter=';'))
for code in ['OSM','ensayo']:
    samples0=[p for p in control if p['linea']==code]
    distances=[];zerr=[];heights=[];hits=[]
    for row in samples0:
        x,y,h=[float(row[k])for k in ['X_local_m','Y_local_m','Z_2025_local_m']]
        z=ground(x,y)
        zerr.append(abs(z-h))
        for eye in [.25,.65,1.05,1.45,1.65,1.90]:
            pt,_,f,d=g.find_nearest((x,y,z+eye),4)
            if pt:distances.append([d,names[f],eye,row['abscisa_tramo_m']])
        pt,_,f,d=g.ray_cast((x,y,z+.03),up,8)
        if pt:
            heights.append(d+.03)
            if d+.03<2.10:hits.append([row['abscisa_tramo_m'],names[f],round(d+.03,4)])
    d,name,eye,u=min(distances)
    report['tramo_azogue'][code]=dict(muestras=len(samples0),desviacion_perfil_m=round(max(zerr),6),
        minimo_XYZ_muestreado_m=round(d,5),objeto_cercano=name,altura_de_prueba_m=eye,abscisa_de_tramo_m=float(u),
        minimo_vertical_visible_m=round(min(heights),5),impactos_verticales_por_debajo_de_210cm=len(hits),
        impactos=hits[:4],advertencia='Prueba geométrica sobre el GLB visible. El eje OSM cruza la jamba de colisión, ver control_paso.json.')
assert not report['tramo_azogue']['ensayo']['impactos_verticales_por_debajo_de_210cm']
assert report['tramo_azogue']['ensayo']['minimo_XYZ_muestreado_m']>.57
if 'Bajada' in transfer:
    v=next(r[2]for r in read(base/'Calles_OSM.json')if r[5]=='1080409811')
    probes=[];station=0
    for A,B in zip(v,v[1:]):
        L=math.dist(A,B)
        for k in range(math.ceil(L/.04)):
            x,y=Vector(A).lerp(Vector(B),k*.04/L)
            z=ground(x,y)
            pt,_,f,d=g.ray_cast((x,y,z+.03),up,2.1)
            near=[]
            for h in [.23,.64,1.065,1.41,1.65,1.933]:
                a,_,b,t=g.find_nearest((x,y,z+h),3.)
                if a is not None:near.append((t,names[b]))
            t,name=min(near)if near else (3.,'')
            probes.append((round(station+k*.04,3),round(x,4),round(y,4),round(z,4),round(t,4),name,round(d+.03,4)if pt else None))
        station+=L
    impacts=[p for p in probes if p[-1]is not None]
    report['peatonal_bajada']={'osm':1080409811,'muestras':len(probes),'impactos_2_13_m':len(impacts),
        'primer_impacto':impacts[0]if impacts else None,'minimo':min(probes,key=lambda k:k[4]),
        'aviso':'Control provisional sobre suelo interpolado. El túnel 1080409812 queda excluido. No garantiza una conexión accesible.'}
report['aviso']='Autocomprobación en Blender. Rayos sobre el eje y mobiliario integrado en los modelos, sin actores ni objetos de juego. No demuestra transitabilidad real, conteo de escalones ni gálibo de campo. Las arcadas y voladizos pueden generar huecos de apoyo intencionados.'
print(json.dumps(report,ensure_ascii=False,indent=2))
(root/'control_montaje.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
