"""Visibilidad estimada de frentes prioritarios desde cámaras del archivo conjunto.
Proyección de puntos de prueba sobre la arista. Se excluyen obstáculos previos,
incluida la rasante. No presupone la visibilidad de todos los detalles.
"""
from pathlib import Path
import math,bpy,csv,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
land=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
obs=[o for o in s.objects if o.type=='MESH' and (o.get('clave') or o.name.startswith(('Ensayo · ','Sector_')))]
pts=[];faces=[]
for o in obs:
    ix=len(pts)
    pts.extend(o.matrix_world@v.co for v in o.data.vertices)
    faces.extend([ix+k for k in f.vertices] for f in o.data.polygons)
tree=BVHTree.FromPolygons(pts,faces)
del pts,faces
def load(name):
    with (root/name).open(encoding='utf-8-sig',newline='')as f:
        return {r['id']:r for r in csv.DictReader(f,delimiter=';')}
fronts=load('Frentes.csv');shots=load('Tomas.csv')
cameras={};optics={};tests=[]
def indice(o):
    code=o.name.partition(' · ')[0]
    return int(code[1:]) if code.startswith('C') and code[1:].isdigit() else -1
for o in sorted((o for o in s.objects if o.type=='CAMERA' and o.data.type=='PERSP' and indice(o)>0),key=indice):
    code=o.name.partition(' · ')[0]
    assert code not in cameras
    res=tuple(map(int,o.get('formato','1440 × 900').split(' × ')))
    lens=o.calc_matrix_camera(deps,x=res[0],y=res[1],scale_x=1,scale_y=1)
    projection=lens@o.matrix_world.inverted()
    cameras[code]=(o,projection,res[0]/res[1])
    basis=o.matrix_world.to_quaternion()
    front=basis@Vector((0,0,-1));up=basis@Vector((0,1,0));right=basis@Vector((1,0,0))
    ok,p,_,_=land.ray_cast(Vector((o.location.x,o.location.y,180)),Vector((0,0,-1)),distance=220)
    assert ok
    principal=[(1.-lens[0][2])*.5*res[0],(1.+lens[1][2])*.5*res[1]]
    focal=.5*lens[0][0]*res[0]
    assert abs(focal-.5*lens[1][1]*res[1])<.001
    if o.name.startswith('C48'):
        x,y,z,f,_,v=read(root/'control_restitucion.json')['camara_local_xyz_fpx_azimutrad_centrov_px']
        assert abs(focal-f)<.001 and abs(principal[1]-v)<.001
    if o.name.startswith('C76'):
        path=root.parent/'Trigo'/'Firme'/'Optica.json'
        cal=read(path)['nominal']
        assert o['sha256_optica']==hashlib.sha256(path.read_bytes()).hexdigest()
        assert res==(1280,721) and math.dist(principal,(640.,360.5))<.001
        assert abs(focal-cal['focal_px'])<.001 and math.dist(o.location,cal['pose'][:3])<.00001
        checks=[]
        for r in cal['controles']:
            xx,yy,zz,ww=projection@Vector((*r['xyz_m'],1))
            uv=((1+xx/ww)*res[0]*.5,(1-yy/ww)*res[1]*.5)
            checks.append(dict(nombre=r['nombre'],uv_malla_px=r['uv_malla'],
                uv_blender_px=[round(v,5)for v in uv],error_conversion_px=round(math.dist(uv,r['uv_malla']),6),
                error_referencia_px=round(math.dist(uv,r['uv_medidos']),4)))
        maximum=max(r['error_conversion_px']for r in checks)
        assert maximum<.02,checks
        (root/'control_C76.json').write_text(json.dumps(dict(camara='C76',sha256_optica=o['sha256_optica'],
            error_conversion_max_px=maximum,controles=checks,
            nota='Solo se comprueba la conversión de la pose a Blender. La fotografía y los controles proceden de una vista, con incertidumbre de lente, encuadre y geometría.'),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for a,b,d in [(0,0,6),(-1,.5,7),(1,-.5,9),(.25,.55,2),(.1,-.5,2.1)]:
        target=o.location+d*front+a*right+b*up
        x,y,z,w=projection@Vector((*target,1.))
        tests.append(math.dist(((1+x/w)*res[0]*.5,(1-y/w)*res[1]*.5),
                               (principal[0]+a*focal/d,principal[1]-b*focal/d)))
    optics[code]={'nombre':o.name,'xyz':list(o.location),'frente':list(front),'arriba':list(up),
            'altura_m':o.location.z-p.z,'focal_mm':o.data.lens,'ancho_px':res[0],'alto_px':res[1],
            'focal_px':focal,'centro_px':principal,'ndc_filas':[list(row)for row in projection]}
assert max(tests)<.06,max(tests)
(root/'Opticas.json').write_text(json.dumps(optics,indent=2,ensure_ascii=False),encoding='utf-8')
def project(mat,p):
    x,y,z,d=mat@Vector((*p,1.))
    if d<.1:return None
    if max(abs(x),abs(y),abs(z))>d:return None
    return ((x/d+1.)*.5,(1.-y/d)*.5)
results=[]
for key,site in shots.items():
    record=fronts[key]
    A,B=[Vector((float(site[f'esquina_E{i}'])-437250,float(site[f'esquina_N{i}'])-4572050))for i in [0,1]]
    direction=math.radians(float(record['azimut_exterior_deg']))
    normal=Vector((math.sin(direction),math.cos(direction)))
    height=max(int(record['plantas_DGC']),1)
    if key.startswith('F0591'):height=4
    if key.startswith('F0540'):height=3
    if key.startswith('F0539'):height=5
    lens=A.lerp(B,.5)
    points=[]
    for a in range(5):
        q=A.lerp(B,.08+a*.21)+normal*.077
        ok,hit,_,_=land.ray_cast(Vector((*q,210)),Vector((0,0,-1)),distance=300)
        assert ok
        if key=='F0586-00-041':
            # Además del pie, se controla el cuerpo alto que contiene el par de vanos.
            points.extend(Vector((*q,z))for z in [87.6,91.4,95.3,96.6])
        if key=='F0556-00-004':
            # Alturas interiores al paño alto y exteriores al tejado vecino 0554.
            points.extend(Vector((*q,z))for z in [79.7,81.4,83.5])
            continue
        if key=='F0537-00-002':
            # Banda alta observada por encima de la cubierta de 0533.
            # Las estaciones son cotas locales de prueba dentro de ese paño.
            points.extend(Vector((*q,z))for z in [87.2,89.2,90.95])
            continue
        for level in range(min(height,5)):
            # El vuelo de las dos primeras arcadas de la plaza ocupa
            # 2,38 m según la hipótesis de Soportales_sin_suelo_observado.json.
            offset=2.38 if key in ['F0832-00-004','F0831-00-003'] else 0
            points.append(Vector((*(q+normal*offset),hit.z+1.47+level*2.88)))
    # En el retorno de Trigo se comprueba por separado la franja del nombre a
    # su altura. Las otras lecturas de esta misma arista conservan su retícula.
    rotulo=[]
    if key=='F0542-00-029':
        eje=(A-B).normalized()
        rotulo=[Vector((*(B+eje*u+normal*.148),z)) for u in (10.55,10.629,10.708) for z in (81.975,82.0934,82.206)]
    candidates=[]
    for name,(cam,projection,aspect)in cameras.items():
        vec=cam.location.xy-lens
        if vec.length>57 or vec.length<.6:continue
        angle=normal.dot(vec.normalized())
        if angle<.23:continue
        visible=[]
        muestras=rotulo if rotulo and name=='C109' else points
        for pt in muestras:
            uv=project(projection,pt)
            if uv is None:continue
            u,v=uv
            if min(u,1-u,v,1-v)<.025:continue
            ray=pt-cam.location
            if ray.length<1.:continue
            direction=ray.normalized()
            # Se permiten elementos de sobreespesor delante del plano catastral.
            # Un vuelo más profundo exige una inspección de la vista.
            margin=min(1.,.51/max(.38,angle))
            block=tree.ray_cast(cam.location,direction,ray.length-margin)[0]
            if block:continue
            terrain=land.ray_cast(cam.location,direction,distance=ray.length-.15)[0]
            if terrain:continue
            visible.append(uv)
        if len(visible)<2:continue
        U,V=zip(*visible)
        bounds=[min(U),min(V),max(U),max(V)]
        cx,cy=sum(U)/len(U),sum(V)/len(V)
        focus=max(.24,1.-1.16*math.hypot(cx-.5,cy-.5))
        frac=len(visible)/len(muestras)
        width=(max(U)-min(U))*aspect
        score=frac**.9*angle**.63*focus*(.031+min(.9,width))**.45
        if name=='C76' and key=='F0551-00-001':score+=.4
        if name=='C48' and key in ['F0591-00-004','F0590-00-001','F0583-00-004']:score+=.4
        candidates.append([score,name,len(visible),len(muestras),angle,vec.length,bounds])
    candidates.sort(reverse=True)
    # Junto a los tres encuadres con mayor cobertura se conserva el encuadre
    # de la identificación urbana cuando supera la misma criba de visibilidad.
    asociadas={'F0540-00-010':'C108','F0542-00-029':'C109'}
    planos=[it for it in candidates if it[1]!=asociadas.get(key)][:3]
    planos.extend(it for it in candidates if it[1]==asociadas.get(key))
    if key in asociadas:
        print('PLACA',key,[(it[1],it[2]) for it in planos])
    for k,item in enumerate(planos):
        score,name,visible,total,angle,d,bounds=item
        results.append([key,record['estado'],k+1,name,visible,total,round(visible/total,4),round(angle,4),round(d,3),*[round(q,4)for q in bounds],round(score,5)])
with (root/'Visibilidad.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f,delimiter=';')
    w.writerow(['id','estado','orden','camara','visibles','ensayados','fraccion','cos_normal','distancia_horizontal_m','u_min','v_min','u_max','v_max','preferencia'])
    w.writerows(results)
tested=set(r[0]for r in results)
studies=set(k for k in shots if fronts[k]['estado']=='aproximado')
report={'camaras_perspectiva':len(cameras),'controles_opticos':len(tests),'error_traslado_max_px':round(max(tests),6),
    'tramos_ensayados':len(shots),'con_dos_o_mas_puntos_en_vista':len(tested),
    'aproximados_con_vista':len(tested&studies),'aproximados_sin_vista':sorted(studies-tested),
    'criterio':'Mínimo de dos puntos del plano de referencia en el encuadre útil y visibles sin obstáculo cercano anterior. Cinco estaciones por altura y hasta cinco alturas teóricas. En F0556-00-004 se usan 79,7, 81,4 y 83,5 m sobre el origen local. En la banda alta de F0537-00-002 se usan cotas de 87,2, 89,2 y 90,95 m. En la cuarta vista de F0542-00-029, C109, se comprueba una cuadrícula de 3 × 3 sobre el nombre de calle. En C108 se conserva la retícula general. Se tolera un relieve de 51 cm delante del plano. El vuelo o la esquina que se ve puede ocultar un vano. No verifica el estado real ni la visibilidad íntegra.'}
print(report)
(root/'control_visibilidad.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
