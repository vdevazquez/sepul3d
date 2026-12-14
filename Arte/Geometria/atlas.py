"""Entrega autónoma para consulta del recorte de 450 m sin servidor."""
from pathlib import Path
import csv,json,base64,math
from pavimento import all_patches
root=Path(__file__).parent.resolve()
source=root.parents[1]/'BaseOriginal'/'Base_Sepulveda'
def load(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def table(n):
    with (root/(n+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter=';'))
parts=load(source/'Volumenes_Catastro.json')
parts={f'{i:04d}':rings for i,(z,rings) in enumerate(parts) if any(max(abs(x),abs(y))<250 for x,y in rings[0])}
rows=table('Perfiles')
traces={}
for row in rows:
    traces.setdefault(row['trayecto'],[]).append([float(row['s_m']),round(float(row['ETRS_E_m'])-437250,4),round(float(row['ETRS_N_m'])-4572050,4),float(row['MDT_bilineal_m']),int(row['MDT_vecino_m']),row['parte_mas_cercana'][6:],float(row['distancia_xy_m']),float(row['LiDAR_2025_m'])])
shots={a['id']:a for a in table('Tomas')}
direcciones={}
for row in table('../Referencias/Direcciones'):
    for code in row['partes_DGC_mismo_inmueble'].split():
        direcciones.setdefault(code,[]).append(row['via_DGC']+' '+row['numero'])
if (root.parent/'Subida/Enlace_direcciones.csv').exists():
    for row in table('../Subida/Enlace_direcciones'):
        for code in row['partes_mismo_inmueble'].split():
            value=row['via_DGC']+' '+row['portal_exterior']
            names=direcciones.setdefault(code,[])
            if value not in names:names.append(value)
segments=[]
for r in table('Frentes'):
    if r['id'] not in shots:continue
    q=shots[r['id']]
    corners=[round(float(q[f'esquina_{d}{i}'])-delta,2) for i in [0,1] for d,delta in [('E',437250),('N',4572050)]]
    segments.append([r['id'],corners,r['via_candidata'] or 'Vía por identificar',float(r['ancho_m']),r['estado'],r['huecos_por_planta'],r['foto_de_control'],r['discrepancias'],r['sector'],float(r['azimut_exterior_deg']),direcciones.get(r['id'][1:5],[])])
data={'parts':parts,'traces':traces,'segments':segments,'objects':load(root/'objetos_pnoa.json'),'summary':load(root/'registro.json'),'profiles':load(root/'secciones.json'),'techos':load(root/'Techos/partes.json')}
data['firmes']=all_patches()
data['portales']=table('Portales/Censo')
assert len(data['portales'])==load(root/'Portales/Control.json')['direcciones']
data['paso']=load(root/'control_paso.json')
data['soportales']=load(root.parent/'Referencias/Soportales_sin_suelo_observado.json')
data['trigo5']=load(root/'Techos/control_543.json')
data['cruce']=load(root/'Techos/control_566.json')
data['camaras']={}
for row in table('Camaras'):
    data['camaras'][row['camara'].partition(' · ')[0]]=[row['camara'],*[float(row[a]) for a in ('X','Y','Z','focal_mm')],1.65]
for row in load(root/'control_montaje.json')['composiciones']:
    data['camaras'][row['camara'].partition(' · ')[0]]=[row[a] for a in ('camara','x','y','z','focal_mm','sobre_suelo_m')]
data['vistas']={}
for row in table('Visibilidad'):
    assert row['camara'] in data['camaras']
    data['vistas'].setdefault(row['id'],[]).append([row['camara'],int(row['visibles']),int(row['ensayados']),
        *[float(row[k])for k in ('distancia_horizontal_m','u_min','v_min','u_max','v_max')]])
data['visibilidad']=load(root/'control_visibilidad.json')
assert len(data['vistas'])==data['visibilidad']['con_dos_o_mas_puntos_en_vista']
assert len(data['camaras'])==data['visibilidad']['camaras_perspectiva']
patch=load(root.parent/'Nube/Borde.json')
data['borde']=[[patch['vertices'][i][:2] for i in t[:3]] for t in patch['triangulos'] if t[3] in [1,2]]
from recortes import stairs
from shapely import unary_union,box,get_parts
data['recortes']=[]
for key,path in stairs.items():
    patch=load(path)
    boxes=[]
    for i,j in patch['celdas']:
        x=-152.5+.5*j;y=152.5-.5*i
        boxes.append(box(x,y-.5,x+.5,y))
    crop=unary_union(boxes)
    assert abs(crop.area-len(patch['celdas'])*.25)<1e-8
    for g0 in get_parts(crop):
        for external in [g0.exterior,*g0.interiors]:
            data['recortes'].append([key,list(external.simplify(.001).coords)])
d=base64.b64encode((root.parent/'Referencias/IGN/PNOA_2023_07_25cm.jpg').read_bytes()).decode()
e=base64.b64encode((root.parent/'Subida/PNOA_expedita_2025.jpg').read_bytes()).decode()
raw=(root/'atlas.plantilla').read_text(encoding='utf-8').replace('__PNOA__',d).replace('__EXPEDITA__',e).replace('__ATLAS__',json.dumps(data,ensure_ascii=False,separators=(',',':')))
(root/'Atlas.html').write_text(raw,encoding='utf-8')
